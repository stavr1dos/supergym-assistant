# test_step2.py
from tools_with_db import LogWorkout, GetWorkoutHistory, GetAllExercises, db
import os

print("\n🧪 ТЕСТ ШАГА 2: Pydantic-инструменты + БД\n")
print("=" * 60)

# Очистка перед тестом
if os.path.exists('test_step2.db'):
    os.remove('test_step2.db')
db.db_path = 'test_step2.db'
db.init_db()

# ─────────────────────────────────────────────────────────────
# ТЕСТ 1: LogWorkout — запись тренировки
# ─────────────────────────────────────────────────────────────

print("Тест 1: Запись тренировки...")
tool = LogWorkout(название="Приседания", подходы=3, повторения=15, вес=50, пользователь="test_user")
result = tool.process("test_user")
print(f"  Результат: {result}")
print(f"  {'✅' if 'Записано' in result else '❌'} Запись")

# ─────────────────────────────────────────────────────────────
# ТЕСТ 2: GetWorkoutHistory — чтение истории
# ─────────────────────────────────────────────────────────────

print("\nТест 2: Чтение истории...")
tool = GetWorkoutHistory(дней=7, пользователь="test_user")
result = tool.process("test_user")
print(f"  Результат: {result[:100]}...")
print(f"  {'✅' if 'Приседания' in result else '❌'} История найдена")

# ─────────────────────────────────────────────────────────────
# ТЕСТ 3: GetAllExercises — справочник (пустой)
# ─────────────────────────────────────────────────────────────

print("\nТест 3: Справочник упражнений...")
tool = GetAllExercises()
result = tool.process("test_user")
print(f"  Результат: {result}")
print(f"  {'✅' if 'пуст' in result else '❌'} Справочник пуст (ожидаемо)")

# ─────────────────────────────────────────────────────────────
# ТЕСТ 4: Валидация Pydantic (ошибка)
# ─────────────────────────────────────────────────────────────

print("\nТест 4: Валидация (должна быть ошибка)...")
try:
    tool = LogWorkout(название="А", подходы=0, повторения=15)  # ❌ Ошибка
    print(f"  ❌ Валидация НЕ сработала")
except Exception as e:
    print(f"  ✅ Валидация сработала: {type(e).__name__}")

# ─────────────────────────────────────────────────────────────
# ТЕСТ 5: Несколько записей
# ─────────────────────────────────────────────────────────────

print("\nТест 5: Несколько записей...")
db.log_workout("Жим лёжа", 4, 10, 60, "test_user")
db.log_workout("Тяга", 3, 12, 40, "test_user")
history = db.get_workout_history("test_user")
print(f"  Записей в базе: {len(history)}")
print(f"  {'✅' if len(history) == 3 else '❌'} 3 тренировки")

# Очистка
if os.path.exists('test_step2.db'):
    os.remove('test_step2.db')

print("\n" + "=" * 60)
print("ШАГ 2 ЗАВЕРШЁН!\n")