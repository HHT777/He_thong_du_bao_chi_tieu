"""Explicit configuration for the simulated budget experiment."""

import hashlib
import json
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SimConfig:
    seed: int = 20261116
    n_households: int = 200
    n_months: int = 24
    sigma: float = 0.12
    marks: tuple[int, ...] = (10, 15, 20, 25)
    round_day: int = 50_000
    round_limit: int = 100_000
    base_monthly: int = 9_000_000
    base_sigma: float = 0.4
    seasonal_jan_feb: float = 1.20
    seasonal_dec: float = 1.08
    trend_per_month: float = 0.005
    daily_sigma: float = 0.45
    limit_margin_max: float = 0.14
    spike_probability: float = 0.06
    streak_probability: float = 0.06

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-compatible configuration record."""
        return asdict(self)

    def config_hash(self) -> str:
        """Hash the complete simulation configuration."""
        payload = json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()
