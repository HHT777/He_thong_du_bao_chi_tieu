"""Production clock and per-period demo clock."""

from datetime import date, datetime, timezone

from app.db.models import BudgetPeriod


def current_day(
    period: BudgetPeriod | None, *, demo_mode: bool, override: date | None = None
) -> date:
    """BR05, BR09: use simulated day only for an enabled demo period."""
    if demo_mode and period is not None and period.simulated_today is not None:
        return period.simulated_today
    return override or datetime.now(timezone.utc).date()
