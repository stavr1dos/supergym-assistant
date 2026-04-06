# embeddings_demo.py
import math

# ─────────────────────────────────────────────────────────────
# УПРОЩЁННЫЕ ЭМБЕДДИНГИ (для демонстрации)
# В реальности: 768+ измерений, здесь: 3 для наглядности
# ─────────────────────────────────────────────────────────────

EMBEDDINGS = {
    "приседания": [0.8, 0.2, 0.1],
    "отжимания": [0.75, 0.25, 0.15],
    "бег": [0.1, 0.9, 0.2],
    "плавание": [0.15, 0.85, 0.25],
    "йога": [0.5, 0.5, 0.3],
    "кроссфит": [0.7, 0.4, 0.2],
    "расписание": [0.2, 0.1, 0.9],
    "тренер": [0.3, 0.2, 0.85],
}

def cosine_similarity(vec1, vec2):
    """Вычисляет косинусное сходство между двумя векторами"""
    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))
    
    if norm1 == 0 or norm2 == 0:
        return 0.0
    
    return dot_product / (norm1 * norm2)

def find_similar(query, top_k=3):
    """Ищет наиболее похожие упражнения"""
    # Для простоты: используем сам запрос как вектор
    # В реальности: query тоже превращается в эмбеддинг через модель
    query_embedding = EMBEDDINGS.get(query, [0.5, 0.5, 0.5])
    
    results = []
    for word, embedding in EMBEDDINGS.items():
        if word != query:
            similarity = cosine_similarity(query_embedding, embedding)
            results.append((word, similarity))
    
    # Сортируем по сходству
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:top_k]

# ─────────────────────────────────────────────────────────────
# ТЕСТЫ
# ─────────────────────────────────────────────────────────────

print("\n🧪 ДЕМОНСТРАЦИЯ: Поиск по смыслу (эмбеддинги)\n")
print("=" * 60)

test_queries = ["приседания", "бег", "расписание"]

for query in test_queries:
    print(f"\n🔍 Запрос: '{query}'")
    print("-" * 40)
    similar = find_similar(query, top_k=3)
    for word, score in similar:
        bar = "█" * int(score * 10)
        print(f"  {word}: {score:.2f} {bar}")

print("\n" + "=" * 60)
print("\n💡 Вывод: Похожие упражнения имеют высокое сходство!")
print("   В реальности используется модель эмбеддингов (768+ измерений)\n")