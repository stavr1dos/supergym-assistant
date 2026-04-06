# tools_final.py
from pydantic import BaseModel, Field
from typing import Optional, List
from gym_database import GymDatabase
import os
import re

# ─────────────────────────────────────────────────────────────
# ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ
# ─────────────────────────────────────────────────────────────

db = GymDatabase('gym.db')

# ─────────────────────────────────────────────────────────────
# БАЗА ЗНАНИЙ (RAG) — из tools_combined.py
# ─────────────────────────────────────────────────────────────

class KnowledgeBase:
    """Локальная база знаний для поиска по файлам"""
    
    def __init__(self, data_folder='data/text-kb'):
        self.data_folder = data_folder
        self.chunks = []
        self.load_files()
    
    def load_files(self):
        """Загружает файлы и разбивает на фрагменты"""
        if not os.path.exists(self.data_folder):
            return
        
        for filename in sorted(os.listdir(self.data_folder)):
            if filename.endswith('.txt'):
                filepath = os.path.join(self.data_folder, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                chunks = self._split_by_headers(content, filename)
                self.chunks.extend(chunks)
    
    def _split_by_headers(self, text, filename):
        """Разбивает текст по заголовкам ##"""
        chunks = []
        current_chunk = ""
        current_title = ""
        
        lines = text.split('\n')
        for line in lines:
            if line.startswith('## '):
                if current_chunk:
                    chunks.append({
                        "source": filename,
                        "title": current_title,
                        "content": current_chunk.strip()
                    })
                current_title = line.replace('## ', '')
                current_chunk = line + '\n'
            else:
                current_chunk += line + '\n'
        
        if current_chunk:
            chunks.append({
                "source": filename,
                "title": current_title,
                "content": current_chunk.strip()
            })
        
        return chunks
    
    def _normalize_text(self, text):
        """Нормализует текст для поиска"""
        text = text.lower()
        text = re.sub(r'[^\w\sа-яё]', ' ', text)
        return ' '.join(text.split())
    
    def search(self, query, top_k=3):
        """Ищет фрагменты по ключевым словам"""
        if not self.chunks:
            return []
        
        query_norm = self._normalize_text(query)
        query_words = set(query_norm.split())
        
        synonyms = {
            'расписание': ['расписание', 'понедельник', 'вторник', 'среда', 
                          'четверг', 'пятница', 'суббота', 'воскресенье'],
            'тренер': ['тренер', 'петрова', 'сидоров', 'козлова', 'волков'],
            'полотенце': ['полотенце', 'полотенца', 'душ', 'раздевалка'],
        }
        
        expanded_words = set(query_words)
        for word in query_words:
            if word in synonyms:
                expanded_words.update(synonyms[word])
        
        results = []
        for chunk in self.chunks:
            content_norm = self._normalize_text(chunk["content"])
            title_norm = self._normalize_text(chunk["title"])
            
            matches = sum(1 for w in expanded_words if len(w) > 2 and w in content_norm)
            
            if any(len(w) > 2 and w in title_norm for w in expanded_words):
                matches += 10
            
            if matches > 0:
                results.append({**chunk, "score": matches})
        
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

# Глобальный экземпляр базы знаний
kb = KnowledgeBase()

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 1: Записать тренировку (БД)
# ─────────────────────────────────────────────────────────────

class LogWorkout(BaseModel):
    """Записывает выполненную тренировку в историю"""
    название: str = Field(description="Название упражнения", min_length=2)
    подходы: int = Field(description="Количество подходов", ge=1, le=100)
    повторения: int = Field(description="Количество повторений", ge=1, le=1000)
    вес: Optional[float] = Field(default=None, description="Вес в кг", ge=0)
    # ← Убрали поле "пользователь" — будем брать из session_id
    
    def process(self, session_id: str) -> str:
        try:
            db.log_workout(
                exercise_name=self.название,
                sets=self.подходы,
                reps=self.повторения,
                weight=self.вес,
                user_session=session_id  # ← Используем session_id напрямую
            )
            weight_str = f", вес {self.вес} кг" if self.вес else ""
            return f"✅ Записано: {self.название} — {self.подходы}×{self.повторения}{weight_str}"
        except Exception as e:
            return f"❌ Ошибка записи: {e}"

# ─────────────────────────────────────────────────────────────
# ИНСТРУМЕНТ 2: История тренировок (БД)
# ─────────────────────────────────────────────────────────────

class GetWorkoutHistory(BaseModel):
    """Возвращает историю тренировок пользователя"""
    дней: Optional[int] = Field(default=7, description="За сколько дней", ge=1, le=30)
    # ← Убрали поле "пользователь" — будем брать из session_id
    
    def process(self, session_id: str) -> str:
        try:
            history = db.get_workout_history(
                user_session=session_id,  # ← Используем session_id напрямую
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
# ИНСТРУМЕНТ 3: Поиск в базе знаний (RAG)
# ─────────────────────────────────────────────────────────────

class SearchKnowledgeBase(BaseModel):
    """Ищет информацию в базе знаний клуба (расписание, тренеры, правила)"""
    запрос: str = Field(description="Поисковый запрос", min_length=2)
    
    def process(self, session_id: str) -> str:
        results = kb.search(self.запрос, top_k=3)
        
        if not results:
            return "📭 Информация не найдена в базе знаний клуба"
        
        lines = ["📚 Найдено в базе знаний SuperGYM:"]
        for i, r in enumerate(results, 1):
            lines.append(f"\n--- {r['title']} ---")
            lines.append(r['content'][:400])
        
        return "\n".join(lines)

# ─────────────────────────────────────────────────────────────
# РЕГИСТРАЦИЯ ВСЕХ ИНСТРУМЕНТОВ
# ─────────────────────────────────────────────────────────────

PYDANTIC_TOOLS_FINAL = [LogWorkout, GetWorkoutHistory, SearchKnowledgeBase]
TOOL_MAP_FINAL = {cls.__name__: cls for cls in PYDANTIC_TOOLS_FINAL}