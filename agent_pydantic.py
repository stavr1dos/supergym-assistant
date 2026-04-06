# agent_pydantic.py
from openai import OpenAI
from config import BASE_URL, API_KEY, FOLDER_ID, MODEL_NAME
from pydantic import BaseModel
import json

# Создаём клиента
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    project=FOLDER_ID
)

# ─────────────────────────────────────────────────────────────
# ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ
# ─────────────────────────────────────────────────────────────

def _create_tool_schema(cls):
    """Преобразует Pydantic-класс в формат tools для API"""
    if not issubclass(cls, BaseModel):
        return cls
    
    schema = cls.model_json_schema()
    
    return {
        "type": "function",
        "function": {
            "name": cls.__name__,
            "description": cls.__doc__ or "",
            "parameters": {
                "type": "object",
                "properties": schema.get("properties", {}),
                "required": schema.get("required", [])
            }
        }
    }

# ─────────────────────────────────────────────────────────────
# КЛАСС AGENT
# ─────────────────────────────────────────────────────────────

class Agent:
    def __init__(self, instruction: str, tools=None, model=None, tool_choice='auto'):
        self.instruction = instruction
        self.model = model or MODEL_NAME
        self.tool_choice = tool_choice
        
        # Разделяем Pydantic-классы и словари
        self.pydantic_tools = [t for t in (tools or []) if isinstance(t, type) and issubclass(t, BaseModel)]
        self.dict_tools = [t for t in (tools or []) if isinstance(t, dict)]
        
        # Создаём схемы для API
        self.api_tools = [_create_tool_schema(t) for t in self.pydantic_tools] + self.dict_tools
        
        # Карта: имя класса → класс
        self.tool_map = {cls.__name__: cls for cls in self.pydantic_tools}
        
        # Хранилище сессий
        self.user_sessions = {}
    
    def __call__(self, message: str, session_id: str = 'default', debug: bool = False):
        """Обрабатывает сообщение и возвращает ответ"""
        
        # Инициализируем сессию
        if session_id not in self.user_sessions:
            self.user_sessions[session_id] = {'history': []}
        
        session = self.user_sessions[session_id]
        
        # Добавляем сообщение пользователя
        session['history'].append({"role": "user", "content": message})
        
        if debug:
            print(f"\n🔍 DEBUG: Запрос: '{message}'")
        
        # 🔁 Цикл обработки (максимум 5 итераций)
        max_iterations = 5
        for iteration in range(max_iterations):
            if debug:
                print(f"🔍 DEBUG: Итерация {iteration + 1}/{max_iterations}")
            
            try:
                # Вызов модели
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": self.instruction},
                        *session['history']
                    ],
                    tools=self.api_tools if self.api_tools else None,
                    tool_choice=self.tool_choice if self.api_tools else None
                )
            except Exception as e:
                if debug:
                    print(f"❌ DEBUG: Ошибка API: {e}")
                return f"⚠️ Ошибка API: {e}"
            
            message_obj = response.choices[0].message
            
            # 🔍 Проверяем вызовы функций
            if not message_obj.tool_calls:
                # Нет вызовов — возвращаем текст
                content = message_obj.content or ""
                session['history'].append({"role": "assistant", "content": content})
                return content
            
            # ✅ Есть вызовы функций
            if debug:
                print(f"🔍 DEBUG: Вызовов функций: {len(message_obj.tool_calls)}")
            
            # Обрабатываем каждый вызов
            for tool_call in message_obj.tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)
                
                if debug:
                    print(f"🔍 DEBUG: {function_name}({function_args})")
                
                try:
                    # Валидация через Pydantic
                    if function_name in self.tool_map:
                        cls = self.tool_map[function_name]
                        obj = cls.model_validate(function_args)
                        result = obj.process(session_id)
                    else:
                        result = f"❌ Функция '{function_name}' не найдена"
                    
                except Exception as e:
                    result = f"❌ Ошибка: {type(e).__name__}: {e}"
                    if debug:
                        import traceback
                        traceback.print_exc()
                
                # ⚠️ Используем role: "system" вместо "tool" (YC совместимость)
                session['history'].append({
                    "role": "system",
                    "content": f"Результат функции {function_name}: {result}"
                })
                
                if debug:
                    print(f"🔍 DEBUG: Результат: {result[:100]}...")
            
            # 🔁 Продолжаем цикл
            if iteration == max_iterations - 1:
                if debug:
                    print("⚠️ DEBUG: Лимит итераций")
                return "⚠️ Произошла ошибка при обработке. Попробуйте ещё раз."
        
        return ""
    
    def get_history(self, session_id: str = 'default') -> list:
        """Возвращает историю сессии"""
        return self.user_sessions.get(session_id, {}).get('history', [])
    
    def clear_history(self, session_id: str = 'default'):
        """Очищает историю"""
        if session_id in self.user_sessions:
            self.user_sessions[session_id] = {'history': []}