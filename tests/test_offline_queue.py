from unittest.mock import patch

from sqlalchemy.exc import OperationalError

from cleansight.storage import offline_queue
from cleansight.storage.offline_queue import (
    count_pending_scans,
    delete_pending_scan,
    enqueue_pending_scan,
    list_pending_scans,
    sync_pending_scans,
)
from cleansight.storage.scans import count_scans, get_located_scans


def _sample_scan(**overrides):
    fields = dict(
        litter_coverage_ratio=0.12,
        item_count=3,
        category_counts={"plastic": 2, "paper": 1},
        lat=12.345,
        lon=78.910,
        rainfall_mm=4.5,
        nearest_drainage_m=120.0,
        language="en",
    )
    fields.update(overrides)
    return fields


def test_enqueue_and_list_round_trips_fields(tmp_path):
    queue_path = tmp_path / "pending.db"
    enqueue_pending_scan(**_sample_scan(), db_path=queue_path)

    pending = list_pending_scans(queue_path)
    assert len(pending) == 1
    assert pending[0].category_counts == {"plastic": 2, "paper": 1}
    assert pending[0].lat == 12.345


def test_count_pending_scans_reflects_enqueue_and_delete(tmp_path):
    queue_path = tmp_path / "pending.db"
    assert count_pending_scans(queue_path) == 0

    pending_id = enqueue_pending_scan(**_sample_scan(), db_path=queue_path)
    assert count_pending_scans(queue_path) == 1

    delete_pending_scan(pending_id, queue_path)
    assert count_pending_scans(queue_path) == 0


def test_sync_pending_scans_drains_queue_into_backend_on_success(tmp_path):
    queue_path = tmp_path / "pending.db"
    backend_path = tmp_path / "backend.db"
    enqueue_pending_scan(**_sample_scan(), db_path=queue_path)
    enqueue_pending_scan(**_sample_scan(item_count=1), db_path=queue_path)

    result = sync_pending_scans(queue_db_path=queue_path, backend_db_path=backend_path)

    assert result == {"synced": 2, "failed": 0}
    assert count_pending_scans(queue_path) == 0
    assert count_scans(backend_path) == 2
    assert len(get_located_scans(backend_path)) == 2


def test_sync_pending_scans_leaves_failures_queued(tmp_path):
    queue_path = tmp_path / "pending.db"
    backend_path = tmp_path / "backend.db"
    enqueue_pending_scan(**_sample_scan(), db_path=queue_path)

    with patch.object(
        offline_queue, "record_scan", side_effect=OperationalError("stmt", {}, Exception("down"))
    ):
        result = sync_pending_scans(queue_db_path=queue_path, backend_db_path=backend_path)

    assert result == {"synced": 0, "failed": 1}
    assert count_pending_scans(queue_path) == 1


def test_sync_pending_scans_on_empty_queue_is_a_no_op(tmp_path):
    queue_path = tmp_path / "pending.db"
    backend_path = tmp_path / "backend.db"

    result = sync_pending_scans(queue_db_path=queue_path, backend_db_path=backend_path)

    assert result == {"synced": 0, "failed": 0}
