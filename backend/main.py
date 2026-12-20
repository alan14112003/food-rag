import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from core.db import db
from api.routes import auth, recipes, users, chat
from services.rag_service import RAGService
import os

app = FastAPI(
    title="Food RAG System API",
    description="Backend for Food RAG System with Google Login and Recipe Recommendations",
    version="1.0.0"
)

# CORS Middleware
origins = [
    "http://localhost",
    "http://localhost:3000", # React/Next.js default
    "http://localhost:8000",
    "http://192.168.1.238:3000",  # LAN access for frontend
    "http://192.168.1.238:8000",  # LAN access for backend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Connection Events
@app.on_event("startup")
async def startup_db_client():
    db.connect()
    # Initialize RAG Service on startup to warm up cache/index
    # This might take a few seconds
    RAGService.get_instance()

@app.on_event("shutdown")
async def shutdown_db_client():
    db.close()

# Include Routers
app.include_router(auth.router)
app.include_router(recipes.router)
app.include_router(users.router)
app.include_router(chat.router)

# Serve static images from Food_Images folder (in project root)
IMAGES_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Food_Images")
if os.path.exists(IMAGES_DIR):
    app.mount("/images", StaticFiles(directory=IMAGES_DIR), name="images")

@app.get("/")
async def root():
    return {"message": "Welcome to Food RAG System API"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
