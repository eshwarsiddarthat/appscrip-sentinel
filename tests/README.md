# APPSCRIP SENTINEL
### Real-Time Device Intelligence & Incident Response Platform

**A reliability-focused operations platform for monitoring connected devices, processing real-time events, detecting operational anomalies, and managing incidents.**

---

## 1. Project Overview

Appscrip Sentinel is a real-time device monitoring and incident management platform designed to help operations teams monitor connected devices, identify abnormal behavior, and respond to operational issues.

The platform combines a centralized operations dashboard, configurable event-processing rules, automated incident detection, and real-time communication.

It also includes a device simulator that demonstrates network disconnection, persistent offline event buffering, reconnection, and event replay.

### Core Objectives

- Monitor device connectivity and activity.
- Ingest and process device events.
- Detect abnormal readings using configurable rules.
- Prevent duplicate event ingestion.
- Automatically generate actionable incidents.
- Provide real-time operational visibility.
- Recover pending events after backend restarts.
- Demonstrate offline buffering and event replay.

---

## 2. Key Features

### Device Management
- Register devices with unique identifiers.
- Track device names, locations, and connectivity status.
- Monitor last-seen information.
- Automatically detect device silence using configurable thresholds.

### Event Ingestion
- REST API-based event ingestion.
- Structured JSON event payloads.
- Event timestamps and device identification.
- Duplicate detection using device ID and event ID.
- Event processing status tracking.
- Persistent event storage.

### Intelligent Rule Engine
- Operator-configurable rules.
- Temperature threshold detection.
- Greater-than, less-than, and equality conditions.
- Event-type-based conditions.
- Device-silence detection.
- Enable and disable rules.
- Prevention of repeated active incidents for the same device and rule.

### Incident Management
- Automatic incident creation.
- Incident severity and status tracking.
- Acknowledge and resolve operations.
- Resolution timestamps.
- Active incident deduplication.

### Real-Time Operations Dashboard
- Device monitoring.
- Online device statistics.
- Open incident statistics.
- Live event feed.
- Incident acknowledgement and resolution controls.
- WebSocket-based updates.
- Automatic WebSocket reconnection.
- Periodic API refresh as a synchronization fallback.

### Device Simulator
- Automated event generation.
- Simulated network disconnection.
- Persistent JSON-based offline event buffering.
- Reconnection and buffered event replay.
- Failed-delivery retry.
- Restoration of buffered events after simulator restart.

### Reliability and Recovery
- Database-level duplicate event protection.
- Pending-event recovery during backend startup.
- Device-silence monitoring.
- Incident deduplication.
- WebSocket reconnection.
- Automated API tests.

---

## 3. Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Data Validation | Pydantic / FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Real-Time Communication | WebSockets |
| Device Simulation | Python, HTTPX |
| Simulator Buffer | JSON |
| Automated Testing | Pytest, HTTPX |
| ASGI Server | Uvicorn |

The system uses lightweight components to make local execution, testing, and evaluation straightforward.

---

## 4. System Architecture

```mermaid
flowchart TD
    A[Device Simulator] -->|HTTP Events| B[FastAPI Backend]
    A --> C[Persistent Offline Buffer]
    C -->|Replay on Reconnection| B
    B --> D[Event Ingestion]
    D --> E[Device Validation]
    E --> F[Duplicate Detection]
    F --> G[(SQLite Database)]
    G --> H[Event Processing Engine]
    H --> I[Rule Evaluation]
    I --> J[Incident Management]
    J --> G
    K[Device Silence Monitor] --> G
    K --> J
    B --> L[WebSocket Manager]
    L --> M[Operations Dashboard]
    G --> M
    N[Operator] --> M
    M -->|REST API Actions| B
```

### Architecture Components

**1. Device Simulator**

Generates device events, simulates network interruptions, stores undelivered events in a persistent JSON buffer, and replays them after connectivity returns.

**2. FastAPI Backend**

Exposes REST APIs for device registration, event ingestion, rule management, and incident management.

**3. Event Processing Engine**

Evaluates incoming events against enabled rules and creates incidents when configured conditions are satisfied.

**4. Database**

SQLite stores devices, events, rules, and incidents using SQLAlchemy.

**5. Device Silence Monitor**

Periodically checks device activity against configured silence thresholds and creates incidents when devices exceed those thresholds.

**6. Incident Management**

Supports incident creation, acknowledgement, resolution, and active incident deduplication.

**7. WebSocket Manager**

Broadcasts event, device, and incident updates to connected dashboard clients.

**8. Operations Dashboard**

Provides centralized operational visibility into device activity, incoming events, and incidents.

---

## 5. Event Processing Workflow

1. A device sends an event to the ingestion API.
2. The backend verifies that the device is registered.
3. The backend checks whether the event already exists.
4. A new event is stored with a pending processing status.
5. Device activity and last-seen information are updated.
6. The event processor evaluates enabled rules.
7. Matching rules generate incidents when no active incident already exists for that device and rule.
8. The event is marked as processed.
9. The backend broadcasts updates through WebSockets.
10. The dashboard refreshes its operational information.

---

## 6. Reliability Design and Engineering Trade-offs

Reliability is a central design consideration in Appscrip Sentinel.

### Duplicate Event Protection

Events are uniquely identified using the combination of device ID and event ID.

A database uniqueness constraint prevents duplicate records for the same device and event identifier.

Repeated deliveries are ignored rather than creating additional event records.

### Pending Event Recovery

Events are stored before rule processing.

Events that remain pending can be retrieved and processed during backend startup.

This provides a basic recovery mechanism for interrupted processing.

### Persistent Offline Buffering

The device simulator stores undelivered events in a JSON file.

When connectivity is unavailable:
- Generated events are added to the persistent buffer.
- Undelivered events remain stored.
- The simulator can be restarted without losing the saved queue.

When connectivity returns:
- Buffered events are replayed.
- Successfully delivered events are removed from the queue.
- Failed deliveries remain available for retry.

### Device Silence Detection

The backend periodically checks device last-seen timestamps against enabled silence rules.

When a device exceeds the configured threshold, the system:
- Marks the device offline.
- Creates a corresponding incident.
- Avoids creating another active incident for the same device and rule.

Device recovery is detected when a new event is received. Existing silence incidents require operator resolution.

### Real-Time Connection Recovery

The dashboard uses WebSockets for real-time updates.

When a connection closes, the frontend attempts reconnection using increasing retry delays.

Periodic API refreshes provide an additional synchronization mechanism.

### Incident Deduplication

Repeated matching events do not create uncontrolled numbers of active incidents for the same device and rule.

Resolved incidents do not prevent future incidents when a rule triggers again.

### Current Limitations

The current implementation is a lightweight local prototype.

- Event ingestion and rule processing are synchronous.
- A dedicated distributed background worker queue is not implemented.
- Out-of-order events are stored with their supplied timestamps, but chronological reordering is not implemented.
- Concurrent multi-instance processing is not guaranteed.
- External notification integrations are not implemented.
- SQLite is intended for local evaluation rather than high-concurrency production workloads.
- WebSocket broadcasting is designed for a single backend process.

These limitations are documented as production extension points rather than hidden behind unnecessary infrastructure.

---

## 7. API Reference

Interactive API documentation is provided through FastAPI Swagger UI.

**Base URL:** `http://127.0.0.1:8000`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Backend welcome endpoint |
| GET | `/health` | Service health check |
| POST | `/api/devices/` | Register a device |
| GET | `/api/devices/` | Retrieve registered devices |
| POST | `/api/events/` | Receive a device event |
| GET | `/api/events/` | Retrieve events |
| POST | `/api/rules/` | Create a rule |
| GET | `/api/rules/` | Retrieve rules |
| PATCH | `/api/rules/{rule_id}/enabled` | Enable or disable a rule |
| PATCH | `/api/rules/{rule_id}/toggle` | Toggle a rule |
| GET | `/api/incidents/` | Retrieve incidents |
| PATCH | `/api/incidents/{incident_id}/status` | Update incident status |
| WebSocket | `/ws` | Receive real-time updates |

### API Documentation

Open:

`http://127.0.0.1:8000/docs`

---

## 8. Installation and Local Setup

### Prerequisites

- Python 3.10 or later.
- Visual Studio Code or another code editor.
- Git (optional).

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd appscrip-operations-platform
```

Replace the repository URL with your actual GitHub repository URL.

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
```

### Step 3: Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

### Step 5: Start the backend

```powershell
uvicorn backend.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Swagger documentation:

`http://127.0.0.1:8000/docs`

### Step 6: Start the frontend

Open a second terminal from the project root.

```powershell
python -m http.server 5500 --directory backend/frontend
```

Dashboard:

`http://127.0.0.1:5500/index.html`

### Step 7: Run the device simulator

Open a third terminal.

```powershell
python simulator/device_simulator.py
```

Ensure that the backend is running and that `device-001` is registered before running the simulator.

### Step 8: Run automated tests

```powershell
python -m pytest -v
```

---

## 9. Testing

The project includes automated API tests covering:

| Test Scenario | Expected Behavior |
|---|---|
| Health check | Returns healthy status |
| Unknown device event | Returns HTTP 404 |
| Event ingestion | Accepts and processes a valid event |
| Duplicate event | Ignores repeated event |
| Incident creation | Creates an incident when a rule matches |
| Incident resolution | Updates incident status |

### Latest Test Execution

```text
6 passed, 0 failed
```

Run the complete test suite:

```powershell
python -m pytest -v
```

---

## 10. Deployment and Scaling Strategy

The current implementation uses SQLite for straightforward local execution.

For a production deployment, the following improvements are recommended:

### Database

Migrate from SQLite to PostgreSQL for stronger concurrent access and production data management.

### Event Processing

Introduce a background processing queue, such as Redis-backed workers, when event volume requires asynchronous processing.

### Infrastructure

Deploy FastAPI using containerized services and a production ASGI server.

### Observability

Introduce centralized structured logging, application metrics, alerting, and distributed tracing.

### Real-Time Communication

Use a shared messaging or pub/sub layer when running multiple backend instances so WebSocket updates reach clients connected to different instances.

### Security

Add authentication, role-based authorization, API rate limiting, secure secrets management, and HTTPS.

These are proposed production extensions, not claims about functionality already implemented in this prototype.

---

## 11. Project Structure

```text
appscrip-operations-platform/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── init_db.py
│   ├── event_processor.py
│   ├── websocket_manager.py
│   ├── silence_monitor.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── devices.py
│   │   ├── events.py
│   │   ├── rules.py
│   │   └── incidents.py
│   │
│   └── frontend/
│       └── index.html
│
├── simulator/
│   ├── device_simulator.py
│   └── offline_buffer.json
│
├── tests/
│   └── test_api.py
│
├── requirements.txt
├── README.md
└── .gitignore
```

The database and Python virtual environment are generated locally and are excluded from version control.

---

## 12. Future Enhancements

- Chronological event processing and delayed-event handling.
- Rich incident history and event association.
- Asynchronous event processing for higher throughput.
- Authentication and operator roles.
- External notification integrations.
- Production monitoring and alerting.
- PostgreSQL deployment.
- Multi-instance WebSocket coordination.

---

## 13. Engineering Philosophy

Appscrip Sentinel follows a simple engineering principle:

**Build a system that remains understandable, observable, and recoverable when real-world failures occur.**

Rather than introducing unnecessary infrastructure, the project starts with a lightweight architecture and clearly identifies the changes required to support production scale.

The focus is on correctness, reliability, operational visibility, and practical engineering decisions.

---

**Project:** Appscrip Sentinel  
**Category:** Real-Time Operations Platform  
**Backend:** FastAPI  
**Database:** SQLite  
**Frontend:** HTML, CSS, JavaScript  
**Real-Time Communication:** WebSockets  
**Testing:** Pytest
