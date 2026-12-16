import pytest

from analysis.audit_release_tree import audit


def test_release_audit_rejects_record_data_and_credentials() -> None:
    files = {
        'results/summary.json': b'{"records": 2, "record_ids_sha256": "abc"}',
        'results/leak.json': b'{"data": {"record_ids": [1, 2]}}',
        'results/leak.csv': b'patient_id,score\n1,0.2\n',
        'results/predictions.npz': b'not inspected',
        'notes/key.txt': b'-----BEGIN ' + b'OPENSSH PRIVATE KEY-----',
    }
    errors = audit(files, files.__getitem__)
    assert len(errors) == 4
    assert any('ID list' in error for error in errors)
    assert any('per-record CSV' in error for error in errors)
    assert any('per-record or generated' in error for error in errors)
    assert any('credential' in error for error in errors)


@pytest.mark.parametrize('name', ['outputs/predictions.csv', 'data/raw/record.txt'])
def test_release_audit_rejects_private_directories(name: str) -> None:
    assert audit([name], lambda _: b'')
