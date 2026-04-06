# tools_pydantic.py
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import uuid

# ─────────────────────────────────────────────────────────────
# ХРАНИЛИЩЕ ДАННЫХ (в памяти)
# ─────────────────────────────────────────────────────────────

exercise_db = {}

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 1: Запись упражнения
# ─────────────────────────────────────────────────────────────

class Exercise(BaseModel):
    """
    Записывает информацию о выполненном упражнении в журнал тренировок.
    Используй, когда пользователь сообщает о сделанных подходах/повторениях.
    """
    название: str = Field(description="Название упражнения (например: приседания, отжимания, жим лежа)")
    подходы: int = Field(description="Количество подходов", ge=1, le=100)
    повторения: int = Field(description="Количество повторений в каждом подходе", ge=1, le=1000)
    вес: Optional[float] = Field(default=None, description="Вес в кг (если применимо)", ge=0)
    тип: Optional[str] = Field(default=None, description="Тип упражнения: кардио или силовое", pattern="^(кардио|силовое)$")
    
    def process(self, session_id: str) -> str:
        """Обрабатывает добавление упражнения"""
        # Инициализируем сессию если нужно
        if session_id not in exercise_db:
            exercise_db[session_id] = []
        
        # Создаём запись
        record = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now().isoformat(),
            "session_id": session_id,
            **self.model_dump()  # Конвертируем объект в словарь
        }
        
        exercise_db[session_id].append(record)
        
        return f"✅ Упражнение '{self.название}' записано: {self.подходы}×{self.повторения}" + (f", вес {self.вес} кг" if self.вес else "")

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 2: Список упражнений
# ─────────────────────────────────────────────────────────────

class ListExercises(BaseModel):
    """
    Возвращает список выполненных упражнений для пользователя.
    Используй, когда пользователь спрашивает "что я сделал?", "покажи историю", "какие упражнения я записал".
    """
    дней: Optional[int] = Field(default=7, description="За сколько последних дней показать упражнения", ge=1, le=30)
    
    def process(self, session_id: str) -> str:
        """Возвращает список упражнений для сессии"""
        if session_id not in exercise_db or not exercise_db[session_id]:
            return "📭 У вас пока нет записанных упражнений. Начните тренировку и я запишу результаты!"
        
        # Фильтруем по дате
        cutoff = datetime.now().timestamp() - (self.дней * 24 * 60 * 60)
        recent = [
            ex for ex in exercise_db[session_id] 
            if datetime.fromisoformat(ex["timestamp"]).timestamp() > cutoff
        ]
        
        if not recent:
            return f"📭 За последние {self.дней} дней упражнений не записано."
        
        # Формируем ответ
        lines = [f"📋 Ваши упражнения за последние {self.дней} дней:"]
        for i, ex in enumerate(recent, 1):
            weight = f", {ex['вес']} кг" if ex.get('вес') else ""
            lines.append(f"{i}. {ex['название']}: {ex['подходы']}×{ex['повторения']}{weight}")
        
        return "\n".join(lines)

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 3: Расчёт калорий (Pydantic версия)
# ─────────────────────────────────────────────────────────────

class CalculateCalories(BaseModel):
    """
    Рассчитывает примерное количество сожжённых калорий за тренировку.
    Используй, когда пользователь спрашивает о калориях, энергозатратах, "сколько я сжёг".
    """
    упражнение: str = Field(description="Название упражнения (бег, ходьба, плавание, велосипед, приседания, отжимания)")
    длительность: int = Field(description="Продолжительность в минутах", ge=1, le=300)
    интенсивность: Optional[str] = Field(default="moderate", description="Интенсивность: low (низкая), moderate (средняя), high (высокая)", pattern="^(low|moderate|high)$")
    вес_кг: Optional[float] = Field(default=70, description="Вес пользователя в кг", ge=30, le=300)
    
    def process(self, session_id: str) -> str:
        """Рассчитывает калории и возвращает результат"""
        # MET значения для разных упражнений
        met_values = {
            "бег": {"low": 7, "moderate": 9, "high": 12},
            "ходьба": {"low": 3, "moderate": 4, "high": 5},
            "плавание": {"low": 5, "moderate": 7, "high": 10},
            "велосипед": {"low": 4, "moderate": 6, "high": 8},
            "приседания": {"low": 3, "moderate": 5, "high": 7},
            "отжимания": {"low": 3, "moderate": 5, "high": 8},
            "по умолчанию": {"low": 3, "moderate": 5, "high": 7}
        }
        
        # Получаем MET
        exercise_key = self.упражнение.lower()
        met_dict = met_values.get(exercise_key, met_values["по умолчанию"])
        met = met_dict.get(self.интенсивность, met_dict["moderate"])
        
        # Формула: MET × вес × время(часы)
        calories = met * self.вес_кг * (self.длительность / 60)
        
        return f"🔥 За {self.длительность} мин {self.упражнение} ({self.интенсивность}) при весе {self.вес_кг} кг вы сожгли примерно **{round(calories)} ккал**!"

# ─────────────────────────────────────────────────────────────
# РЕГИСТРАЦИЯ ВСЕХ ИНСТРУМЕНТОВ
# ─────────────────────────────────────────────────────────────

# Список всех инструментов-классов
PYDANTIC_TOOLS = [Exercise, ListExercises, CalculateCalories]

# Быстрый доступ по имени
TOOL_MAP = {cls.__name__: cls for cls in PYDANTIC_TOOLS}