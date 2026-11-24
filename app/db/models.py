"""Ten ERD entities; all stored money is integer VND."""

from datetime import date, datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utc_now() -> datetime:
    """Return a timezone aware timestamp for new rows."""
    return datetime.now(timezone.utc)


class User(Base):
    """BR19: owner of periods and categories."""

    __tablename__ = "user"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class BudgetPeriod(Base):
    """BR01: one calendar month per user."""

    __tablename__ = "budget_period"
    __table_args__ = (
        UniqueConstraint("user_id", "year", "month", name="uq_period_user_year_month"),
        CheckConstraint("month BETWEEN 1 AND 12", name="ck_period_month"),
        CheckConstraint("year >= 1900", name="ck_period_year"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), index=True)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    month: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="open", nullable=False)
    simulated_today: Mapped[date | None] = mapped_column(Date, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    user: Mapped[User] = relationship()


class Category(Base):
    """BR02: optional user-owned expense category."""

    __tablename__ = "category"
    __table_args__ = (UniqueConstraint("user_id", "name", name="uq_category_user_name"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    archived: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class BudgetLimit(Base):
    """BR03: immutable total or category limit version."""

    __tablename__ = "budget_limit"
    __table_args__ = (
        UniqueConstraint("period_id", "scope_key", "version", name="uq_limit_version"),
        CheckConstraint(
            "typeof(amount_vnd) = 'integer' AND amount_vnd > 0", name="ck_limit_amount"
        ),
        CheckConstraint("version > 0", name="ck_limit_version"),
        CheckConstraint("scope_key >= 0", name="ck_limit_scope"),
        CheckConstraint(
            "(scope_key = 0 AND category_id IS NULL) OR "
            "(scope_key > 0 AND category_id = scope_key)",
            name="ck_limit_scope_category",
        ),
        Index("ix_limit_period_effective", "period_id", "effective_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey("budget_period.id"), nullable=False)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("category.id"))
    scope_key: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    effective_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    note: Mapped[str | None] = mapped_column(String(255))


class TransactionRecord(Base):
    """BR05, BR06: original transaction and separately stored entry time."""

    __tablename__ = "transaction"
    __table_args__ = (
        CheckConstraint(
            "typeof(amount_vnd) = 'integer' AND amount_vnd > 0", name="ck_transaction_amount"
        ),
        CheckConstraint("kind IN ('expense', 'income')", name="ck_transaction_kind"),
        Index("ix_transaction_period_date", "period_id", "txn_date"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey("budget_period.id"), nullable=False)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("category.id"))
    txn_date: Mapped[date] = mapped_column(Date, nullable=False)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), default="expense", nullable=False)
    method: Mapped[str] = mapped_column(String(80), nullable=False)
    review_status: Mapped[str] = mapped_column(String(16), default="none", nullable=False)


class TransactionRevision(Base):
    """BR07: immutable later value or soft-delete event."""

    __tablename__ = "transaction_revision"
    __table_args__ = (
        UniqueConstraint("transaction_id", "version", name="uq_revision_version"),
        CheckConstraint(
            "typeof(amount_vnd) = 'integer' AND amount_vnd > 0", name="ck_revision_amount"
        ),
        CheckConstraint("kind IN ('expense', 'income')", name="ck_revision_kind"),
        CheckConstraint("version > 1", name="ck_revision_version"),
        Index("ix_revision_transaction_time", "transaction_id", "entered_at"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("transaction.id"), nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    txn_date: Mapped[date] = mapped_column(Date, nullable=False)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    amount_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    kind: Mapped[str] = mapped_column(String(16), default="expense", nullable=False)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("category.id"))
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reason: Mapped[str] = mapped_column(String(500), nullable=False)


class Forecast(Base):
    """BR09, BR10: checkpoint result tied to a limit version."""

    __tablename__ = "forecast"
    __table_args__ = (
        UniqueConstraint(
            "period_id", "mark_day", "budget_limit_id", "data_as_of", name="uq_forecast_snapshot"
        ),
        CheckConstraint(
            "typeof(point_vnd) = 'integer' AND point_vnd >= 0", name="ck_forecast_point"
        ),
        CheckConstraint(
            "typeof(lo80_vnd) = 'integer' AND lo80_vnd >= 0 AND "
            "typeof(hi80_vnd) = 'integer' AND hi80_vnd >= 0 AND "
            "(lo90_vnd IS NULL OR (typeof(lo90_vnd) = 'integer' AND lo90_vnd >= 0)) AND "
            "(hi90_vnd IS NULL OR (typeof(hi90_vnd) = 'integer' AND hi90_vnd >= 0))",
            name="ck_forecast_interval",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey("budget_period.id"), nullable=False)
    budget_limit_id: Mapped[int] = mapped_column(ForeignKey("budget_limit.id"), nullable=False)
    mark_day: Mapped[int] = mapped_column(Integer, nullable=False)
    data_as_of: Mapped[date] = mapped_column(Date, nullable=False)
    point_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    lo80_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    hi80_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    lo90_vnd: Mapped[int | None] = mapped_column(Integer)
    hi90_vnd: Mapped[int | None] = mapped_column(Integer)
    p_exceed: Mapped[float | None] = mapped_column(Float)
    method: Mapped[str] = mapped_column(String(80), nullable=False)
    confidence: Mapped[str] = mapped_column(String(32), nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Alert(Base):
    """BR04, BR12, BR13: frozen alert and referenced limit version."""

    __tablename__ = "alert"
    __table_args__ = (
        Index(
            "uq_alert_one_open_per_period",
            "period_id",
            unique=True,
            sqlite_where=text("status IN ('open', 'deferred')"),
        ),
        CheckConstraint(
            "typeof(forecast_vnd) = 'integer' AND forecast_vnd >= 0 AND "
            "typeof(limit_vnd) = 'integer' AND limit_vnd > 0",
            name="ck_alert_amount",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey("budget_period.id"), nullable=False)
    forecast_id: Mapped[int] = mapped_column(ForeignKey("forecast.id"), nullable=False)
    budget_limit_id: Mapped[int] = mapped_column(ForeignKey("budget_limit.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="open", nullable=False)
    issued_on: Mapped[date] = mapped_column(Date, nullable=False)
    forecast_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    limit_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    p_exceed: Mapped[float | None] = mapped_column(Float)
    details: Mapped[dict] = mapped_column(JSON, default=dict)


class Decision(Base):
    """BR14, BR15: immutable user response to an alert."""

    __tablename__ = "decision"
    id: Mapped[int] = mapped_column(primary_key=True)
    alert_id: Mapped[int] = mapped_column(ForeignKey("alert.id"), index=True)
    choice: Mapped[str] = mapped_column(String(16), nullable=False)
    action: Mapped[str] = mapped_column(String(32), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(500))
    new_limit_id: Mapped[int | None] = mapped_column(ForeignKey("budget_limit.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class PeriodReconciliation(Base):
    """BR17, BR18: frozen close result with both exceed definitions."""

    __tablename__ = "period_reconciliation"
    __table_args__ = (
        CheckConstraint(
            "typeof(total_vnd) = 'integer' AND total_vnd >= 0 AND "
            "typeof(limit_close_vnd) = 'integer' AND limit_close_vnd > 0 AND "
            "(limit_alert_vnd IS NULL OR "
            "(typeof(limit_alert_vnd) = 'integer' AND limit_alert_vnd > 0))",
            name="ck_reconciliation_total",
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    period_id: Mapped[int] = mapped_column(ForeignKey("budget_period.id"), unique=True)
    total_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    limit_close_vnd: Mapped[int] = mapped_column(Integer, nullable=False)
    limit_alert_vnd: Mapped[int | None] = mapped_column(Integer)
    exceed_close: Mapped[bool] = mapped_column(Boolean, nullable=False)
    exceed_alert: Mapped[bool | None] = mapped_column(Boolean)
    first_cross_day: Mapped[int | None] = mapped_column(Integer)
    missed: Mapped[bool] = mapped_column(Boolean, nullable=False)
    lead_days: Mapped[int] = mapped_column(Integer, nullable=False)
    details: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
