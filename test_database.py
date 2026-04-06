# test_database.py
import unittest
import os
import sqlite3
from gym_database import GymDatabase

class TestGymDatabase(unittest.TestCase):
    
    def setUp(self):
        """Запускается перед каждым тестом"""
        self.test_db = GymDatabase('test_gym.db')
        # Очищаем базу перед тестом
        self._clear_db()
    
    def tearDown(self):
        """Запускается после каждого теста"""
        self._clear_db()
        # Удаляем тестовую базу
        if os.path.exists('test_gym.db'):
            os.remove('test_gym.db')
    
    def _clear_db(self):
        """Очищает таблицу exercises"""
        conn = sqlite3.connect('test_gym.db')
        conn.execute("DELETE FROM exercises")
        conn.commit()
        conn.close()
    
    # 🔹 ТЕСТ 1: Добавление упражнения
    def test_add_exercise_success(self):
        result = self.test_db.add_exercise("Приседания", "ноги", "beginner")
        self.assertTrue(result, "Упражнение должно добавиться")
    
    # 🔹 ТЕСТ 2: Защита от дублей
    def test_add_exercise_duplicate(self):
        self.test_db.add_exercise("Приседания", "ноги", "beginner")
        result = self.test_db.add_exercise("Приседания", "ноги", "beginner")
        self.assertFalse(result, "Дубль не должен добавиться")
    
    # 🔹 ТЕСТ 3: Поиск по группе мышц
    def test_get_exercises_by_muscle(self):
        self.test_db.add_exercise("Приседания", "ноги", "beginner")
        self.test_db.add_exercise("Жим лежа", "грудь", "intermediate")
        
        results = self.test_db.get_exercises_by_muscle("ноги")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0][0], "Приседания")
    
    # 🔹 ТЕСТ 4: Получить все упражнения
    def test_get_all_exercises(self):
        self.test_db.add_exercise("Приседания", "ноги", "beginner")
        self.test_db.add_exercise("Жим лежа", "грудь", "intermediate")
        
        results = self.test_db.get_all_exercises()
        self.assertEqual(len(results), 2)
    
    # 🔹 ТЕСТ 5: Пустая база
    def test_get_all_exercises_empty(self):
        results = self.test_db.get_all_exercises()
        self.assertEqual(len(results), 0)

if __name__ == '__main__':
    print("\n🧪 ЗАПУСК ТЕСТОВ БАЗЫ ДАННЫХ\n")
    print("=" * 60)
    unittest.main(verbosity=2)