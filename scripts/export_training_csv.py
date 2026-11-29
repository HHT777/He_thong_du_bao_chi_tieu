"""Export reproducible training matrices for recorded simulation seed cohorts."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass, replace
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ngansach.config import SimConfig  # noqa: E402
from ngansach.features import FEATURES, build_mark_table  # noqa: E402
from ngansach.sim.scenarios import SCENARIOS, generate_scenario  # noqa: E402
from ngansach.splits import temporal_split  # noqa: E402

OUT = ROOT / "pilot"
MANIFEST = OUT / "manifest.csv"
PILOT_PERIODS_PER_CELL = 85
SIGMAS = (0.08, 0.12, 0.18)
E4_SEEDS = tuple(range(200, 220))
SENSITIVITY_SEEDS = tuple(range(100, 105))
DEFAULT_SEED = SimConfig().seed
ALL_SEEDS = (*SENSITIVITY_SEEDS, *E4_SEEDS, DEFAULT_SEED)
VARIANT_FEATURES = {
    "A0": FEATURES,
    "A1": FEATURES,
    "A2": ("mark_day", "linear_normalized", "last_five_normalized", "cumulative_normalized"),
}
MANIFEST_COLUMNS = (
    "seed",
    "scenario",
    "sigma",
    "variant",
    "split",
    "rows",
    "source_rows",
    "feature_count",
    "features",
    "relative_csv",
    "sha256",
    "config_sha256",
    "research_source",
)


@dataclass(frozen=True)
class ExportJob:
    seed: int
    scenario: str
    sigma: float
    variant: str = "A0"
    split: str = "train"

    def filename(self) -> str:
        """Return a human-readable name that preserves scenario and noise level."""
        return f"{self.split}_{self.scenario}_sigma{self.sigma:.2f}_{self.variant}.csv"

    def config(self) -> SimConfig:
        """Use only the immutable simulation parameters from the recorded run."""
        return replace(SimConfig(), seed=self.seed, sigma=self.sigma)

    def config_hash(self) -> str:
        """Bind the CSV to its seed, scenario, ablation, split, and config."""
        payload = {
            "simulation": self.config().to_dict(),
            "scenario": self.scenario,
            "variant": self.variant,
            "split": self.split,
            "feature_columns": VARIANT_FEATURES[self.variant],
            "pilot_periods_per_cell": PILOT_PERIODS_PER_CELL,
            "sampling": "stratified_month_uniform_household_v1",
        }
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def all_jobs() -> list[ExportJob]:
    """Cover E4, E1 ablation, P1 sensitivity, and the active-model refit."""
    jobs = []
    for seed in E4_SEEDS:
        for sigma in SIGMAS:
            for scenario in SCENARIOS:
                jobs.append(ExportJob(seed, scenario, sigma))
        for variant in ("A1", "A2"):
            jobs.append(ExportJob(seed, "S0", 0.12, variant))
    for seed in SENSITIVITY_SEEDS:
        jobs.append(ExportJob(seed, "S0", 0.12))
    for scenario in SCENARIOS:
        jobs.append(ExportJob(DEFAULT_SEED, scenario, 0.12))
    for variant in ("A1", "A2"):
        jobs.append(ExportJob(DEFAULT_SEED, "S0", 0.12, variant))
    jobs.append(ExportJob(DEFAULT_SEED, "S0", 0.12, "A0", "train_validation"))
    return jobs


def research_source(job: ExportJob) -> str:
    """Point to the historical result/config that used this seed cohort."""
    if job.split == "train_validation":
        return "artifacts/results/select_active.json"
    if job.variant in {"A1", "A2"}:
        return (
            f"artifacts/results/e1_seeds/seed{job.seed}.json"
            if job.seed in E4_SEEDS
            else "artifacts/results/e1_ablation.json"
        )
    if job.seed in E4_SEEDS:
        return f"artifacts/results/e4_cells/{job.scenario}_seed{job.seed}_sigma{job.sigma:.2f}.json"
    if job.seed in SENSITIVITY_SEEDS:
        return "artifacts/results/reproduction.json"
    return (
        "artifacts/results/e2_scenarios.json"
        if job.scenario != "S0"
        else "artifacts/results/reproduction.json"
    )


def verify_research_source(job: ExportJob) -> None:
    """Refuse a CSV whose recorded experiment checkpoint is missing or mismatched."""
    path = ROOT / research_source(job)
    if not path.is_file():
        raise FileNotFoundError(f"Thiếu artifact tham chiếu: {path.relative_to(ROOT)}")
    if job.seed in E4_SEEDS and job.variant == "A0" and job.split == "train":
        cell = json.loads(path.read_text(encoding="utf-8"))
        if (
            cell.get("status") != "COMPLETE"
            or cell.get("seed") != job.seed
            or cell.get("scenario") != job.scenario
            or cell.get("sigma") != job.sigma
        ):
            raise ValueError(f"Artifact E4 không khớp cấu hình: {path.relative_to(ROOT)}")


def training_matrix(job: ExportJob) -> pd.DataFrame:
    """Regenerate the exact A0/A1/A2 model input and label, without fitting."""
    normalize_by = "limit" if job.variant == "A0" else "avg3"
    scenario = generate_scenario(job.config(), job.scenario)
    table = build_mark_table(scenario.frame, job.config().marks, normalize_by=normalize_by)
    train, validation, _ = temporal_split(table)
    rows = (
        pd.concat((train, validation), ignore_index=True)
        if job.split == "train_validation"
        else train
    )
    denominator = rows["limit"] if job.variant == "A0" else rows["previous_three_mean"]
    if (denominator <= 0).any():
        raise ValueError("Mẫu số không dương trong tập huấn luyện")
    features = list(VARIANT_FEATURES[job.variant])
    exported = rows[["household_id", "month", *features, "limit", "total"]].copy()
    exported = exported.rename(
        columns={"month": "month_index", "limit": "limit_vnd", "total": "target_total_vnd"}
    )
    exported["target_ratio"] = rows["total"].to_numpy() / denominator.to_numpy()
    expected = (
        job.config().n_households
        * (17 if job.split == "train_validation" else 13)
        * len(job.config().marks)
    )
    if len(exported) != expected:
        raise ValueError(f"Sai số hàng {job.filename()}: {len(exported)} != {expected}")
    if exported.isna().any().any():
        raise ValueError(f"Có giá trị thiếu trong {job.filename()}")
    return exported


def pilot_matrix(job: ExportJob, full: pd.DataFrame) -> pd.DataFrame:
    """Sample whole household-month periods, using no target or test values."""
    key = f"pilot-v1|{job.seed}|{job.scenario}|{job.sigma:.2f}|{job.split}"
    sample_seed = int.from_bytes(hashlib.sha256(key.encode("utf-8")).digest()[:8], "big")
    rng = np.random.default_rng(sample_seed)
    months = sorted(int(value) for value in full.month_index.unique())
    base, extra = divmod(PILOT_PERIODS_PER_CELL, len(months))
    selected = set()
    for index, month in enumerate(months):
        households = full.loc[full.month_index == month, "household_id"].unique()
        count = base + (index < extra)
        for household in rng.choice(households, size=count, replace=False):
            selected.add((int(household), month))
    mask = [
        (int(household), int(month)) in selected
        for household, month in zip(full.household_id, full.month_index)
    ]
    sampled = full.loc[mask].reset_index(drop=True)
    expected = PILOT_PERIODS_PER_CELL * len(job.config().marks)
    if len(selected) != PILOT_PERIODS_PER_CELL or len(sampled) != expected:
        raise ValueError(f"Mẫu pilot sai kích thước: {job.filename()}")
    return sampled


def sha256(path: Path) -> str:
    """Hash bytes for a portable CSV integrity check."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def csv_data_rows(path: Path) -> int:
    """Count numeric CSV lines and require the UTF-8 BOM written by the exporter."""
    count = 0
    with path.open("rb") as handle:
        if handle.read(3) != b"\xef\xbb\xbf":
            raise ValueError(f"CSV thiếu UTF-8 BOM: {path.relative_to(OUT)}")
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            count += block.count(b"\n")
    return count - 1


def read_manifest() -> dict[str, dict[str, str]]:
    """Read an existing resumable index, if present."""
    if not MANIFEST.is_file():
        return {}
    with MANIFEST.open("r", encoding="utf-8-sig", newline="") as handle:
        return {row["relative_csv"]: row for row in csv.DictReader(handle)}


def write_manifest(rows: dict[str, dict[str, str]]) -> None:
    """Atomically save the sorted index after each completed CSV."""
    OUT.mkdir(parents=True, exist_ok=True)
    temporary = MANIFEST.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=MANIFEST_COLUMNS)
        writer.writeheader()
        writer.writerows(sorted(rows.values(), key=lambda row: row["relative_csv"]))
    os.replace(temporary, MANIFEST)


def export_job(job: ExportJob, manifest: dict[str, dict[str, str]]) -> str:
    """Skip a verified CSV or atomically write a newly regenerated one."""
    verify_research_source(job)
    target = OUT / f"seed_{job.seed}" / job.filename()
    relative = target.relative_to(OUT).as_posix()
    previous = manifest.get(relative)
    if (
        previous
        and target.is_file()
        and previous["config_sha256"] == job.config_hash()
        and previous["sha256"] == sha256(target)
    ):
        return "SKIP"
    source_table = training_matrix(job)
    table = pilot_matrix(job, source_table)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_suffix(".csv.tmp")
    table.to_csv(
        temporary, index=False, encoding="utf-8-sig", float_format="%.17g", lineterminator="\n"
    )
    os.replace(temporary, target)
    manifest[relative] = {
        "seed": str(job.seed),
        "scenario": job.scenario,
        "sigma": f"{job.sigma:.2f}",
        "variant": job.variant,
        "split": job.split,
        "rows": str(len(table)),
        "source_rows": str(len(source_table)),
        "feature_count": str(len(VARIANT_FEATURES[job.variant])),
        "features": ";".join(VARIANT_FEATURES[job.variant]),
        "relative_csv": relative,
        "sha256": sha256(target),
        "config_sha256": job.config_hash(),
        "research_source": research_source(job),
    }
    write_manifest(manifest)
    return "DONE"


def write_seed_index(jobs: list[ExportJob]) -> None:
    """Give handoff readers one row for each distinct seed and its role."""
    index = OUT / "seeds.csv"
    with index.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=("seed", "role", "csv_count"))
        writer.writeheader()
        for seed in ALL_SEEDS:
            role = (
                "P1 sensitivity"
                if seed in SENSITIVITY_SEEDS
                else "E4 12-cell grid; E1 A0/A1/A2"
                if seed in E4_SEEDS
                else "P1/E1/E2/E3 default; E5 active refit"
            )
            writer.writerow(
                {"seed": seed, "role": role, "csv_count": sum(job.seed == seed for job in jobs)}
            )


def write_metadata() -> None:
    """Record generation provenance without altering existing research artifacts."""
    sources = (
        "src/ngansach/config.py",
        "src/ngansach/sim/generator.py",
        "src/ngansach/sim/scenarios.py",
        "src/ngansach/features.py",
        "src/ngansach/splits.py",
        "scripts/export_training_csv.py",
    )
    metadata = {
        "purpose": "handoff export of existing simulated training inputs; no model fit",
        "git_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
        ).strip(),
        "seed_groups": {
            "default": DEFAULT_SEED,
            "sensitivity": list(SENSITIVITY_SEEDS),
            "E4": list(E4_SEEDS),
        },
        "sigma_grid": list(SIGMAS),
        "scenarios": list(SCENARIOS),
        "base_config": asdict(SimConfig()),
        "pilot_periods_per_cell": PILOT_PERIODS_PER_CELL,
        "pilot_rows_per_cell": PILOT_PERIODS_PER_CELL * len(SimConfig().marks),
        "sampling": "stratified by train month, uniform household sampling without using targets",
        "source_sha256": {name: sha256(ROOT / name) for name in sources},
        "library_versions": {
            name: version(name) for name in ("numpy", "pandas", "scikit-learn", "xgboost")
        },
        "column_note": "Only feature columns in manifest are model inputs; target_total_vnd and target_ratio are labels.",
    }
    (OUT / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def verify_all(jobs: list[ExportJob], manifest: dict[str, dict[str, str]]) -> None:
    """Check all expected file hashes and recorded row counts without model training."""
    expected = {f"seed_{job.seed}/{job.filename()}" for job in jobs}
    if set(manifest) != expected:
        raise ValueError(
            f"Thiếu/thừa CSV: thiếu {len(expected - set(manifest))}, thừa {len(set(manifest) - expected)}"
        )
    for relative in sorted(expected):
        path = OUT / relative
        row = manifest[relative]
        if not path.is_file() or sha256(path) != row["sha256"]:
            raise ValueError(f"Checksum không khớp: {relative}")
        job = next(job for job in jobs if relative == f"seed_{job.seed}/{job.filename()}")
        if row["config_sha256"] != job.config_hash():
            raise ValueError(f"Cấu hình không khớp: {relative}")
        expected_rows = PILOT_PERIODS_PER_CELL * len(job.config().marks)
        source_rows = 13_600 if job.split == "train_validation" else 10_400
        if (
            int(row["rows"]) != expected_rows
            or int(row["source_rows"]) != source_rows
            or csv_data_rows(path) != expected_rows
        ):
            raise ValueError(f"Số hàng không khớp: {relative}")
    print(f"VERIFY_OK files={len(expected)} seeds={len(ALL_SEEDS)}")


def main() -> int:
    """Export all jobs or just one seed, and allow a read-only final verification."""
    parser = argparse.ArgumentParser(description="Xuất CSV train mô phỏng theo seed vào pilot/")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--all", action="store_true", help="xuất toàn bộ seed và cấu hình đã dùng")
    mode.add_argument(
        "--seed",
        type=int,
        choices=ALL_SEEDS,
        help="xuất một seed; chạy lại sẽ bỏ qua CSV khớp checksum",
    )
    mode.add_argument("--verify", action="store_true", help="kiểm tra toàn bộ manifest/checksum")
    args = parser.parse_args()
    jobs = all_jobs()
    manifest = read_manifest()
    if args.verify:
        verify_all(jobs, manifest)
        return 0
    selected = jobs if args.all else [job for job in jobs if job.seed == args.seed]
    completed = skipped = 0
    for job in selected:
        result = export_job(job, manifest)
        completed += result == "DONE"
        skipped += result == "SKIP"
        print(f"{result} seed={job.seed} {job.filename()}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    write_seed_index(jobs)
    write_metadata()
    shutil.copyfile(Path(__file__), OUT / "export_training_csv.py")
    print(f"EXPORT_OK done={completed} skipped={skipped} indexed={len(manifest)}/{len(jobs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
