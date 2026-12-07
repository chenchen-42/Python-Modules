#!/usr/bin/env python3

# venv creation:
# uv venv # create venv
# source .venv/bin/activate
# uv pip install pydantic mypy flake8
# -> easier to have mypy close to pydantic

from datetime import datetime

from pydantic import BaseModel, Field, ValidationError


class SpaceStation(BaseModel):
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)


def first_error_message(error: ValidationError) -> str:
    message: str = str(error.errors()[0]["msg"])
    return message.removeprefix("Value error, ")


def display_station(station: SpaceStation) -> None:
    status: str = (
        "Operational" if station.is_operational
        else "Non-operational"
    )
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level}%")
    print(f"Oxygen: {station.oxygen_level}%")
    print(f"Last Maintenance: {station.last_maintenance}")
    print(f"Status: {status}")


def main() -> None:
    print("Space Station Data Validation")
    print("=" * 40)

    data: dict[str, object] = {
        "station_id": "ISS001",
        "name": "International Space Station",
        "crew_size": 6,
        "power_level": 85.5,
        "oxygen_level": 92.3,
        # Pydantic converts this str at runtime
        # last_maintenance=datetime(2026, 12, 06, 10, 55, 0)
        "last_maintenance": "2026-12-06T05:55:00",
    }
    try:
        station: SpaceStation = SpaceStation.model_validate(data)
        print("Valid station created:")
        display_station(station)
    except ValidationError as error:
        print(f"Unexpected validation error: {(error)}")

    print()
    print("=" * 40)
    invalid_data: dict[str, object] = dict(data, crew_size=25)
    try:
        SpaceStation.model_validate(invalid_data)
        print("Invalid station was accepted (this should not happen)")
    except ValidationError as error:
        print("Expected validation error:")
        print(first_error_message(error))


if __name__ == "__main__":
    main()
