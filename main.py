from fastapi import FastAPI
from app import router as password_router

app = FastAPI()
app.include_router(password_router)