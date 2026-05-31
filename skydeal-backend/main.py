from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database import create_tables
from routers import tickets, tours, bookings, auth, contact


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(
    title="SkyDeal API",
    description="Backend API для платформы бронирования авиабилетов и туров SkyDeal",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,     prefix="/api/auth",     tags=["Auth"])
app.include_router(tickets.router,  prefix="/api/tickets",  tags=["Tickets"])
app.include_router(tours.router,    prefix="/api/tours",    tags=["Tours"])
app.include_router(bookings.router, prefix="/api/bookings", tags=["Bookings"])
app.include_router(contact.router,  prefix="/api/contact",  tags=["Contact"])


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "app": "SkyDeal API", "version": "1.0.0"}
