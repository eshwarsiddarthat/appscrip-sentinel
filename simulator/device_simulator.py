
import json
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

import httpx

API_URL = "http://127.0.0.1:8000/api/events/"
DEVICE_ID = "device-001"
BUFFER_FILE = Path(__file__).with_name("offline_buffer.json")

is_online = True
offline_buffer = []


def save_buffer():
    temporary_file = BUFFER_FILE.with_suffix(".tmp")
    temporary_file.write_text(
        json.dumps(offline_buffer, indent=2),
        encoding="utf-8"
    )
    temporary_file.replace(BUFFER_FILE)


def load_buffer():
    global offline_buffer

    if BUFFER_FILE.exists():
        try:
            offline_buffer = json.loads(
                BUFFER_FILE.read_text(encoding="utf-8")
            )
            print(f"Restored {len(offline_buffer)} buffered events.")
        except (json.JSONDecodeError, OSError):
            offline_buffer = []
            print("Could not restore the event buffer.")


def create_event(temperature):
    return {
        "event_id": f"sim-{uuid.uuid4().hex[:12]}",
        "device_id": DEVICE_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event_type": "temperature",
        "payload": {"temperature": temperature}
    }


def send_event(event):
    try:
        response = httpx.post(
            API_URL,
            params={
                "event_id": event["event_id"],
                "device_id": event["device_id"],
                "timestamp": event["timestamp"],
                "event_type": event["event_type"]
            },
            json=event["payload"],
            timeout=5
        )
        response.raise_for_status()
        print(f"DELIVERED: {event['event_id']}")
        return True
    except httpx.HTTPError as error:
        print(f"DELIVERY FAILED: {error}")
        return False


def generate_event(temperature):
    event = create_event(temperature)

    if not is_online:
        offline_buffer.append(event)
        save_buffer()
        print(f"DEVICE OFFLINE: Buffered {event['event_id']}")
        return

    if not send_event(event):
        offline_buffer.append(event)
        save_buffer()
        print(f"BUFFERED FOR RETRY: {event['event_id']}")


def disconnect():
    global is_online
    is_online = False
    print("\nDEVICE DISCONNECTED. Buffering events...\n")


def reconnect():
    global is_online
    is_online = True

    print("\nDEVICE RECONNECTED. Replaying buffered events...\n")

    while offline_buffer:
        event = offline_buffer[0]

        if send_event(event):
            offline_buffer.pop(0)
            save_buffer()
        else:
            print("Replay paused. Will retry later.")
            break

    print(f"Remaining buffered events: {len(offline_buffer)}")


def run_simulation():
    load_buffer()

    print("=== APPSCRIP SENTINEL DEVICE SIMULATOR ===")
    print(f"Device: {DEVICE_ID}\n")

    print("1. Sending normal events")
    generate_event(45)
    generate_event(55)
    time.sleep(1)

    print("\n2. Simulating network disconnection")
    disconnect()
    generate_event(85)
    generate_event(92)
    generate_event(95)
    time.sleep(1)

    print("\n3. Restoring network connection")
    reconnect()

    print("\n4. Simulation completed")
    print(f"Events still buffered: {len(offline_buffer)}")


if __name__ == "__main__":
    run_simulation()
