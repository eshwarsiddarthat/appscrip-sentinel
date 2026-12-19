
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.main import app
from backend.database import Base, get_db
from backend.models import Device, Rule


engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    db.add(
        Device(
            device_id="test-device",
            name="Test Sensor",
            location="Bengaluru",
            status="offline"
        )
    )

    db.add(
        Rule(
            name="Test Temperature Alert",
            event_type="temperature",
            condition="greater_than",
            threshold=80,
            enabled=1
        )
    )

    db.commit()
    db.close()

    def override_get_db():
        database = TestingSessionLocal()
        try:
            yield database
        finally:
            database.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_unknown_device_event(client):
    response = client.post(
        "/api/events/",
        params={
            "event_id": "unknown-001",
            "device_id": "missing-device",
            "timestamp": "2026-12-19T12:00:00Z",
            "event_type": "temperature"
        },
        json={"temperature": 90}
    )

    assert response.status_code == 404


def test_event_ingestion(client):
    response = client.post(
        "/api/events/",
        params={
            "event_id": "test-event-001",
            "device_id": "test-device",
            "timestamp": "2026-12-19T12:00:00Z",
            "event_type": "temperature"
        },
        json={"temperature": 85}
    )

    assert response.status_code == 200
    assert response.json()["processing_status"] == "processed"


def test_duplicate_event(client):
    event = {
        "event_id": "duplicate-001",
        "device_id": "test-device",
        "timestamp": "2026-12-19T12:00:00Z",
        "event_type": "temperature"
    }

    first = client.post(
        "/api/events/",
        params=event,
        json={"temperature": 45}
    )

    second = client.post(
        "/api/events/",
        params=event,
        json={"temperature": 45}
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert second.json()["message"] == "Duplicate event ignored"


def test_incident_creation(client):
    response = client.post(
        "/api/events/",
        params={
            "event_id": "incident-event-001",
            "device_id": "test-device",
            "timestamp": "2026-12-19T12:00:00Z",
            "event_type": "temperature"
        },
        json={"temperature": 95}
    )

    assert response.status_code == 200

    incidents = client.get("/api/incidents/")

    assert incidents.status_code == 200
    assert len(incidents.json()) == 1
    assert incidents.json()[0]["status"] == "open"


def test_incident_resolution(client):
    client.post(
        "/api/events/",
        params={
            "event_id": "resolve-event-001",
            "device_id": "test-device",
            "timestamp": "2026-12-19T12:00:00Z",
            "event_type": "temperature"
        },
        json={"temperature": 95}
    )

    incidents = client.get("/api/incidents/").json()
    incident_id = incidents[0]["id"]

    response = client.patch(
        f"/api/incidents/{incident_id}/status",
        params={"status": "resolved"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "resolved"
