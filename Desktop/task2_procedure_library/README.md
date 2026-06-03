# Flask Library

Короткий навчальний веб-додаток для обліку книг, авторів та позик у бібліотеці.

## Що реалізовано
- CRUD для книг і авторів (додавання, редагування, видалення, перегляд).
- Реєстрація видач і повернень книг (відстеження поточних позик).
- HTML-шаблони у папці `templates/` та стилі в `static/style.css`.
- Схема бази даних — `schema.sql`.

## Технології
- Python 3.x
- Flask
- SQLite (або інша СУБД за налаштуванням)

## Як запустити
1. Клонувати репозиторій (якщо потрібно):

```bash
git clone https://github.com/Leiyaaa/flask_library.git
cd flask_library
```

2. Створити і активувати віртуальне оточення (Windows PowerShell):

```powershell
python -m venv .venv
& .\.venv\Scripts\Activate.ps1
```

3. Встановити залежності:

```powershell
pip install -r requirements.txt
```

4. Запустити додаток:

```powershell
python app.py
```

5. Відкрити в браузері: `http://127.0.0.1:5001`

## Зауваження
- Сервер запущено в режимі розробки. Для продакшену використовуйте WSGI-сервер і додаткову конфігурацію безпеки.
- Для ініціалізації БД виконайте SQL із `schema.sql` (або налаштуйте автоматичну міграцію).

---

Якщо потрібно, підготую коротку захисну презентацію або розширений README з прикладами запитів і візуалізацією схем.
# Завдання 2. Flask + PostgreSQL: Campus Library

Міні-застосунок реалізує облік книг, авторів і видач у бібліотеці.

## Що реалізовано

- Flask-застосунок з акуратним HTML/CSS інтерфейсом.
- PostgreSQL база даних із пов'язаними таблицями:
  - `authors`;
  - `books`;
  - `loans`.
- Сторінки списку книг і видач.
- Перегляд однієї книги.
- Створення автора.
- Створення, редагування і видалення книги через форми.
- Видача книги через форму.
- Stored function PostgreSQL `issue_book`, яку Flask викликає через SQLAlchemy.
- Тригер `trg_books_updated_at` і `trg_authors_updated_at`, який автоматично оновлює поле `updated_at`.

## Запуск

1. Створити базу даних:

```sql
CREATE DATABASE campus_library;
```

2. Виконати SQL-схему:

```bash
psql -U postgres -d campus_library -f schema.sql
```

3. Створити та активувати віртуальне середовище:

```bash
python -m venv .venv
.venv\Scripts\activate
```

4. Встановити залежності:

```bash
pip install -r requirements.txt
```

5. Створити файл `.env` за прикладом `.env.example`.

6. Запустити застосунок:

```bash
python app.py
```

Адреса: `http://127.0.0.1:5001`.
