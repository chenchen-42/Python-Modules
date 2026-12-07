#!/usr/bin/env python3

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


# Enum: a closed set of named choices, any other value is rejected.
class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def check_business_rules(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')
        if self.contact_type == ContactType.PHYSICAL and not self.is_verified:
            raise ValueError("Physical contact reports must be verified")
        if (self.contact_type == ContactType.TELEPATHIC
                and self.witness_count < 3):
            raise ValueError(
                "Telepathic contact requires at least 3 witnesses")
        if self.signal_strength > 7.0 and not (
                self.message_received and self.message_received.strip()):
            raise ValueError("Strong signals (> 7.0) must include a message")
        return self


def first_error_message(error: ValidationError) -> str:
    message: str = str(error.errors()[0]["msg"])
    return message.removeprefix("Value error, ")


def build_report(**changes: object) -> AlienContact:
    data: dict[str, object] = {
        "contact_id": "AC_2024_001",
        "timestamp": "2024-03-10T22:15:00",
        "location": "Area 51, Nevada",
        "contact_type": "radio",
        "signal_strength": 8.5,
        "duration_minutes": 45,
        "witness_count": 5,
        "message_received": "Greetings from Zeta Reticuli",
    }
    data.update(changes)
    return AlienContact.model_validate(data)


def display_contact(contact: AlienContact) -> None:
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    print(f"Message: '{contact.message_received}'")


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 40)

    try:
        contact: AlienContact = build_report()
        print("Valid contact report:")
        display_contact(contact)
    except ValidationError as error:
        print(f"Unexpected validation error: {first_error_message(error)}")

    print()
    print("=" * 40)
    try:
        build_report(contact_type="telepathic", witness_count=2,
                     signal_strength=5.0)
    except ValidationError as error:
        print("Expected validation error:")
        print(first_error_message(error))

    print()
    print("Other business rules:")
    broken_reports: list[dict[str, object]] = [
        {"contact_id": "XX_2024_001"},
        {"contact_type": "physical", "is_verified": False},
        {"signal_strength": 9.0, "message_received": None},
    ]
    for changes in broken_reports:
        try:
            build_report(**changes)
        except ValidationError as error:
            print(f"- {first_error_message(error)}")


if __name__ == "__main__":
    main()
