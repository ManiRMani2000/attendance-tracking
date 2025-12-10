from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from datetime import datetime
from bson import ObjectId
from fastapi.responses import StreamingResponse
from io import BytesIO
from jose import jwt, JWTError
from fastapi.security import OAuth2PasswordBearer

from utils.db import (
    get_fs,
    get_accounts_collection,
    get_user_by_email,
    SECRET_KEY,
    ALGORITHM,
)

router = APIRouter(prefix="/account", tags=["Account"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_email(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return email
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

@router.get("/me")
async def get_account(token: str = Depends(oauth2_scheme)):
    email = get_current_email(token)

    user = await get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    accounts_collection = get_accounts_collection()
    account = await accounts_collection.find_one({"email": email})

    if account:
        account["_id"] = str(account["_id"])
        if "profile_image" in account:
            account["profile_image"] = str(account["profile_image"])
        return account
    else:
        return {
            "email": email,
            "name": "",
            "phone": "",
            "address": "",
            "country": "",
            "state": "",
            "city": "",
            "zip": "",
            "profile_image": None
        }

@router.put("/me")
async def update_account(update_data: dict, token: str = Depends(oauth2_scheme)):
    email = get_current_email(token)
    accounts_collection = get_accounts_collection()
    if accounts_collection is None:
        raise HTTPException(status_code=500, detail="Database not initialized")

    allowed_fields = ["name", "phone", "address", "country", "state", "city", "zip"]
    filtered_data = {k: v for k, v in update_data.items() if k in allowed_fields}
    filtered_data["updated_at"] = datetime.utcnow()

    await accounts_collection.update_one(
        {"email": email},
        {"$set": filtered_data, "$setOnInsert": {"email": email}},
        upsert=True
    )
    return {"message": "Account saved successfully"}

@router.post("/me/upload-profile-image")
async def upload_profile_image(file: UploadFile = File(...), token: str = Depends(oauth2_scheme)):
    email = get_current_email(token)
    user = await get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    fs = get_fs()
    contents = await file.read()
    file_id = await fs.upload_from_stream(
        file.filename,
        BytesIO(contents),
        metadata={"contentType": file.content_type}
    )

    accounts_collection = get_accounts_collection()
    await accounts_collection.update_one(
        {"email": email},
        {"$set": {"profile_image": file_id, "updated_at": datetime.utcnow()}},
        upsert=True
    )
    return {"message": "Profile image uploaded successfully", "file_id": str(file_id)}

@router.get("/me/download-profile-image")
async def download_profile_image(token: str = Depends(oauth2_scheme)):
    email = get_current_email(token)

    accounts_collection = get_accounts_collection()
    account = await accounts_collection.find_one({"email": email})
    if not account or "profile_image" not in account:
        raise HTTPException(status_code=404, detail="Profile image not found")

    fs = get_fs()
    file_id = account["profile_image"]
    grid_out = await fs.open_download_stream(ObjectId(file_id))
    contents = await grid_out.read()

    return StreamingResponse(
        BytesIO(contents),
        media_type=grid_out.metadata.get("contentType", "application/octet-stream"),
        headers={"Content-Disposition": f"inline; filename={grid_out.filename}"}
    )
