
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.models import Device, Event, Rule, Incident


def process_event(db: Session, event: Event, allow_recovery: bool = True):
    device = db.query(Device).filter(
        Device.device_id == event.device_id
    ).first()

    resolved_incidents = []

    if allow_recovery and device and device.status == "online":
        silence_incidents = db.query(Incident).join(
            Rule,
            Incident.rule_id == Rule.id
        ).filter(
            Incident.device_id == event.device_id,
            Rule.condition == "silence",
            Incident.status.in_(["open", "acknowledged"])
        ).all()

        now = datetime.now(timezone.utc)

        for incident in silence_incidents:
            incident.status = "resolved"
            incident.resolved_at = now

            resolved_incidents.append({
                "id": incident.id,
                "device_id": incident.device_id,
                "rule_id": incident.rule_id,
                "title": incident.title,
                "severity": incident.severity,
                "status": incident.status,
                "resolved_at": now.isoformat()
            })

    rules = db.query(Rule).filter(
        Rule.event_type == event.event_type,
        Rule.enabled == 1
    ).all()

    created_incidents = []

    for rule in rules:
        triggered = False
        numeric_value = None

        value = event.payload.get(event.event_type)

        if value is None:
            value = event.payload.get("value")

        if value is None:
            value = event.payload.get("temperature")

        if rule.condition == "event_type":
            triggered = True

        elif rule.condition in ["greater_than", "less_than", "equals"]:
            if value is None or rule.threshold is None:
                continue

            try:
                numeric_value = float(value)
            except (TypeError, ValueError):
                continue

            if rule.condition == "greater_than":
                triggered = numeric_value > rule.threshold
            elif rule.condition == "less_than":
                triggered = numeric_value < rule.threshold
            elif rule.condition == "equals":
                triggered = numeric_value == rule.threshold

        if not triggered:
            continue

        existing_incident = db.query(Incident).filter(
            Incident.device_id == event.device_id,
            Incident.rule_id == rule.id,
            Incident.status.in_(["open", "acknowledged"])
        ).first()

        if existing_incident:
            continue

        if rule.condition == "event_type":
            explanation = f"Event type {event.event_type} received"
        else:
            explanation = (
                f"Value {numeric_value} "
                f"{rule.condition.replace('_', ' ')} "
                f"{rule.threshold}"
            )

        incident = Incident(
            device_id=event.device_id,
            rule_id=rule.id,
            title=(
                f"{rule.name}: {explanation} "
                f"(Event ID: {event.event_id})"
            ),
            severity="high",
            status="open"
        )

        db.add(incident)
        created_incidents.append(rule.id)

    event.processing_status = "processed"
    db.commit()

    return {
        "event_id": event.event_id,
        "processing_status": event.processing_status,
        "incidents_created": len(created_incidents),
        "triggered_rule_ids": created_incidents,
        "resolved_incidents": resolved_incidents
    }
