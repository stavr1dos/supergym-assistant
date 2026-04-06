# rag_setup.py
from openai import OpenAI
from config import BASE_URL, API_KEY, FOLDER_ID
import glob
import time

# Создаём клиента
client = OpenAI(
    base_url=BASE_URL,
    api_key=API_KEY,
    project=FOLDER_ID
)

print("🚀 Настройка RAG для SuperGYM\n")

# ─────────────────────────────────────────────────────────────
# 1. Создаём векторное хранилище
# ─────────────────────────────────────────────────────────────

print("📦 Создаём векторное хранилище...")
vector_store = client.vector_stores.create(name='supergym_knowledge_base')
print(f"✅ Векторное хранилище создано!")
print(f"   ID: {vector_store.id}")
print(f"   Имя: {vector_store.name}")

# ─────────────────────────────────────────────────────────────
# 2. Загружаем файлы из папки data/text-kb
# ─────────────────────────────────────────────────────────────

print("\n📁 Загружаем файлы базы знаний...")

files_uploaded = []

for filepath in glob.glob('data/text-kb/*.txt'):
    filename = filepath.split('/')[-1]
    print(f"   📄 Загружаем: {filename}")
    
    try:
        # Загружаем файл в облако
        with open(filepath, 'rb') as f:
            file_obj = client.files.create(file=f, purpose='assistants')
        
        # Добавляем файл в векторное хранилище
        client.vector_stores.files.create(
            vector_store_id=vector_store.id,
            file_id=file_obj.id
        )
        
        files_uploaded.append(filename)
        print(f"      ✅ {filename} загружен")
        
    except Exception as e:
        print(f"      ❌ Ошибка: {e}")

print(f"\n✅ Загружено файлов: {len(files_uploaded)}")

# ─────────────────────────────────────────────────────────────
# 3. Ждём завершения индексации
# ─────────────────────────────────────────────────────────────

print("\n⏳ Ожидаем индексацию файлов (это может занять 10-30 секунд)...")
time.sleep(15)  # Ждём индексацию

# Проверяем статус
store_status = client.vector_stores.retrieve(vector_store_id=vector_store.id)
print(f"✅ Индексация завершена!")
print(f"   Статус: {store_status.status}")
print(f"   Файлов: {store_status.file_counts.total}")

# ─────────────────────────────────────────────────────────────
# 4. Сохраняем ID хранилища для использования
# ─────────────────────────────────────────────────────────────

print("\n💾 Сохраняем ID векторного хранилища...")

with open('vector_store_id.txt', 'w') as f:
    f.write(vector_store.id)

print(f"✅ ID сохранён в vector_store_id.txt")
print(f"   ID: {vector_store.id}")

print("\n" + "=" * 60)
print("🎉 RAG настроен! Теперь можно использовать в ассистенте.")
print("=" * 60)