# Appscrip Sentinel

## Real-Time Device Monitoring & Incident Management Platform

Appscrip Sentinel is a real-time device monitoring and incident management platform built to monitor connected devices, process incoming events, detect operational issues, and help operators manage incidents through a live dashboard.

The project demonstrates event ingestion, rule-based incident detection, WebSocket updates, device silence monitoring, duplicate event protection, and offline event buffering through a device simulator.

## Dashboard Preview

### Overview

![Dashboard Overview](screenshots/01-overview.png)

### Device Monitoring

![Device Monitoring](screenshots/03-devices.png)

### Incident Management

![Incident Management](screenshots/04-incidents.png)

### Event Explorer

![Event Explorer](screenshots/06-events-top.png)

### API Documentation

![API Documentation](screenshots/08-api-docs.png)

## Key Features

- Device registration and monitoring.
- Real-time event ingestion through REST APIs.
- Live dashboard updates using WebSockets.
- Rule-based incident detection.
- Temperature threshold and device silence monitoring.
- Incident acknowledgement and resolution.
- Duplicate event protection.
- Out-of-order event handling.
- Device online and offline status tracking.
- Persistent offline event buffering in the simulator.
- Automatic replay of buffered events after reconnection.
- API documentation through Swagger UI.
- Automated backend tests.

## Technology Stack

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- WebSockets

**Frontend**
- HTML
- CSS
- JavaScript

**Testing and Tools**
- Pytest
- HTTPX
- Git and GitHub

## Architecture

```text
                  Device Simulator
                         |
                         v
                   FastAPI Backend
                         |
              +----------+----------+
              |          |          |
           Devices     Events     Rules
              |          |          |
              +----------+----------+
                         |
                   Event Processor
                         |
              +----------+----------+
              |                     |
        Incident Engine       SQLite Database
              |
              v
        WebSocket Manager
              |
              v
         Live Dashboard
```

## Project Structure

```text
appscrip-sentinel/
|
├── backend/
│   ├── frontend/
│   │   └── index.html
│   ├── routes/
│   │   ├── devices.py
│   │   ├── events.py
│   │   ├── incidents.py
│   │   └── rules.py
│   ├── __init__.py
│   ├── database.py
│   ├── event_processor.py
│   ├── init_db.py
│   ├── main.py
│   ├── models.py
│   ├── silence_monitor.py
│   └── websocket_manager.py
|
├── simulator/
│   └── device_simulator.py
|
├── screenshots/
|
├── tests/
│   ├── test_api.py
│   └── README.md
|
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/eshwarsiddarthat/appscrip-sentinel.git
cd appscrip-sentinel
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Start the backend

```bash
uvicorn backend.main:app --reload
```

Backend:

`http://127.0.0.1:8000`

Swagger API documentation:

`http://127.0.0.1:8000/docs`

### 6. Start the frontend

Open a second terminal from the project root and activate the virtual environment if needed.

Run:

```bash
python -m http.server 5500 --directory backend/frontend
```

Open the dashboard:

`http://127.0.0.1:5500/index.html`

### 7. Run the device simulator

Open a third terminal from the project root and activate the virtual environment if needed.

Run:

```bash
python simulator/device_simulator.py
```

The simulator generates device events, simulates a network disconnection, buffers events locally, and replays buffered events after reconnection.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/devices/` | Register a device |
| GET | `/api/devices/` | Retrieve devices |
| POST | `/api/events/` | Receive a device event |
| GET | `/api/events/` | Retrieve events |
| POST | `/api/rules/` | Create a monitoring rule |
| GET | `/api/rules/` | Retrieve rules |
| GET | `/api/incidents/` | Retrieve incidents |
| PATCH | `/api/incidents/{id}` | Update an incident |

Refer to Swagger UI for the available request parameters and response schemas.

## Reliability and Error Handling

The platform includes several mechanisms to improve reliability:

- Event identifiers and database uniqueness constraints help prevent duplicate event storage for a device.
- Event timestamps are used to handle out-of-order delivery and avoid allowing older events to overwrite newer device state.
- The simulator maintains a persistent local JSON buffer for events generated while disconnected.
- Buffered events are replayed after connectivity is restored.
- Pending events are considered during application startup recovery.
- Device silence monitoring detects devices that stop reporting.
- Incident records preserve operational history.
- WebSocket updates keep the dashboard informed of changes.

The current implementation uses SQLite and a single application process. Production deployments would benefit from a dedicated message broker, background worker system, stronger concurrent incident deduplication, authentication, and a production database.

## Testing

Run the automated test suite:

```bash
python -m pytest -v
```

The implemented test suite covers:

- API health check.
- Unknown device event handling.
- Event ingestion.
- Duplicate event handling.
- Incident creation.
- Incident resolution.

Latest local test result: **6 passed**.

## Design Decisions and Limitations

This project uses FastAPI and SQLite to keep local setup simple while demonstrating the core monitoring workflow.

WebSockets provide live dashboard updates, while REST APIs support device registration, event ingestion, and incident management.

The simulator demonstrates persistent buffering and replay during network interruptions.

SQLite and the current in-process monitoring implementation are intended for a lightweight demonstration, not a multi-node production deployment.

## Future Improvements

- Message broker integration using Redis or RabbitMQ.
- Distributed background event processing.
- Authentication and role-based access control.
- PostgreSQL for production persistence.
- Stronger concurrency-safe incident deduplication.
- Monitoring and metrics integration.
- Containerized deployment.

## Project

**Appscrip Sentinel — Real-Time Device Monitoring & Incident Management Platform**

Built as a demonstration of backend engineering, real-time communication, event processing, reliability, and operational monitoring.
