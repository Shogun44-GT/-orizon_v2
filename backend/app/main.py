from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import router

app = FastAPI(
    title="Orizon API",
    description="ChatBot IA pour l'Orientation en E-Learning — Scoring Écologique & Data Souverain",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.get("/")
async def root():
    return {"project": "Orizon", "version": "2.0.0", "status": "running"}

@app.get("/health")
async def health():
    return {"status": "ok"}
