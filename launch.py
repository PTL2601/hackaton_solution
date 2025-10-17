import os
import sys
import webbrowser
from threading import Timer


def open_browser():
    """Открыть браузер автоматически"""
    webbrowser.open_new("http://localhost:8501")


def main():
    print("🎯 ForceStaff MedVision - Запуск с правильной структурой")
    print("===========================================")

    # Проверяем что мы в правильной директории
    if not os.path.exists("app/main.py"):
        print("❌ Ошибка: Запускайте скрипт из корневой папки проекта")
        return

    print("✅ Найдена структура проекта")
    print("🚀 Запускаем Streamlit...")
    print("📱 Автоматически открываем браузер через 3 секунды...")

    # Открываем браузер через 3 секунды
    Timer(3, open_browser).start()

    # Запускаем Streamlit из папки app
    os.system(f'"{sys.executable}" -m streamlit run app/main.py')


if __name__ == "__main__":
    main()