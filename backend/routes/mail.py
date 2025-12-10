from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import List, Optional
from utils.db import get_mails_collection


router = APIRouter(prefix="/mail", tags=["Mail"])

# ---------------------------
# Pydantic Models
# ---------------------------

class MailBase(BaseModel):
    subject: str
    message: str
    sender: EmailStr
    receiver: EmailStr

class MailCreate(MailBase):
    pass

class Mail(MailBase):
    id: str
    timestamp: datetime

# ---------------------------
# Send Mail Endpoint
# ---------------------------

@router.post("/send", response_model=Mail)
async def send_mail(mail: MailCreate):
    mails_collection = get_mails_collection()
    if mails_collection is None:
        raise HTTPException(status_code=500, detail="Database not initialized")

    mail_data = {
        "subject": mail.subject,
        "message": mail.message,
        "sender": mail.sender,
        "receiver": mail.receiver,
        "timestamp": datetime.utcnow(),
    }

    result = await mails_collection.insert_one(mail_data)
    mail_data["id"] = str(result.inserted_id)
    return Mail(**mail_data)

# ---------------------------
# Get All Mails Endpoint
# ---------------------------

@router.get("/", response_model=List[Mail])
async def get_mails():
    mails_collection = get_mails_collection()
    if mails_collection is None:
        raise HTTPException(status_code=500, detail="Database not initialized")

    mails_cursor = mails_collection.find()
    mails = []
    async for mail in mails_cursor:
        mails.append(
            Mail(
                id=str(mail["_id"]),
                subject=mail["subject"],
                message=mail["message"],
                sender=mail["sender"],
                receiver=mail["receiver"],
                timestamp=mail["timestamp"],
            )
        )
    return mails
