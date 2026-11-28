"""Strict API request payloads; VND amounts reject floating-point JSON numbers."""

from datetime import date
from unicodedata import category

from pydantic import BaseModel, Field, StrictInt, field_validator


class EmailInput(BaseModel):
    email: str = Field(min_length=3, max_length=320)

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        """BR19: reject obviously malformed login identifiers without optional packages."""
        normalized = value.strip().lower()
        if (
            normalized.count("@") != 1
            or " " in normalized
            or "." not in normalized.rsplit("@", 1)[1]
            or any(category(character) in {"Cc", "Cf", "Cs"} for character in normalized)
        ):
            raise ValueError("Địa chỉ email không hợp lệ.")
        return normalized


class RegisterInput(EmailInput):
    password: str = Field(min_length=8, max_length=128)


class DemoSeedInput(RegisterInput):
    """Optional credentials supplied only when demo mode is enabled."""


class LoginInput(EmailInput):
    password: str = Field(min_length=1, max_length=128)


class PeriodInput(BaseModel):
    year: int = Field(ge=1900, le=9999)
    month: int = Field(ge=1, le=12)


class LimitInput(BaseModel):
    amount_vnd: StrictInt = Field(gt=0)
    category_id: int | None = None
    note: str | None = Field(default=None, max_length=255)


class CategoryInput(BaseModel):
    name: str = Field(min_length=1, max_length=120)


class TransactionInput(BaseModel):
    txn_date: date
    amount_vnd: StrictInt = Field(gt=0)
    category_id: int | None = None
    kind: str = "expense"
    method: str = Field(min_length=1, max_length=80)
    force: bool = False


class TransactionPatch(BaseModel):
    txn_date: date | None = None
    amount_vnd: StrictInt | None = Field(default=None, gt=0)
    category_id: int | None = None
    kind: str | None = None
    reason: str | None = None


class DeleteInput(BaseModel):
    reason: str | None = None


class ForecastInput(BaseModel):
    mark_day: int


class DecisionInput(BaseModel):
    choice: str
    action: str
    reason: str | None = None
    new_limit_vnd: StrictInt | None = Field(default=None, gt=0)


class AdvanceInput(BaseModel):
    period_id: int | None = None
    days: int | None = Field(default=None, ge=1, le=31)
    to_mark: bool = False
