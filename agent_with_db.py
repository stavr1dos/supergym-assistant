#agent_with_db.py

from gym_database import GymDatabase
from openai import OpenAI
from config import BASE_URL, API_KEY, FOLDER_ID, MODEL_NAME

#from tools_pydantic import PYDANTIC_TOOLS, TOOL_MAP, exercise_db
#from pydantic import BaseModel
#import json

# Создаём клиента
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    project=FOLDER_ID
)

db = GymDatabase()

def ask_gym_agent(user_question):
    """Агент отвечает на вопрос с данными из БД"""
    
    # 1. Извлекаем контекст из базы
    all_exercises = db.get_all_exercises()
    exercise_context = "\n".join([
        f"- {name} ({muscle}, {diff})" 
        for name, muscle, diff in all_exercises
    ])
    
    # 2. Формируем умный промпт
    prompt = f"""
    Ты — фитнес-тренер SuperGYM Assistant.
    
    Доступные упражнения в базе:
    {exercise_context}
    
    Вопрос пользователя: {user_question}
    
    Правила:
    1. Рекомендуй только упражнения из списка выше
    2. Если подходящего нет — скажи честно
    3. Учитывай уровень сложности (beginner/intermediate)
    
    Ответ:
    """
    
    # 3. Отправляем в LLM
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content
    
    

# Пример
print(ask_gym_agent("Хочу тренировать грудь, я новичок"))

# Тест 1: Есть упражнения в базе
print(ask_gym_agent("Какие упражнения на ноги вы знаете?"))

# Тест 2: Нет упражнений в базе (бицепс)
print(ask_gym_agent("Хочу тренировать бицепс"))