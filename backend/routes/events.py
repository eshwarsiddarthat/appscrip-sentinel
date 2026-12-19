
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Device, Event
from backend.event_processor import process_event
from backend.websocket_manager import manager


router = APIRouter(
    prefix="/api/events",
    tags=["Events"]
)


@router.post("/")
async def receive_event(
    event_id: str,
    device_id: str,
    timestamp: datetime,
    event_type: str,
    payload: dict,
    db: Session = Depends(get_db)
):
    device = db.query(Device).filter(
        Device.device_id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not registered"
        )

    existing_event = db.query(Event).filter(
        Event.device_id == device_id,
        Event.event_id == event_id
    ).first()

    if existing_event:
        return {
            "message": "Duplicate event ignored",
            "event_id": event_id,
            "processing_status": existing_event.processing_status
        }

    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)

    latest_event = db.query(Event).filter(
        Event.device_id == device_id
    ).order_by(
        Event.timestamp.desc(),
        Event.id.desc()
    ).first()

    is_latest_event = True

    if latest_event:
        latest_timestamp = latest_event.timestamp

        if latest_timestamp.tzinfo is None:
            latest_timestamp = latest_timestamp.replace(
                tzinfo=timezone.utc
            )

        is_latest_event = timestamp >= latest_timestamp

    new_event = Event(
        event_id=event_id,
        device_id=device_id,
        timestamp=timestamp,
        event_type=event_type,
        payload=payload,
        processing_status="pending"
    )

    try:
        db.add(new_event)
        db.flush()

        device.last_seen = datetime.now(timezone.utc)

        if is_latest_event:
            if event_type == "device_status":
                reported_status = payload.get("status")

                if reported_status in ["online", "offline"]:
                    device.status = reported_status
            else:
                device.status = "online"

        db.commit()
        db.refresh(new_event)

    except IntegrityError:
        db.rollback()

        existing_event = db.query(Event).filter(
            Event.device_id == device_id,
            Event.event_id == event_id
        ).first()

        if existing_event:
            return {
                "message": "Duplicate event ignored",
                "event_id": event_id,
                "processing_status": existing_event.processing_status
            }

        raise HTTPException(
            status_code=409,
            detail="Event could not be saved because of a database conflict"
        )

    processing_result = process_event(
    db,
    new_event,
    allow_recovery=is_latest_event
)

    for incident in processing_result["resolved_incidents"]:
        await manager.broadcast({
            "type": "incident_updated",
            "incident": incident
        })

    await manager.broadcast({
        "type": "event_created",
        "event": {
            "event_id": new_event.event_id,
            "device_id": new_event.device_id,
            "event_type": new_event.event_type,
            "timestamp": new_event.timestamp.isoformat(),
            "payload": new_event.payload,
            "processing_status": new_event.processing_status
        }
    })

    await manager.broadcast({
        "type": "device_updated",
        "device": {
            "device_id": device.device_id,
            "name": device.name,
            "status": device.status,
            "last_seen": device.last_seen.isoformat() if device.last_seen else None
        }
    })

    return {
        "message": "Event received successfully",
        "event_id": new_event.event_id,
        "device_id": new_event.device_id,
        "event_type": new_event.event_type,
        "device_status": device.status,
        "processing_status": new_event.processing_status,
        "incidents_created": processing_result["incidents_created"]
    }


@router.get("/")
def get_events(db: Session = Depends(get_db)):
    events = db.query(Event).order_by(
        Event.id.desc()
    ).all()

    return events
