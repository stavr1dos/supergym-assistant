# test_step1.py
from gym_database import GymDatabase

print("\n🧪 ТЕСТ ШАГА 1: Проверка gym_database.py\n")
print("=" * 60)

db = GymDatabase('test_step1.db')

# Тест 1: Таблицы созданы
print("Тест 1: Таблицы созданы...")
try:
    exercises = db.get_all_exercises()
    print("  ✅ exercises — OK")
except Exception as e:
    print(f"  ❌ exercises — {e}")

# Тест 2: Запись тренировки
print("\nТест 2: Запись тренировки...")
result = db.log_workout("Приседания", 3, 15, 50, "test_user")
print(f"  {'✅' if result else '❌'} Запись: {'OK' if result else 'FAIL'}")

# Тест 3: Чтение истории
print("\nТест 3: Чтение истории...")
history = db.get_workout_history("test_user")
print(f"  {'✅' if len(history) > 0 else '❌'} Найдено записей: {len(history)}")
if history:
    print(f"  Последняя: {history[0]}")

# Тест 4: Счётчик тренировок
print("\nТест 4: Счётчик тренировок...")
count = db.get_workout_count("test_user")
print(f"  {'✅' if count > 0 else '❌'} Количество: {count}")

# Очистка
import os
if os.path.exists('test_step1.db'):
    os.remove('test_step1.db')

print("\n" + "=" * 60)
print("ШАГ 1 ЗАВЕРШЁН!\n")