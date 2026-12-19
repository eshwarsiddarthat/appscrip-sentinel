
from backend.database import Base
from backend.database import engine

from backend.models import Device
from backend.models import Event
from backend.models import Rule
from backend.models import Incident


def initialize_database():

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully.")


if __name__ == "__main__":

    initialize_database()
