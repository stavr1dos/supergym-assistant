# token_test.py
# Простая эвристика для подсчёта токенов (приблизительно)

def count_tokens_approx(text):
    """Приблизительный подсчёт токенов для русского текста"""
    # 1 токен ≈ 3 символа (для русского)
    return len(text) // 3

# Тесты
texts = [
    "Привет!",
    "Запиши 3 подхода по 15 приседаний с весом 50 кг",
    "Какое расписание на понедельник?",
    "Кто тренер по боксу в SuperGYM?",
]

print("\n🧪 ПОДСЧЁТ ТОКЕНОВ (приблизительно)\n")
print("=" * 60)

for text in texts:
    tokens = count_tokens_approx(text)
    chars = len(text)
    print(f"Текст: {text}")
    print(f"  Символов: {chars} | Токенов: ~{tokens}")
    print()

print("=" * 60)
print("⚠️ Это приближённая оценка!")
print("Точный подсчёт: через tiktoken или API модели\n")