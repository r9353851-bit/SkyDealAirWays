"""
Run once to populate the database with sample data:
  python seed.py
"""
from datetime import datetime, timedelta
from database import SessionLocal, create_tables
import models

create_tables()
db = SessionLocal()

# ─── TICKETS ──────────────────────────────────────────────────────────────────
tickets = [
    models.Ticket(
        flight_number="HY101", airline="Uzbekistan Airways",
        origin="Ташкент", destination="Стамбул",
        departure_time=datetime.now() + timedelta(days=3),
        arrival_time=datetime.now() + timedelta(days=3, hours=5),
        price=350.0, seats_total=180, seats_left=72,
    ),
    models.Ticket(
        flight_number="HY205", airline="Uzbekistan Airways",
        origin="Ташкент", destination="Дубай",
        departure_time=datetime.now() + timedelta(days=5),
        arrival_time=datetime.now() + timedelta(days=5, hours=4),
        price=290.0, seats_total=200, seats_left=145,
    ),
    models.Ticket(
        flight_number="S7 801", airline="S7 Airlines",
        origin="Ташкент", destination="Москва",
        departure_time=datetime.now() + timedelta(days=2),
        arrival_time=datetime.now() + timedelta(days=2, hours=3, minutes=40),
        price=180.0, seats_total=150, seats_left=30,
    ),
    models.Ticket(
        flight_number="FZ 771", airline="flydubai",
        origin="Ташкент", destination="Дубай",
        departure_time=datetime.now() + timedelta(days=7),
        arrival_time=datetime.now() + timedelta(days=7, hours=3, minutes=50),
        price=220.0, seats_total=160, seats_left=88,
    ),
    models.Ticket(
        flight_number="TK 349", airline="Turkish Airlines",
        origin="Ташкент", destination="Лондон",
        departure_time=datetime.now() + timedelta(days=10),
        arrival_time=datetime.now() + timedelta(days=10, hours=9),
        price=620.0, seats_total=250, seats_left=110,
    ),
]

# ─── TOURS ────────────────────────────────────────────────────────────────────
tours = [
    models.Tour(
        title="Золотой Стамбул — 7 дней",
        description="Незабываемое путешествие по Стамбулу: Голубая мечеть, Гранд Базар, Босфор.",
        destination="Стамбул, Турция",
        duration=7, price=899.0, max_people=20, people_left=8,
        includes="Перелёт,Отель 4*, Завтраки,Экскурсии,Трансфер",
        image_url="https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=800",
    ),
    models.Tour(
        title="Дубай: Роскошь пустыни — 5 дней",
        description="Бурдж-Халифа, сафари в пустыне, золотые рынки и пляжи Персидского залива.",
        destination="Дубай, ОАЭ",
        duration=5, price=1199.0, max_people=15, people_left=5,
        includes="Перелёт,Отель 5*,Полупансион,Сафари,Трансфер",
        image_url="https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=800",
    ),
    models.Tour(
        title="Таиланд — остров Пхукет, 10 дней",
        description="Кристально чистые воды, джунгли, тайская кухня и незабываемый отдых.",
        destination="Пхукет, Таиланд",
        duration=10, price=1450.0, max_people=25, people_left=12,
        includes="Перелёт,Отель 4*,Завтраки,Экскурсии,Страховка",
        image_url="https://images.unsplash.com/photo-1589394815804-964ed0be2eb5?w=800",
    ),
    models.Tour(
        title="Бали — остров богов, 8 дней",
        description="Рисовые террасы, храмы, серфинг и спа-процедуры на самом красивом острове.",
        destination="Бали, Индонезия",
        duration=8, price=1280.0, max_people=18, people_left=7,
        includes="Перелёт,Вилла с бассейном,Завтраки,Экскурсии",
        image_url="https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=800",
    ),
    models.Tour(
        title="Шарм-эль-Шейх — All Inclusive, 7 дней",
        description="Красное море, коралловые рифы, дайвинг и полный релакс.",
        destination="Шарм-эль-Шейх, Египет",
        duration=7, price=750.0, max_people=30, people_left=20,
        includes="Перелёт,Отель 5* AI,All Inclusive,Дайвинг,Трансфер",
        image_url="https://images.unsplash.com/photo-1539768942893-daf2e66c2c72?w=800",
    ),
]

db.add_all(tickets)
db.add_all(tours)
db.commit()
db.close()

print("✅ База данных заполнена тестовыми данными!")
print(f"   Билетов: {len(tickets)}")
print(f"   Туров:   {len(tours)}")
