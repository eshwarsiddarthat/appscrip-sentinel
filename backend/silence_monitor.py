
import asyncio
from datetime import datetime, timezone

from backend.database import SessionLocal
from backend.models import Device, Rule, Incident
from backend.websocket_manager import manager


async def check_device_silence():
    db = SessionLocal()

    try:
        rules = db.query(Rule).filter(
            Rule.condition == "silence",
            Rule.enabled == 1
        ).all()

        if not rules:
            return

        devices = db.query(Device).all()
        now = datetime.now(timezone.utc)

        incident_updates = []
        device_updates = []

        for device in devices:
            if device.last_seen is None:
                continue

            last_seen = device.last_seen

            if last_seen.tzinfo is None:
                last_seen = last_seen.replace(tzinfo=timezone.utc)

            silent_seconds = (now - last_seen).total_seconds()

            breached_rules = [
                rule for rule in rules
                if rule.threshold is not None
                and silent_seconds > rule.threshold
            ]

            if not breached_rules:
                continue

            if device.status != "offline":
                device.status = "offline"

                device_updates.append({
                    "device_id": device.device_id,
                    "name": device.name,
                    "status": device.status,
                    "last_seen": last_seen.isoformat()
                })

            for rule in breached_rules:
                latest_incident = db.query(Incident).filter(
                    Incident.device_id == device.device_id,
                    Incident.rule_id == rule.id
                ).order_by(
                    Incident.id.desc()
                ).first()

                if latest_incident and latest_incident.created_at:
                    incident_created_at = latest_incident.created_at

                    if incident_created_at.tzinfo is None:
                        incident_created_at = incident_created_at.replace(
                            tzinfo=timezone.utc
                        )

                    if incident_created_at >= last_seen:
                        continue

                incident = Incident(
                    device_id=device.device_id,
                    rule_id=rule.id,
                    title=(
                        f"{rule.name}: Device {device.device_id} "
                        f"has been silent for "
                        f"{int(silent_seconds)} seconds"
                    ),
                    severity="high",
                    status="open"
                )

                db.add(incident)
                db.flush()

                incident_updates.append({
                    "id": incident.id,
                    "device_id": incident.device_id,
                    "rule_id": incident.rule_id,
                    "title": incident.title,
                    "severity": incident.severity,
                    "status": incident.status,
                    "silent_seconds": int(silent_seconds)
                })

        db.commit()

        for incident in incident_updates:
            await manager.broadcast({
                "type": "incident_updated",
                "incident": incident
            })

        for device in device_updates:
            await manager.broadcast({
                "type": "device_updated",
                "device": device
            })

    except Exception as error:
        db.rollback()
        print(f"Device silence monitoring failed: {error}")

    finally:
        db.close()


async def silence_monitor_loop():
    while True:
        await check_device_silence()
        await asyncio.sleep(5)
