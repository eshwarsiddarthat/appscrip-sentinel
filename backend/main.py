
import asyncio
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from backend.routes.devices import router as devices_router
from backend.routes.events import router as events_router
from backend.routes.rules import router as rules_router
from backend.routes.incidents import router as incidents_router

from backend.database import SessionLocal
from backend.init_db import initialize_database
from backend.models import Event
from backend.event_processor import process_event
from backend.websocket_manager import manager
from backend.silence_monitor import silence_monitor_loop


app = FastAPI(
    title="Appscrip Operations Platform",
    description="Real-Time Device Monitoring and Incident Management",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


app.include_router(devices_router)
app.include_router(events_router)
app.include_router(rules_router)
app.include_router(incidents_router)


silence_monitor_task = None


@app.get("/")
def home():
    frontend_file = Path(__file__).parent / "frontend" / "index.html"
    return FileResponse(frontend_file)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "operations-platform"
    }


@app.on_event("startup")
async def startup_tasks():
    global silence_monitor_task

    initialize_database()

    db = SessionLocal()

    try:
        pending_events = db.query(Event).filter(
            Event.processing_status == "pending"
        ).order_by(Event.id.asc()).all()

        recovered_count = 0

        for event in pending_events:
            process_event(db, event)
            recovered_count += 1

        print(
            f"Startup recovery completed: "
            f"{recovered_count} events processed."
        )

    except Exception as error:
        db.rollback()
        print(f"Startup recovery failed: {error}")

    finally:
        db.close()

    silence_monitor_task = asyncio.create_task(
        silence_monitor_loop()
    )

    print("Device silence monitoring started.")


@app.on_event("shutdown")
async def shutdown_tasks():
    global silence_monitor_task

    if silence_monitor_task:
        silence_monitor_task.cancel()

        try:
            await silence_monitor_task
        except asyncio.CancelledError:
            pass

        silence_monitor_task = None

    print("Device silence monitoring stopped.")


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)

    try:
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(websocket)
