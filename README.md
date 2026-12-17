# 🎬 Cinema Booking App

Веб-приложение для бронирования билетов в кино на FastAPI + SQLite + HTML/JS.

## Возможности
- Выбор фильма, сеанса и места
- Бронирование, оплата и отмена билетов
- Поиск фильмов по названию
- Страница статистики продаж

## Запуск локально
pip install -r requirements.txt
uvicorn main:app --reload

## Docker
docker build -t cinema-app .
docker run -p 8000:8000 cinema-app

## CI/CD
- GitHub Actions: автотесты (`pytest`) при каждом пуше
- Автосборка и публикация Docker-образа в `ghcr.io/iivvlevv/cinema-booking-app:latest`
