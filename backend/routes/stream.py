from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/streams", tags=["RTSP Streams"])

# ---------------------------
# Pydantic model for RTSP.me cameras
# ---------------------------
class Camera(BaseModel):
    id: str
    name: str
    location: str
    status: str
    stream_url: str  # rtsp.me embed link

# ---------------------------
# Temporary in-memory data (replace with DB later)
# ---------------------------
cameras = [
    {
        "id": "1",
        "name": "Camera 1",
        "location": "Service Bay 0",
        "status": "Active",
        "stream_url": "https://rtsp.me/embed/D3fAN7EA/"
    },
    {
        "id": "2",
        "name": "Camera 2",
        "location": "Service Bay 1",
        "status": "Active",
        "stream_url": "https://rtsp.me/embed/fsrEzzG8/"
    },
    {
        "id": "3",
        "name": "Camera 3",
        "location": "Service Bay 2",
        "status": "Inactive",
        "stream_url": "https://rtsp.me/embed/4q6eN7FA/"
    }
]


# ---------------------------
# Get all camera streams
# ---------------------------
@router.get("/")
async def get_all_streams():
    return {"cameras": cameras}


# ---------------------------
# Get a single camera by ID
# ---------------------------
@router.get("/{camera_id}")
async def get_camera(camera_id: str):
    camera = next((c for c in cameras if c["id"] == camera_id), None)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")
    return camera


# ---------------------------
# Add new camera (optional)
# ---------------------------
@router.post("/")
async def add_camera(data: Camera):
    cameras.append(data.dict())
    return {"message": "Camera added successfully", "camera": data}
