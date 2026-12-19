
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Incident
from backend.websocket_manager import manager


router = APIRouter(
    prefix="/api/incidents",
    tags=["Incidents"]
)


# Get all incidents
@router.get("/")
def get_incidents(db: Session = Depends(get_db)):

    incidents = db.query(Incident).order_by(
        Incident.id.desc()
    ).all()

    return incidents


# Acknowledge or resolve an incident
@router.patch("/{incident_id}/status")
async def update_incident_status(
    incident_id: int,
    status: str,
    db: Session = Depends(get_db)
):

    allowed_statuses = [
        "open",
        "acknowledged",
        "resolved"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid incident status"
        )

    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    incident.status = status

    if status == "resolved":
        incident.resolved_at = datetime.now(timezone.utc)
    else:
        incident.resolved_at = None

    db.commit()
    db.refresh(incident)

    # Notify connected dashboards about the status change.
    await manager.broadcast({
        "type": "incident_updated",
        "incident": {
            "id": incident.id,
            "device_id": incident.device_id,
            "rule_id": incident.rule_id,
            "title": incident.title,
            "severity": incident.severity,
            "status": incident.status,
            "resolved_at": (
                incident.resolved_at.isoformat()
                if incident.resolved_at else None
            )
        }
    })

    return {
        "message": "Incident status updated successfully",
        "incident_id": incident.id,
        "status": incident.status
    }
