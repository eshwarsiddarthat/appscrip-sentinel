
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Device


router = APIRouter(
    prefix="/api/devices",
    tags=["Devices"]
)


@router.post("/")
def register_device(
    device_id: str,
    name: str,
    location: str = None,
    db: Session = Depends(get_db)
):

    existing_device = db.query(Device).filter(
        Device.device_id == device_id
    ).first()

    if existing_device:
        raise HTTPException(
            status_code=400,
            detail="Device already registered"
        )

    new_device = Device(
        device_id=device_id,
        name=name,
        location=location,
        status="online"
    )

    db.add(new_device)
    db.commit()
    db.refresh(new_device)

    return {
        "message": "Device registered successfully",
        "device_id": new_device.device_id,
        "name": new_device.name,
        "location": new_device.location,
        "status": new_device.status
    }


@router.get("/")
def get_devices(db: Session = Depends(get_db)):

    devices = db.query(Device).all()

    return devices
