# Менеджер управления задачами

Учебное монолитное веб-приложение на Django для ведения персонального списка задач.

## Стек

- Python 3.11+
- Django 5.2
- SQLite 3
- HTML5 / CSS3 (без JS)

## Установка и запуск

```bash
python -m venv venv
pip install django
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
