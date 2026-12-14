import json
import pytest
from test_dataset import make_record


def test_single_class_metrics_explicit_undefined():
    from dt102.evaluation import binary_metrics
    result = binary_metrics([0, 0], [.1, .2], .5)
    assert result["pr_auc"] is None
    assert result["recall"] is None
    assert result["undefined"]
    assert result["macro_f1"] is None
    assert result["micro_f1"] == 1.0


def test_locked_evaluation_never_refits_and_threshold_unchanged(tmp_path, monkeypatch):
    from dt102.models import train_model
    from dt102.calibration import lock_bundle
    from dt102.evaluation import evaluate_locked
    import dt102.calibration as calibration
    parts = [[make_record(i + offset) for i in range(12)] for offset in (0, 100, 200, 300, 400)]
    train_model(parts[0], parts[1], {"smoke": True, "method": "text", "C_grid": [1]}, tmp_path / "model")
    lock_bundle(tmp_path / "model", parts[2], parts[3], {"method": "platt", "costs": {"fn": 5, "fp": 1}})
    before = (tmp_path / "model" / "locked.json").read_bytes()
    def forbidden(*args, **kwargs):
        raise AssertionError("test must never fit or select threshold")
    monkeypatch.setattr(calibration, "fit_calibrator", forbidden)
    monkeypatch.setattr(calibration, "select_threshold", forbidden)
    a = evaluate_locked(tmp_path / "model", parts[4], tmp_path / "eval-a")
    for r in parts[4]:
        r["priority_review"] = 1 - r["priority_review"]
    b = evaluate_locked(tmp_path / "model", parts[4], tmp_path / "eval-b")
    assert a["threshold"] == b["threshold"]
    assert before == (tmp_path / "model" / "locked.json").read_bytes()
    with pytest.raises(ValueError, match="overlap"):
        evaluate_locked(tmp_path / "model", parts[0], tmp_path / "bad")
    with pytest.raises(FileExistsError):
        evaluate_locked(tmp_path / "model", parts[4], tmp_path / "eval-a")


def test_lock_rejects_calibration_test_overlap_and_relocking(tmp_path):
    from dt102.models import train_model
    from dt102.calibration import lock_bundle
    train_model([make_record(i) for i in range(12)], [make_record(i+100) for i in range(12)],
                {"smoke": True, "method": "text", "C_grid": [1]}, tmp_path / "model")
    calibration = [make_record(i + 200) for i in range(12)]
    with pytest.raises(ValueError, match="overlap"):
        lock_bundle(tmp_path / "model", calibration, calibration, {"method": "none", "costs": {"fn": 5, "fp": 1}})


def test_evaluation_recomputes_groups_instead_of_trusting_input_ids(tmp_path, monkeypatch):
    from dt102.models import train_model
    from dt102.calibration import lock_bundle
    from dt102.evaluation import evaluate_locked
    import dt102.evaluation as evaluation
    parts = [[make_record(i + offset) for i in range(12)] for offset in (0, 100, 200, 300, 400)]
    train_model(parts[0], parts[1], {"smoke": True, "method": "text", "C_grid": [1]}, tmp_path / "model")
    lock_bundle(tmp_path / "model", parts[2], parts[3], {"method": "none", "costs": {"fn": 5, "fp": 1}})
    for i, r in enumerate(parts[4]):
        r["provider_id"] = "same-test-provider"
        r["group_id"] = f"forged-{i}"
    captured = []
    def capture(rows, *args, **kwargs):
        captured.extend(rows)
        return {}
    monkeypatch.setattr(evaluation, "group_bootstrap", capture)
    evaluate_locked(tmp_path / "model", parts[4], tmp_path / "evaluation")
    assert len({r["group_id"] for r in captured}) == 1
