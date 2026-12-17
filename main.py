from pathlib import Path
from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import create_engine, Column, Integer, String, Float
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional

SQLALCHEMY_DATABASE_URL = "sqlite:///./cinema.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# --- Модели ---
class Movie(Base):
    __tablename__ = "movies"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    genre = Column(String)
    year = Column(Integer)
    rating = Column(Float)
    description = Column(String)
    emoji = Column(String)

class SessionModel(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True, index=True)
    movie_id = Column(Integer, index=True)
    date = Column(String)
    time = Column(String)
    hall = Column(String)
    price = Column(Integer)

class Ticket(Base):
    __tablename__ = "tickets"
    id = Column(Integer, primary_key=True, index=True)
    movie_title = Column(String, index=True)
    session_id = Column(Integer, index=True)
    seat_number = Column(String)
    customer_name = Column(String)
    status = Column(String, default="booked")
    paid = Column(String, default="pending")

Base.metadata.create_all(bind=engine)

# --- Схемы ---
class MovieCreate(BaseModel):
    title: str
    genre: str
    year: int
    rating: float
    description: str
    emoji: str

class MovieResponse(MovieCreate):
    id: int
    model_config = {"from_attributes": True}

class SessionCreate(BaseModel):
    movie_id: int
    date: str
    time: str
    hall: str
    price: int

class SessionResponse(SessionCreate):
    id: int
    model_config = {"from_attributes": True}

class TicketCreate(BaseModel):
    movie_title: str
    session_id: int
    seat_number: str
    customer_name: str

class TicketResponse(TicketCreate):
    id: int
    status: str
    paid: str
    model_config = {"from_attributes": True}

app = FastAPI(title="Cinema Ticket Booking Web App")
BASE_DIR = Path(__file__).resolve().parent

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- Заполнение начальными данными ---
def seed_data(db: Session):
    if db.query(Movie).count() == 0:
        movies = [
            Movie(title="Интерстеллар", genre="Фантастика", year=2014, rating=8.6, description="Путешествие сквозь червоточину ради спасения человечества.", emoji="🚀"),
            Movie(title="Начало", genre="Триллер", year=2010, rating=8.8, description="Вор проникает в сны, чтобы украсть идею.", emoji="🌀"),
            Movie(title="Матрица", genre="Фантастика", year=1999, rating=8.7, description="Хакер узнаёт, что мир — симуляция.", emoji="🕶️"),
            Movie(title="Дюна: Часть вторая", genre="Фантастика", year=2024, rating=8.5, description="Пол Атрейдес объединяется с фременами.", emoji="🏜️"),
            Movie(title="Оппенгеймер", genre="Драма", year=2023, rating=8.3, description="История создателя атомной бомбы.", emoji="💥"),
            Movie(title="Барби", genre="Комедия", year=2023, rating=7.0, description="Барби отправляется в реальный мир.", emoji="💖"),
            Movie(title="Гладиатор", genre="Боевик", year=2000, rating=8.5, description="Римский полководец становится гладиатором.", emoji="⚔️"),
            Movie(title="Побег из Шоушенка", genre="Драма", year=1994, rating=9.3, description="Несправедливо осуждённый банкир ищет свободу.", emoji="🔓"),
            Movie(title="Криминальное чтиво", genre="Триллер", year=1994, rating=8.9, description="Переплетённые истории гангстеров.", emoji="🍔"),
            Movie(title="Властелин колец", genre="Фэнтези", year=2001, rating=8.9, description="Хоббит должен уничтожить кольцо.", emoji="💍"),
            Movie(title="Форрест Гамп", genre="Драма", year=1994, rating=8.8, description="Жизнь простого человека на фоне истории.", emoji="🏃"),
            Movie(title="Джокер", genre="Драма", year=2019, rating=8.4, description="История становления безумного злодея.", emoji="🃏"),
        ]
        db.add_all(movies)
        db.commit()

        sessions = [
            SessionModel(movie_id=1, date="2026-12-20", time="18:00", hall="Зал 1", price=500),
            SessionModel(movie_id=1, date="2026-12-20", time="21:00", hall="Зал 2", price=600),
            SessionModel(movie_id=2, date="2026-12-21", time="19:00", hall="Зал 1", price=550),
            SessionModel(movie_id=3, date="2026-12-21", time="22:00", hall="Зал 3", price=450),
            SessionModel(movie_id=4, date="2026-12-22", time="17:00", hall="Зал 2", price=650),
            SessionModel(movie_id=5, date="2026-12-22", time="20:00", hall="Зал 1", price=700),
        ]
        db.add_all(sessions)
        db.commit()

# Сразу заполняем БД при загрузке модуля (важно для тестов и чистого окружения)
_init_db = SessionLocal()
try:
    seed_data(_init_db)
finally:
    _init_db.close()

# --- Страницы ---
@app.get("/")
def index_page():
    return FileResponse(BASE_DIR / "templates" / "index.html")

@app.get("/bookings")
def bookings_page():
    return FileResponse(BASE_DIR / "templates" / "bookings.html")

@app.get("/about")
def about_page():
    return FileResponse(BASE_DIR / "templates" / "about.html")

@app.get("/contacts")
def contacts_page():
    return FileResponse(BASE_DIR / "templates" / "contacts.html")

@app.get("/stats")
def stats_page():
    return FileResponse(BASE_DIR / "templates" / "stats.html")

# --- API: Фильмы (с поиском по названию) ---
@app.get("/api/movies", response_model=List[MovieResponse])
def get_movies(
    genre: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(Movie)
    if genre:
        query = query.filter(Movie.genre == genre)
    if search:
        query = query.filter(Movie.title.ilike(f"%{search}%"))
    return query.all()

@app.get("/api/movies/{movie_id}", response_model=MovieResponse)
def get_movie(movie_id: int, db: Session = Depends(get_db)):
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if not movie:
        raise HTTPException(status_code=404, detail="Фильм не найден")
    return movie

# --- API: Сеансы ---
@app.get("/api/sessions", response_model=List[SessionResponse])
def get_sessions(movie_id: Optional[int] = None, db: Session = Depends(get_db)):
    query = db.query(SessionModel)
    if movie_id:
        query = query.filter(SessionModel.movie_id == movie_id)
    return query.all()

@app.post("/api/sessions", response_model=SessionResponse)
def create_session(session: SessionCreate, db: Session = Depends(get_db)):
    db_session = SessionModel(**session.model_dump())
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return db_session

# --- API: Билеты ---
@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/tickets", response_model=TicketResponse)
def create_ticket(ticket: TicketCreate, db: Session = Depends(get_db)):
    db_ticket = Ticket(**ticket.model_dump())
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

@app.get("/tickets", response_model=List[TicketResponse])
def get_tickets(db: Session = Depends(get_db)):
    return db.query(Ticket).all()

@app.delete("/tickets/{ticket_id}")
def delete_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")
    db.delete(ticket)
    db.commit()
    return {"message": "Билет удалён"}

@app.put("/tickets/{ticket_id}/pay")
def pay_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")
    ticket.paid = "paid"
    db.commit()
    db.refresh(ticket)
    return {"message": "Билет оплачен"}

@app.put("/tickets/{ticket_id}/cancel")
def cancel_ticket(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Билет не найден")
    ticket.status = "cancelled"
    db.commit()
    db.refresh(ticket)
    return {"message": "Билет отменён"}

# --- Статистика ---
@app.get("/api/stats")
def get_stats(db: Session = Depends(get_db)):
    total = db.query(Ticket).count()
    paid = db.query(Ticket).filter(Ticket.paid == "paid").count()
    return {"total_tickets": total, "paid_tickets": paid, "pending_tickets": total - paid}

@app.on_event("startup")
def startup():
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()