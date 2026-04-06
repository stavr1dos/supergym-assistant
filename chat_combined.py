# chat_combined.py
from agent_pydantic import Agent
from tools_final import PYDANTIC_TOOLS_FINAL

# ─────────────────────────────────────────────────────────────
# ПРОМТ
# ─────────────────────────────────────────────────────────────

instruction = """
Ты — фитнес-тренер клуба SuperGYM.

ТВОИ ИНСТРУМЕНТЫ:
1. LogWorkout — записать выполненную тренировку (подходы, повторения, вес)
2. GetWorkoutHistory — показать историю тренировок пользователя
3. SearchKnowledgeBase — найти информацию в базе знаний клуба

КОГДА ИСПОЛЬЗОВАТЬ SearchKnowledgeBase:
- Вопросы про расписание занятий
- Вопросы про тренеров (кто ведёт, опыт, специализация)
- Вопросы про правила клуба (полотенца, душ, обувь)
- Вопросы про адрес, телефон, режим работы

КОГДА ИСПОЛЬЗОВАТЬ LogWorkout:
- Пользователь сообщает о выполненном упражнении
- "Запиши 3 подхода по 15 приседаний"

КОГДА ИСПОЛЬЗОВАТЬ GetWorkoutHistory:
- "Какие упражнения я сделал?"
- "Покажи мою историю тренировок"

ОТВЕЧАЙ: кратко, энергично, с эмодзи 💪
"""

# ─────────────────────────────────────────────────────────────
# АГЕНТ
# ─────────────────────────────────────────────────────────────

agent = Agent(instruction, tools=PYDANTIC_TOOLS_FINAL)

# ─────────────────────────────────────────────────────────────
# ЧАТ
# ─────────────────────────────────────────────────────────────

def main():
    print("\n" + "=" * 70)
    print("🏋️ SUPERGYM АГЕНТ (ПОЛНАЯ ВЕРСИЯ: RAG + БД + PYDANTIC) 🏋️")
    print("=" * 70)
    print("\n✨ Возможности:")
    print("   • Запись тренировок в БД (LogWorkout)")
    print("   • История тренировок (GetWorkoutHistory)")
    print("   • Поиск по базе знаний (SearchKnowledgeBase)")
    print("\n💡 Команды:")
    print("   /debug   — отладка")
    print("   /session <имя> — сменить сессию")
    print("   /история — показать сессию")
    print("   /выход   — завершить")
    print("=" * 70 + "\n")
    
    debug_mode = False
    
    # 🔑 ЗАПРОС ID ПОЛЬЗОВАТЕЛЯ ПРИ СТАРТЕ
    session_id = input("\n👤 Введите ваше имя (ID сессии): ").strip()
    if not session_id:
        session_id = "default"
    
    # 🔑 НОРМАЛИЗАЦИЯ: приводим к нижнему регистру!
    session_id = session_id.lower()

    print(f"✅ Сессия: {session_id}\n")
    print("=" * 70 + "\n")

    while True:
        try:
            user_input = input("👤 Ты: ").strip()
            if not user_input:
                continue
            
            # 🔑 КОМАНДА: СМЕНИТЬ СЕССИЮ
            if user_input.startswith('/session '):
                session_id = user_input.replace('/session ', '').strip().lower()  # ← Нормализация!
                print(f"✅ Сессия изменена: {session_id}\n")
                continue
            
            # 🔑 КОМАНДА: ОТЛАДКА
            if user_input.lower() == '/debug':
                debug_mode = not debug_mode
                print(f"🔍 Отладка: {'✅ ВКЛ' if debug_mode else '❌ ВЫКЛ'}\n")
                continue
            
            # 🔑 КОМАНДА: ПОКАЗАТЬ СЕССИЮ
            if user_input.lower() == '/история':
                print(f"📋 Текущая сессия: {session_id}\n")
                continue
            
            if user_input.lower() in ['/выход', '/exit', 'quit']:
                print("\n👋 Удачи в тренировках! 💪\n")
                break
            
            print("🤖 Ассистент: ", end="", flush=True)
            response = agent(user_input, session_id=session_id, debug=debug_mode)
            print(response)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 До встречи!\n")
            break
        except Exception as e:
            print(f"\n❌ Ошибка: {e}\n")
            if debug_mode:
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    main()