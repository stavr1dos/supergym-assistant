# database.py
import sqlite3

def init_db():
    """Создаёт таблицу упражнений, если её нет"""
    conn = sqlite3.connect('gym.db')  # Файл базы данных
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS exercises (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            muscle_group TEXT,
            difficulty TEXT DEFAULT 'beginner'
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Таблица exercises создана!")

# Запускаем при импорте
if __name__ == "__main__":
    init_db()
    
def add_exercise(name, muscle_group, difficulty='beginner'):
    """Добавляет упражнение, только если его ещё нет"""
    conn = sqlite3.connect('gym.db')
    cursor = conn.cursor()
    
    # 1. Сначала ПРОВЕРЯЕМ: есть ли уже такое упражнение?
    cursor.execute(
        "SELECT id FROM exercises WHERE name = ? AND muscle_group = ?",
        (name, muscle_group)
    )
    existing = cursor.fetchone()  # Ищем хоть одну запись
    
    if existing:
        print(f"⚠️ Пропущено: {name} (уже есть в базе)")
        conn.close()
        return
    
    # 2. Если не нашли — только тогда ДОБАВЛЯЕМ
    cursor.execute(
        "INSERT INTO exercises (name, muscle_group, difficulty) VALUES (?, ?, ?)",
        (name, muscle_group, difficulty)
    )
    
    conn.commit()
    conn.close()
    print(f"✅ Добавлено: {name}")

def get_all_exercises():
    """Возвращает все упражнения из базы"""
    conn = sqlite3.connect('gym.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, name, muscle_group, difficulty FROM exercises")
    rows = cursor.fetchall()  # Получаем все строки
    
    conn.close()
    return rows

def find_exercises_by_muscle(muscle_group):
    """Ищет упражнения по группе мышц"""
    conn = sqlite3.connect('gym.db')
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT id, name, muscle_group, difficulty FROM exercises WHERE muscle_group = ?",
        (muscle_group,)
    )
    rows = cursor.fetchall()
    
    conn.close()
    return rows