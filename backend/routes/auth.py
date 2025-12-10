from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from datetime import datetime
from pydantic import BaseModel, EmailStr
from jose import jwt, JWTError
from utils.db import (
    get_users_collection,
    get_user_by_email,
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    SECRET_KEY,
    ALGORITHM
)

router = APIRouter(prefix="/auth", tags=["Auth"])

# ---------------------------
# Pydantic models
# ---------------------------
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    token: str

# ---------------------------
# Register endpoint
# ---------------------------
@router.post("/register")
async def register(user: UserCreate):
    users_collection = get_users_collection()
    if users_collection is None:
        raise HTTPException(status_code=500, detail="Database not initialized")

    existing_user = await get_user_by_email(user.email)
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    hashed_pw = get_password_hash(user.password)
    result = await users_collection.insert_one({
        "email": user.email,
        "password_hash": hashed_pw,
        "created_at": datetime.utcnow(),
        "plan": {"type": "Free"}
    })
    return {"message": "User registered successfully", "id": str(result.inserted_id)}

# ---------------------------
# Login endpoint (OAuth2 / Swagger compatible)
# ---------------------------
@router.post("/login", response_model=Token)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    # form_data.username will contain email
    user_db = await get_user_by_email(form_data.username)
    if not user_db or not verify_password(form_data.password, user_db["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token(data={"sub": user_db["email"]})
    refresh_token = create_refresh_token(data={"sub": user_db["email"]})

    return Token(access_token=access_token, refresh_token=refresh_token)

# ---------------------------
# Refresh token endpoint
# ---------------------------
@router.post("/refresh", response_model=Token)
async def refresh_token(req: RefreshTokenRequest):
    try:
        payload = jwt.decode(req.token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        email = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

    access_token = create_access_token(data={"sub": email})
    refresh_token = create_refresh_token(data={"sub": email})

    return Token(access_token=access_token, refresh_token=refresh_token)
