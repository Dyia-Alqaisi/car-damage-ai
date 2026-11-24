"""Shared CSV repair decisions for severity assessment and cost calculation."""
import csv
from pathlib import Path


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(line for line in stream if not line.startswith("#")))


def repair_rule(rows: list[dict], damage: str, severity: str) -> dict:
    for level in (severity, "any"):
        for row in rows:
            if row["damage_type"] == damage and row["severity"] == level:
                if row["decision"] not in {"repair", "replace", "expert_review"}:
                    raise ValueError("Invalid repair rule decision")
                return row
    raise LookupError(f"Missing repair rule: {damage}/{severity}")
