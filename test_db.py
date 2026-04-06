from database import init_db, add_exercise, get_all_exercises, find_exercises_by_muscle

# 1. Инициализируем базу
init_db()

# 2. Добавляем тестовые упражнения
add_exercise("Бег на месте", "Кардио", "beginner")
add_exercise("Приседания", "Ноги", "beginner")
add_exercise("Подтягивания", "Спина", "intermediate")
add_exercise("Жим лежа", "Грудь", "beginner")
add_exercise("Поднятие ног лежа", "Пресс", "intermediate")

# 3. Показываем все упражнения
print("\n📋 Все упражнения:")
for ex in get_all_exercises():
    print(f"  [{ex[0]}] {ex[1]} — {ex[2]} ({ex[3]})")

# 4. Ищем упражнения для груди
print("\n🔍 Упражнения на грудь:")
for ex in find_exercises_by_muscle("Грудь"):
    print(f"  [{ex[0]}] {ex[1]}")

print("\n🧪 Проверка fetchall:")
result = find_exercises_by_muscle("Бицепс")
print(f"Тип результата: {type(result)}")
print(f"Содержимое: {result}")

if result:
    print(f"Первое упражнение: {result[0]}")
    print(f"Название: {result[0][1]}")