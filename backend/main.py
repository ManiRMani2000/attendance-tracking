import sys
import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Fix asyncio loop issue on Windows
if sys.platform.startswith("win"):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# -----------------------------
# Import routers
# -----------------------------
from routes.auth import router as auth_router
from routes.account import router as account_router
from routes.mail import router as mail_router
from routes.stream import router as stream_router
from routes.object_tracking import router as object_router
# other routers can be added similarly

# Import DB init
from utils.db import init_db

# -----------------------------
# FastAPI app
# -----------------------------
app = FastAPI(title="AttentionKart API")

# -----------------------------
# CORS settings
# -----------------------------
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "*",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Include routers
# -----------------------------
app.include_router(auth_router)
app.include_router(account_router)
app.include_router(mail_router)
app.include_router(stream_router)
app.include_router(object_router)
# include other routers here

# -----------------------------
# Initialize DB on startup
# -----------------------------
init_db(app)

# -----------------------------
# Root endpoint
# -----------------------------
@app.get("/")
def root():
    return {"message": "API is running"}

# -----------------------------
# Run app
# -----------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
