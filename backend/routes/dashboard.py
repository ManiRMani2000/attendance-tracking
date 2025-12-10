# routes/dashboard.py
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from pydantic import BaseModel
from utils.db import detections_collection, users_collection, get_current_user

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])  # changed router name

# -------------------------------
# Response Models
# -------------------------------
class DashboardStats(BaseModel):
    active_cameras: int
    detections_today: int
    alert_rate: float
    total_detections: int
    active_alerts: int

class DetectionTrend(BaseModel):
    date: str
    vehicles: int
    people: int

class UserOut(BaseModel):
    email: str
    name: str
    role: str = "user"

# -------------------------------
# Stats Endpoint
# -------------------------------
@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(current_user=Depends(get_current_user)):
    today = datetime.utcnow().date()
    try:
        active_cameras = await detections_collection.distinct("camera_id")
        active_cameras_count = len(active_cameras)

        detections_today = await detections_collection.count_documents({
            "timestamp": {"$gte": datetime(today.year, today.month, today.day)}
        })

        active_alerts = await detections_collection.count_documents({"alert": True})
        total_detections = await detections_collection.count_documents({})

        alert_rate = (active_alerts / total_detections * 100) if total_detections else 0

        return DashboardStats(
            active_cameras=active_cameras_count,
            detections_today=detections_today,
            alert_rate=alert_rate,
            total_detections=total_detections,
            active_alerts=active_alerts
        )
    except Exception:
        return DashboardStats(
            active_cameras=1,
            detections_today=0,
            alert_rate=0.0,
            total_detections=0,
            active_alerts=0
        )

# -------------------------------
# Daily Trends Endpoint
# -------------------------------
@router.get("/trends/daily", response_model=list[DetectionTrend])
async def get_daily_trends(days: int = 7, current_user=Depends(get_current_user)):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    try:
        pipeline = [
            {"$match": {"timestamp": {"$gte": start_date, "$lte": end_date}}},
            {"$group": {
                "_id": {"date": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}}},
                "vehicles": {"$sum": {"$cond": [{"$eq": ["$type", "vehicle"]}, 1, 0]}},
                "people": {"$sum": {"$cond": [{"$eq": ["$type", "person"]}, 1, 0]}}
            }},
            {"$sort": {"_id.date": 1}}
        ]

        result = await detections_collection.aggregate(pipeline).to_list(None)

        if not result:
            raise Exception("Empty database")

        return [
            DetectionTrend(
                date=item["_id"]["date"],
                vehicles=item["vehicles"],
                people=item["people"]
            ) for item in result
        ]
    except Exception:
        fallback = []
        for i in range(days):
            d = (end_date - timedelta(days=i)).strftime("%Y-%m-%d")
            fallback.append(DetectionTrend(date=d, vehicles=0, people=0))
        return list(reversed(fallback))

# -------------------------------
# Users Endpoint
# -------------------------------
@router.get("/users", response_model=list[UserOut])
async def get_all_users(current_user=Depends(get_current_user)):
    users = []
    cursor = users_collection.find({})
    async for user in cursor:
        users.append(UserOut(
            email=user.get("email"),
            name=user.get("name", ""),
            role=user.get("role", "user")
        ))
    return users
