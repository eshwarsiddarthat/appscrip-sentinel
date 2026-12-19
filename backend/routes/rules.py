
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Rule


router = APIRouter(
    prefix="/api/rules",
    tags=["Rules"]
)


@router.post("/")
def create_rule(
    name: str,
    event_type: str,
    condition: str,
    threshold: float = None,
    db: Session = Depends(get_db)
):
    allowed_conditions = [
        "greater_than",
        "less_than",
        "equals",
        "event_type",
        "silence"
    ]

    if condition not in allowed_conditions:
        raise HTTPException(
            status_code=400,
            detail="Invalid condition"
        )

    if condition in ["greater_than", "less_than", "equals", "silence"]:
        if threshold is None or threshold <= 0:
            raise HTTPException(
                status_code=400,
                detail="A positive threshold is required for this condition"
            )

    existing_rule = db.query(Rule).filter(
        Rule.name == name,
        Rule.event_type == event_type,
        Rule.condition == condition,
        Rule.threshold == threshold,
        Rule.enabled == 1
    ).first()

    if existing_rule:
        return {
            "message": "An identical enabled rule already exists",
            "rule_id": existing_rule.id,
            "name": existing_rule.name,
            "event_type": existing_rule.event_type,
            "condition": existing_rule.condition,
            "threshold": existing_rule.threshold,
            "enabled": True
        }

    new_rule = Rule(
        name=name,
        event_type=event_type,
        condition=condition,
        threshold=threshold,
        enabled=1
    )

    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)

    return {
        "message": "Rule created successfully",
        "rule_id": new_rule.id,
        "name": new_rule.name,
        "event_type": new_rule.event_type,
        "condition": new_rule.condition,
        "threshold": new_rule.threshold,
        "enabled": bool(new_rule.enabled)
    }


@router.get("/")
def get_rules(db: Session = Depends(get_db)):
    return db.query(Rule).order_by(Rule.id.asc()).all()


@router.patch("/{rule_id}/enabled")
def set_rule_enabled(
    rule_id: int,
    enabled: bool,
    db: Session = Depends(get_db)
):
    rule = db.query(Rule).filter(
        Rule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Rule not found"
        )

    rule.enabled = 1 if enabled else 0

    db.commit()
    db.refresh(rule)

    return {
        "message": "Rule status updated successfully",
        "rule_id": rule.id,
        "enabled": bool(rule.enabled)
    }


@router.patch("/{rule_id}/toggle")
def toggle_rule(
    rule_id: int,
    db: Session = Depends(get_db)
):
    rule = db.query(Rule).filter(
        Rule.id == rule_id
    ).first()

    if not rule:
        raise HTTPException(
            status_code=404,
            detail="Rule not found"
        )

    rule.enabled = 0 if rule.enabled else 1

    db.commit()
    db.refresh(rule)

    return {
        "message": "Rule status updated",
        "rule_id": rule.id,
        "enabled": bool(rule.enabled)
    }
