# gym_database.py
import sqlite3
from contextlib import contextmanager
from datetime import datetime

class GymDatabase:
    def __init__(self, db_path='gym.db'):
        self.db_path = db_path
        self.init_db()
    
    @contextmanager
    def get_connection(self):
        """Контекстный менеджер для подключения (Best Practice!)"""
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_db(self):
        """Создаёт таблицы, если их нет"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Таблица 1: Справочник упражнений
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS exercises (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    muscle_group TEXT,
                    difficulty TEXT DEFAULT 'beginner',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Таблица 2: История тренировок (workout_logs)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS workout_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    exercise_name TEXT NOT NULL,
                    sets INTEGER,
                    reps INTEGER,
                    weight REAL,
                    user_session TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            print("✅ Таблицы базы данных созданы!")
    
    # ──────────────────────────────────────────────────────────
    # МЕТОДЫ ДЛЯ exercises (справочник)
    # ──────────────────────────────────────────────────────────
    
    def add_exercise(self, name, muscle_group, difficulty='beginner'):
        """Добавляет упражнение с проверкой на дубли"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT id FROM exercises WHERE name = ? AND muscle_group = ?",
                (name, muscle_group)
            )
            if cursor.fetchone():
                return False
            
            cursor.execute(
                "INSERT INTO exercises (name, muscle_group, difficulty) VALUES (?, ?, ?)",
                (name, muscle_group, difficulty)
            )
            return True
    
    def get_all_exercises(self):
        """Возвращает все упражнения"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name, muscle_group, difficulty FROM exercises")
            return cursor.fetchall()
    
    def get_exercises_by_muscle(self, muscle_group):
        """Ищет упражнения по группе мышц"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT name, difficulty FROM exercises WHERE muscle_group = ?",
                (muscle_group,)
            )
            return cursor.fetchall()
    
    # ──────────────────────────────────────────────────────────
    # МЕТОДЫ ДЛЯ workout_logs (история тренировок) ← НОВОЕ!
    # ──────────────────────────────────────────────────────────
    
    def log_workout(self, exercise_name, sets, reps, weight=None, user_session='default'):
        """Записывает тренировку в историю"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO workout_logs (exercise_name, sets, reps, weight, user_session)
                VALUES (?, ?, ?, ?, ?)
            ''', (exercise_name, sets, reps, weight, user_session))
            
            return True
    
    def get_workout_history(self, user_session='default', days=7):
        """Получает историю тренировок за последние N дней"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT exercise_name, sets, reps, weight, created_at
                FROM workout_logs
                WHERE user_session = ?
                AND created_at >= datetime('now', ?)
                ORDER BY created_at DESC
            ''', (user_session, f'-{days} days'))
            
            return cursor.fetchall()
    
    def get_workout_count(self, user_session='default'):
        """Возвращает количество записанных тренировок"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM workout_logs WHERE user_session = ?",
                (user_session,)
            )
            return cursor.fetchone()[0]