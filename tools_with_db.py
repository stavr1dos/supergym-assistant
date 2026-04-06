# tools_with_db.py
from pydantic import BaseModel, Field
from typing import Optional
from gym_database import GymDatabase

# ─────────────────────────────────────────────────────────────
# ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ
# ─────────────────────────────────────────────────────────────

db = GymDatabase('gym.db')

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 1: Записать тренировку
# ─────────────────────────────────────────────────────────────

class LogWorkout(BaseModel):
    """
    Записывает выполненную тренировку в историю.
    Используй, когда пользователь сообщает о сделанных подходах/повторениях.
    """
    название: str = Field(description="Название упражнения (например: приседания, отжимания)", min_length=2)
    подходы: int = Field(description="Количество подходов", ge=1, le=100)
    повторения: int = Field(description="Количество повторений в подходе", ge=1, le=1000)
    вес: Optional[float] = Field(default=None, description="Вес в кг (если есть)", ge=0)
    пользователь: Optional[str] = Field(default="default", description="ID пользователя/сессии")
    
    def process(self, session_id: str) -> str:
        """Вызывается агентом для записи тренировки"""
        try:
            db.log_workout(
                exercise_name=self.название,
                sets=self.подходы,
                reps=self.повторения,
                weight=self.вес,
                user_session=self.пользователь or session_id
            )
            
            weight_str = f", вес {self.вес} кг" if self.вес else ""
            return f"✅ Записано: {self.название} — {self.подходы}×{self.повторения}{weight_str}"
            
        except Exception as e:
            return f"❌ Ошибка записи: {e}"

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 2: Получить историю тренировок
# ─────────────────────────────────────────────────────────────

class GetWorkoutHistory(BaseModel):
    """
    Возвращает историю тренировок пользователя.
    Используй, когда пользователь спрашивает "что я сделал?", "покажи историю".
    """
    дней: Optional[int] = Field(default=7, description="За сколько дней показать историю", ge=1, le=30)
    пользователь: Optional[str] = Field(default="default", description="ID пользователя/сессии")
    
    def process(self, session_id: str) -> str:
        """Вызывается агентом для получения истории"""
        try:
            history = db.get_workout_history(
                user_session=self.пользователь or session_id,
                days=self.дней
            )
            
            if not history:
                return f"📭 За последние {self.дней} дней тренировок не найдено"
            
            lines = [f"📋 Ваши тренировки за последние {self.дней} дней:"]
            for exercise_name, sets, reps, weight, created_at in history:
                weight_str = f", {weight} кг" if weight else ""
                lines.append(f"  • {exercise_name}: {sets}×{reps}{weight_str}")
            
            return "\n".join(lines)
            
        except Exception as e:
            return f"❌ Ошибка чтения: {e}"

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 3: Получить все упражнения (справочник)
# ─────────────────────────────────────────────────────────────

class GetAllExercises(BaseModel):
    """
    Возвращает все упражнения из справочника клуба.
    Используй, когда пользователь спрашивает "какие упражнения есть?", "что можно делать?".
    """
    
    def process(self, session_id: str) -> str:
        """Вызывается агентом для получения справочника"""
        try:
            exercises = db.get_all_exercises()
            
            if not exercises:
                return "📭 Справочник упражнений пуст"
            
            lines = [f"📚 Доступные упражнения ({len(exercises)}):"]
            for name, muscle, difficulty in exercises:
                lines.append(f"  • {name} — {muscle} ({difficulty})")
            
            return "\n".join(lines)
            
        except Exception as e:
            return f"❌ Ошибка чтения: {e}"

# ─────────────────────────────────────────────────────────────
# РЕГИСТРАЦИЯ ВСЕХ ИНСТРУМЕНТОВ
# ─────────────────────────────────────────────────────────────

PYDANTIC_TOOLS_DB = [LogWorkout, GetWorkoutHistory, GetAllExercises]

# Быстрый доступ по имени
TOOL_MAP_DB = {cls.__name__: cls for cls in PYDANTIC_TOOLS_DB}