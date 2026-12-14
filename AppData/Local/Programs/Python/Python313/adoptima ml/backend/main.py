from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://localhost:4173",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"Hello, {name}!"}


@app.get("/search")
def search(name: str):
    return {"message": f"Searching for {name}..."}


class User(BaseModel):
    name: str
    age: int


@app.post("/user")
def create_user(user: User):
    return {
        "message": f"Hello {user.name}",
        "age": user.age
    }


class PredictionRequest(BaseModel):
    age: int
    gender: str
    userIncome: float
    education: str
    occupation: str
    adCategory: str
    adType: str
    productCategory: str
    campaignType: str
    adPosition: str
    adDuration: int
    deviceType: str
    operatingSystem: str
    browser: str
    location: str
    timeOfDay: str
    dayOfWeek: str
    timeOnSite: int
    pagesVisited: int
    previousClicks: int
    previousImpressions: int
    sessionDuration: int
    priorInteractions: int


@app.post("/predict")
def predict(request: PredictionRequest):
    score = min(
        max(
            0.08
            + request.pagesVisited * 0.015
            + request.previousClicks * 0.02
            + request.timeOnSite / 800
            + request.adDuration / 60
            + request.priorInteractions * 0.01,
            0.05,
        ),
        0.95,
    )
    return {
        "probability": score,
        "result": "Likely to Click" if score > 0.5 else "Unlikely to Click",
        "threshold": 0.28,
        "timestamp": datetime.now().astimezone().isoformat(),
    }