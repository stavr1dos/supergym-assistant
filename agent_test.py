#agent_test.py

from gym_database import GymDatabase

db = GymDatabase()

# Проверяем, что база работает
print("📋 Все упражнения в базе:")
for ex in db.get_all_exercises():
    print(f"  {ex[0]} — {ex[1]} ({ex[2]})")

# Проверяем поиск
print("\n🔍 Упражнения на Грудь:")
for ex in db.get_exercises_by_muscle("Грудь"):
    print(f"  {ex[0]} ({ex[1]})")