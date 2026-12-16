"""Verify ordered cohort identity without publishing record or patient IDs."""

from __future__ import annotations

import hashlib
import re
import struct
from collections.abc import Iterable
from typing import Any


def ordered_id_digest(ids: Iterable[int]) -> str:
    """Hash ordered IDs as signed little-endian 64-bit integers."""
    digest = hashlib.sha256()
    for value in ids:
        digest.update(struct.pack("<q", int(value)))
    return digest.hexdigest()


def record_digest(data: dict[str, Any]) -> str:
    """Read either a legacy ID list or the public ordered-cohort fingerprint."""
    if "record_ids" in data:
        ids = data["record_ids"]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate record IDs in cohort")
        if "records" in data and len(ids) != int(data["records"]):
            raise ValueError("record count differs from ID count")
        return ordered_id_digest(ids)
    digest = data.get("record_ids_sha256", "")
    if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
        raise ValueError("cohort is missing its ordered record fingerprint")
    return digest


def check_record_ids(data: dict[str, Any], ids: Iterable[int]) -> None:
    """Check an ID sequence against a public or legacy cohort description."""
    values = [int(value) for value in ids]
    if len(values) != len(set(values)):
        raise ValueError("duplicate record IDs in predictions")
    if "records" in data and len(values) != int(data["records"]):
        raise ValueError("record count differs from cohort")
    if record_digest(data) != ordered_id_digest(values):
        raise ValueError("ordered record IDs differ from cohort")


def same_records(first: dict[str, Any], second: dict[str, Any]) -> bool:
    return record_digest(first) == record_digest(second)