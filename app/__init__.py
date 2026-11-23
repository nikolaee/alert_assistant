from pathlib import Path

from dotenv import load_dotenv

# Загружаем .env из корня проекта до импорта app.prompts / app.llm,
# чтобы os.getenv видел настройки.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
