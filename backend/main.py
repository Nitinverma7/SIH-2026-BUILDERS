from fastapi import (
    FastAPI,
    WebSocket,
    WebSocketDisconnect,
    Request
)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

import asyncio


# ============================================================
# FASTAPI APP
# ============================================================

app = FastAPI(
    title="ATLAS Traffic Optimizer API",
    version="1.0.0"
)


# ============================================================
# CORS
# ============================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================
# CURRENT TRAFFIC STATE
# ============================================================

traffic_state = {
    "north": 0,
    "south": 0,
    "east": 0,
    "west": 0,

    "ns_traffic": 0,
    "ew_traffic": 0,

    "priority": "Starting...",
    "green_time": 30.0,
    "phase": 0,

    "source": "simulation",

    "connected_to_source": False
}


# ============================================================
# ACTIVE MODE
# ============================================================

active_mode = "simulation"


# ============================================================
# LATEST CAMERA FRAME
# ============================================================

latest_camera_frame = None


# ============================================================
# WEBSOCKET MANAGER
# ============================================================

class ConnectionManager:

    def __init__(self):
        self.connections = []

    async def connect(
        self,
        websocket: WebSocket
    ):

        await websocket.accept()

        self.connections.append(
            websocket
        )

    def disconnect(
        self,
        websocket: WebSocket
    ):

        if websocket in self.connections:

            self.connections.remove(
                websocket
            )

    async def broadcast(
        self,
        data
    ):

        disconnected = []

        for websocket in self.connections:

            try:

                await websocket.send_json(
                    data
                )

            except Exception:

                disconnected.append(
                    websocket
                )

        for websocket in disconnected:

            self.disconnect(
                websocket
            )


manager = ConnectionManager()


# ============================================================
# ROOT
# ============================================================

@app.get("/")
def root():

    return {
        "status": "online",
        "system": "ATLAS Traffic Optimizer"
    }


# ============================================================
# STATUS
# ============================================================

@app.get("/api/status")
def status():

    return {
        "active_mode": active_mode,
        "traffic": traffic_state
    }


# ============================================================
# CHANGE MODE
# ============================================================

@app.post("/api/mode/{mode}")
async def change_mode(
    mode: str
):

    global active_mode

    mode = mode.lower()

    if mode not in [
        "simulation",
        "camera"
    ]:

        return {
            "status": "error",
            "message": (
                "Mode must be "
                "'simulation' or 'camera'"
            )
        }

    active_mode = mode

    traffic_state[
        "source"
    ] = mode

    traffic_state[
        "connected_to_source"
    ] = False

    await manager.broadcast(
        traffic_state
    )

    return {
        "status": "mode_changed",
        "mode": active_mode
    }


# ============================================================
# RECEIVE TRAFFIC DATA
# ============================================================

@app.post("/api/traffic/update")
async def update_traffic(
    data: dict
):

    source = str(
        data.get(
            "source",
            "simulation"
        )
    ).lower()

    # Ignore inactive source
    if source != active_mode:

        return {
            "status": "ignored",
            "reason": "source_not_active",
            "active_mode": active_mode,
            "received_source": source
        }

    allowed_fields = [
        "north",
        "south",
        "east",
        "west",

        "ns_traffic",
        "ew_traffic",

        "priority",
        "green_time",
        "phase"
    ]

    for field in allowed_fields:

        if field in data:

            traffic_state[field] = data[field]

    traffic_state["source"] = source

    traffic_state[
        "connected_to_source"
    ] = True

    await manager.broadcast(
        traffic_state
    )

    return {
        "status": "updated",
        "data": traffic_state
    }


# ============================================================
# RECEIVE CAMERA FRAME
# ============================================================

@app.post("/api/camera/frame")
async def update_camera_frame(
    request: Request
):

    global latest_camera_frame

    latest_camera_frame = await request.body()

    return {
        "status": "frame_received"
    }


# ============================================================
# CAMERA VIDEO STREAM
# ============================================================

async def camera_stream():

    global latest_camera_frame

    while True:

        if latest_camera_frame:

            frame = latest_camera_frame

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: "
                + str(len(frame)).encode()
                + b"\r\n\r\n"
                + frame
                + b"\r\n"
            )

        await asyncio.sleep(0.08)


@app.get("/camera/feed")
async def camera_feed():

    return StreamingResponse(
        camera_stream(),
        media_type=(
            "multipart/x-mixed-replace; "
            "boundary=frame"
        )
    )


# ============================================================
# WEBSOCKET
# ============================================================

@app.websocket("/ws/traffic")
async def traffic_websocket(
    websocket: WebSocket
):

    await manager.connect(
        websocket
    )

    try:

        await websocket.send_json(
            traffic_state
        )

        while True:

            await websocket.receive_text()

    except WebSocketDisconnect:

        manager.disconnect(
            websocket
        )

    except Exception:

        manager.disconnect(
            websocket
        )