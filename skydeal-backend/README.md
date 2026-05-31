# SkyDeal Backend API 🛫

FastAPI бэкенд для платформы бронирования авиабилетов и туров.

---

## Быстрый старт

```bash
# 1. Установить зависимости
pip install -r requirements.txt

# 2. Заполнить БД тестовыми данными (опционально)
python seed.py

# 3. Запустить сервер
uvicorn main:app --reload --port 8000
```

Swagger документация: **http://localhost:8000/docs**

---

## Структура проекта

```
skydeal-backend/
├── main.py          # Точка входа, FastAPI app
├── database.py      # SQLAlchemy engine и сессия
├── models.py        # Модели БД (User, Ticket, Tour, Booking, Contact)
├── schemas.py       # Pydantic схемы для валидации
├── auth_utils.py    # JWT токены, хэширование паролей
├── seed.py          # Тестовые данные
├── requirements.txt
└── routers/
    ├── auth.py      # Регистрация / Вход
    ├── tickets.py   # Авиабилеты
    ├── tours.py     # Туры
    ├── bookings.py  # Бронирования
    └── contact.py   # Форма обратной связи
```

---

## API Эндпоинты

### 🔐 Auth
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/auth/register` | Регистрация |
| POST | `/api/auth/login` | Вход, получение JWT токена |
| GET  | `/api/auth/me` | Профиль текущего пользователя |

### ✈️ Билеты
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/tickets` | Все билеты с фильтрацией |
| GET | `/api/tickets/{id}` | Один билет |
| POST | `/api/tickets` | Создать билет |
| DELETE | `/api/tickets/{id}` | Снять с продажи |

**Фильтры для GET /api/tickets:**
- `origin` — город отправления
- `destination` — город назначения
- `date` — дата вылета (YYYY-MM-DD)
- `max_price` — максимальная цена
- `min_seats` — минимум мест

### 🏖 Туры
| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/api/tours` | Все туры с фильтрацией |
| GET | `/api/tours/{id}` | Один тур |
| POST | `/api/tours` | Создать тур |
| PUT | `/api/tours/{id}` | Обновить тур |
| DELETE | `/api/tours/{id}` | Снять с продажи |

### 📋 Бронирования *(требует JWT)*
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/bookings` | Забронировать билет или тур |
| GET | `/api/bookings/my` | Мои бронирования |
| GET | `/api/bookings/{id}` | Одно бронирование |
| PATCH | `/api/bookings/{id}/status` | Изменить статус (pending/confirmed/cancelled) |

### 📬 Контакты
| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/contact` | Отправить сообщение |
| GET | `/api/contact` | Все сообщения |

---

## Авторизация

После логина/регистрации сервер возвращает `access_token`. Передавайте его в заголовке:

```
Authorization: Bearer <token>
```

---

## Пример запроса

```bash
# Регистрация
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Алишер","email":"ali@mail.com","password":"secret123"}'

# Поиск билетов Ташкент → Дубай
curl "http://localhost:8000/api/tickets?origin=Ташкент&destination=Дубай&max_price=400"

# Бронирование (с токеном)
curl -X POST http://localhost:8000/api/bookings \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"ticket_id":1,"passengers":2}'
```
