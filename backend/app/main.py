from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import employees, insights


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables when the real server starts (not during test imports)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Salary Management API",
    description="HR Salary Management Tool for 10,000 employees",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employees.router)
app.include_router(insights.router)


@app.get("/health")
def health():
    return {"status": "ok"}

