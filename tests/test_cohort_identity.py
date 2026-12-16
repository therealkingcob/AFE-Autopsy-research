import pytest

from analysis.cohort_identity import (
    check_record_ids,
    ordered_id_digest,
    record_digest,
    same_records,
)


def test_ordered_cohort_fingerprints() -> None:
    ids = [9, 38, 40]
    legacy = {"records": 3, "record_ids": ids}
    public = {"records": 3, "record_ids_sha256": ordered_id_digest(ids)}
    assert same_records(legacy, public)
    check_record_ids(public, ids)
    with pytest.raises(ValueError, match="ordered"):
        check_record_ids(public, ids[::-1])
    with pytest.raises(ValueError, match="duplicate"):
        record_digest({"record_ids": [9, 9]})
    with pytest.raises(ValueError, match="fingerprint"):
        record_digest({"records": 3})
