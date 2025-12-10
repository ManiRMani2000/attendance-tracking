from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from fastapi import FastAPI
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorGridFSBucket
import logging

# ---------------- CONFIG ----------------
SECRET_KEY = "mysecretkey123"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "Dashboard"

# ---------------- PASSWORD & AUTH ----------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# ---------------- GLOBALS ----------------
client: AsyncIOMotorClient = None
db: AsyncIOMotorDatabase = None

_users_collection = None
_accounts_collection = None
_detections_collection = None
_cameras_collection = None
_mails_collection = None
_vehicle_logs_collection = None
_fs: AsyncIOMotorGridFSBucket = None

# ---------------- LOGGING ----------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("db_helper")

# ---------------- COLLECTION GETTERS ----------------
def get_users_collection():
    return _users_collection

def get_accounts_collection():
    return _accounts_collection

def get_detections_collection():
    return _detections_collection

def get_cameras_collection():
    return _cameras_collection

def get_mails_collection():
    return _mails_collection

def get_vehicle_logs_collection():
    return _vehicle_logs_collection

def get_fs():
    return _fs

# ---------------- PASSWORD HELPERS ----------------
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

# ---------------- JWT HELPERS ----------------
def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict) -> str:
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    return jwt.encode({"sub": data["sub"], "exp": expire, "type": "refresh"}, SECRET_KEY, algorithm=ALGORITHM)

# ---------------- USER HELPERS ----------------
async def get_user_by_email(email: str):
    if _users_collection is None:
        return None
    return await _users_collection.find_one({"email": email})

# ---------------- INIT ----------------
def init_db(app: FastAPI):
    @app.on_event("startup")
    async def startup_db_client():
        global client, db
        global _users_collection, _accounts_collection
        global _detections_collection, _cameras_collection
        global _mails_collection, _vehicle_logs_collection
        global _fs

        try:
            client = AsyncIOMotorClient(MONGO_URI)
            db = client[DB_NAME]

            _users_collection = db["users"]
            _accounts_collection = db["accounts"]
            _detections_collection = db["detections"]
            _cameras_collection = db["cameras"]
            _mails_collection = db["mails"]
            _vehicle_logs_collection = db["vehicles"]
            _fs = AsyncIOMotorGridFSBucket(db)

            # ✅ UNIQUE INDEX
            await _detections_collection.create_index(
                [("camera_id", 1), ("person_id", 1), ("date", 1)],
                unique=True
            )

            logger.info("✅ MongoDB initialized successfully")

        except Exception as e:
            logger.error(f"❌ MongoDB initialization failed: {e}")

# ------------------------------------------------------------------
# ✅ OBJECT TRACKING HELPERS
# ------------------------------------------------------------------

async def insert_object_detection(
    camera_id: str,
    person_id: str,
    in_time: str,
    out_time: str,
    snapshot: str
):
    try:
        if _detections_collection is None:
            return

        date = in_time.split(" ")[0]  # YYYY-MM-DD

        existing = await _detections_collection.find_one({
            "camera_id": camera_id,
            "person_id": person_id,
            "date": date
        })

        if existing is None:
            # First entry: insert new document with snapshot
            await _detections_collection.insert_one({
                "camera_id": camera_id,
                "person_id": person_id,
                "date": date,
                "time_in": in_time,
                "time_out": out_time,
                "snapshot": snapshot,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            })
            logger.info(f"✅ NEW ENTRY: {person_id} at {in_time}")
        else:
            # Only update time_out to reflect the latest exit
            await _detections_collection.update_one(
                {"_id": existing["_id"]},
                {"$set": {
                    "time_out": out_time,
                    "updated_at": datetime.utcnow()
                }}
            )
            logger.info(f"✅ UPDATED EXIT: {person_id} at {out_time}")

    except Exception as e:
        logger.error(f"Insert/Update failed: {e}")


async def get_all_object_detections(limit: int = 100):
    try:
        if _detections_collection is None:
            return []

        cursor = _detections_collection.find({}, {"_id": 0}) \
            .sort([("date", -1), ("updated_at", -1)]) \
            .limit(limit)
        data = await cursor.to_list(limit)

        # Format for React
        for d in data:
            d["in_time"] = d.get("time_in", "--")
            d["out_time"] = d.get("time_out", "--")

        return data

    except Exception as e:
        logger.error(f"Get detections failed: {e}")
        return []
