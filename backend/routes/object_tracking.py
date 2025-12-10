from fastapi import APIRouter, HTTPException
import threading, asyncio, datetime, base64, os, time, cv2, torch, pickle
import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1
from sklearn.metrics.pairwise import cosine_similarity

from utils.db import insert_object_detection, get_all_object_detections

router = APIRouter(prefix="/object_tracking", tags=["ObjectTracking"])

# ---------------------------- CAMERAS ----------------------------
CAMERAS = {
    "cam1": "rtsp://admin:Admin%402025@122.166.71.62:554/cam/realmonitor?channel=1&subtype=0&transport=tcp",
    "cam2": "rtsp://admin:Root%40100@122.166.248.15:554/Streaming/channels/101?transport=tcp"
}

def get_camera_by_id(camera_id: str):
    rtsp_url = CAMERAS.get(camera_id)
    if not rtsp_url:
        return None
    return {"id": camera_id, "rtsp_url": rtsp_url}

# ---------------------------- FACENET MODELS ----------------------------
device = torch.device("cpu")

mtcnn = MTCNN(keep_all=True, device=device, thresholds=[0.6, 0.7, 0.7])
facenet = InceptionResnetV1(pretrained="vggface2").eval().to(device)

EMBEDDINGS_FILE = "known_embeddings.pkl"
if not os.path.exists(EMBEDDINGS_FILE):
    raise FileNotFoundError("❌ known_embeddings.pkl not found")

with open(EMBEDDINGS_FILE, "rb") as f:
    known_embeddings, known_names = pickle.load(f)
print(f"✅ Loaded {len(known_names)} known faces")

# ---------------------------- DAILY LOCK ----------------------------
DAILY_LOCK = {}  # { camera_id: { person_name: {in_time, last_seen, snapshot, out_time_pending, date} } }

# ---------------------------- MAIN EVENT LOOP ----------------------------
try:
    MAIN_LOOP = asyncio.get_running_loop()
except RuntimeError:
    MAIN_LOOP = asyncio.new_event_loop()
    asyncio.set_event_loop(MAIN_LOOP)

# ---------------------------- CAMERA CONNECTOR (RTSP ONLY) ----------------------------
def get_available_camera(rtsp_url: str):
    cap = cv2.VideoCapture(rtsp_url, cv2.CAP_FFMPEG)
    if cap.isOpened():
        print("[INFO] ✅ Using RTSP camera")
        return cap
    return None

# ---------------------------- FACE RECOGNITION ----------------------------
def recognize_face(face_tensor, threshold=0.7):
    emb = facenet(face_tensor.unsqueeze(0)).detach().numpy()
    sims = cosine_similarity(emb, known_embeddings)[0]
    best_idx = np.argmax(sims)
    best_score = sims[best_idx]
    if best_score >= threshold:
        return known_names[best_idx], float(best_score)
    return "Unknown", float(best_score)

# ---------------------------- TRACKING ENGINE ----------------------------
EXIT_TIMEOUT = 5  # seconds

def run_face_tracking(rtsp_url: str, camera_id: str):
    if camera_id not in DAILY_LOCK:
        DAILY_LOCK[camera_id] = {}

    while True:
        cap = get_available_camera(rtsp_url)
        if cap is None:
            print(f"[ERROR] RTSP not opening for {camera_id}. Retrying...")
            time.sleep(5)
            continue

        print(f"[INFO] ✅ Started tracking for {camera_id}")

        while True:
            success, frame = cap.read()
            if not success or frame is None:
                print("[WARN] Frame lost. Reconnecting...")
                cap.release()
                time.sleep(2)
                break

            timestamp = datetime.datetime.now()
            today = timestamp.strftime("%Y-%m-%d")

            # -------- RESET NEW DAY --------
            for name in list(DAILY_LOCK[camera_id].keys()):
                if DAILY_LOCK[camera_id][name]["date"] != today:
                    del DAILY_LOCK[camera_id][name]

            img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            boxes, _ = mtcnn.detect(img)
            detected_names = set()

            if boxes is not None:
                faces = mtcnn(img)
                for box, face_tensor in zip(boxes, faces):
                    if face_tensor is None:
                        continue

                    name, score = recognize_face(face_tensor)
                    if name == "Unknown":
                        continue

                    detected_names.add(name)
                    x1, y1, x2, y2 = [max(0, int(v)) for v in box]
                    cropped = frame[y1:y2, x1:x2]
                    if cropped.size == 0:
                        continue

                    if name not in DAILY_LOCK[camera_id]:
                        # First time entering today
                        _, buffer = cv2.imencode(".jpg", cropped)
                        snapshot_b64 = base64.b64encode(buffer).decode("utf-8")
                        in_time = timestamp.strftime("%Y-%m-%d %H:%M:%S")

                        DAILY_LOCK[camera_id][name] = {
                            "date": today,
                            "in_time": in_time,
                            "last_seen": timestamp,
                            "snapshot": snapshot_b64,
                            "out_time_pending": None
                        }

                        # Insert first time
                        try:
                            asyncio.run_coroutine_threadsafe(
                                insert_object_detection(
                                    camera_id=camera_id,
                                    person_id=name,
                                    in_time=in_time,
                                    out_time=in_time,
                                    snapshot=snapshot_b64
                                ),
                                MAIN_LOOP
                            )
                            print(f"[FIRST ENTRY] {name}")
                        except Exception as e:
                            print(f"[ERROR] DB insert failed: {e}")

                    else:
                        # Person already inside, update last seen
                        DAILY_LOCK[camera_id][name]["last_seen"] = timestamp
                        DAILY_LOCK[camera_id][name]["out_time_pending"] = None

            # -------- HANDLE EXIT LOGIC --------
            for name, info in list(DAILY_LOCK[camera_id].items()):
                if name not in detected_names:
                    if info["out_time_pending"] is None:
                        info["out_time_pending"] = timestamp
                    else:
                        seconds_since_missing = (timestamp - info["out_time_pending"]).total_seconds()
                        if seconds_since_missing >= EXIT_TIMEOUT:
                            out_time = timestamp.strftime("%Y-%m-%d %H:%M:%S")
                            try:
                                asyncio.run_coroutine_threadsafe(
                                    insert_object_detection(
                                        camera_id=camera_id,
                                        person_id=name,
                                        in_time=info["in_time"],
                                        out_time=out_time,
                                        snapshot=info["snapshot"]
                                    ),
                                    MAIN_LOOP
                                )
                                print(f"[EXIT UPDATED] {name} at {out_time}")
                            except Exception as e:
                                print(f"[ERROR] DB exit update failed: {e}")
                            del DAILY_LOCK[camera_id][name]

# ---------------------------- API ----------------------------
@router.get("/process/{camera_id}")
def start_processing(camera_id: str):
    camera = get_camera_by_id(camera_id)
    if not camera:
        raise HTTPException(status_code=404, detail="Camera not found")

    threading.Thread(
        target=run_face_tracking,
        args=(camera["rtsp_url"], camera_id),
        daemon=True
    ).start()

    return {
        "status": "tracking_started",
        "camera_id": camera_id,
        "one_row_per_person": True,
        "in_time_locked": True,
        "out_time_updates": True
    }

@router.get("/detections/logs")
async def get_logs(limit: int = 100):
    return await get_all_object_detections(limit)
