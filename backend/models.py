
from sqlalchemy import Column
from sqlalchemy import Integer
from sqlalchemy import String
from sqlalchemy import DateTime
from sqlalchemy import ForeignKey
from sqlalchemy import JSON
from sqlalchemy import UniqueConstraint
from sqlalchemy.sql import func

from backend.database import Base
from sqlalchemy import Float


class Device(Base):

    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(
        String,
        unique=True,
        nullable=False,
        index=True
    )

    name = Column(String, nullable=False)

    location = Column(String, nullable=True)

    status = Column(
        String,
        default="offline",
        nullable=False
    )

    last_seen = Column(DateTime(timezone=True), nullable=True)


class Event(Base):

    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)

    event_id = Column(String, nullable=False)

    device_id = Column(
        String,
        ForeignKey("devices.device_id"),
        nullable=False
    )

    timestamp = Column(DateTime(timezone=True), nullable=False)

    received_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    event_type = Column(String, nullable=False)

    payload = Column(JSON, nullable=False)

    processing_status = Column(
        String,
        default="pending",
        nullable=False
    )

    __table_args__ = (
        UniqueConstraint(
            "device_id",
            "event_id",
            name="unique_device_event"
        ),
    )


class Rule(Base):

    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, nullable=False)

    event_type = Column(String, nullable=False)

    condition = Column(String, nullable=False)

    threshold = Column(Float, nullable=True)

    enabled = Column(Integer, default=1)


class Incident(Base):

    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)

    device_id = Column(String, nullable=False)

    rule_id = Column(Integer, ForeignKey("rules.id"))

    title = Column(String, nullable=False)

    severity = Column(String, default="medium")

    status = Column(String, default="open")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    resolved_at = Column(DateTime(timezone=True), nullable=True)
