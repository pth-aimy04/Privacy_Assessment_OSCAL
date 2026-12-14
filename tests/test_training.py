import numpy as np
import pytest
from test_dataset import make_record


def test_features_exclude_targets_and_unknown_not_false():
    from dt102.models import feature_rows
    r = make_record()
    r["context"].update({"priority_review": 1, "reference_controls": "AC-3", "notice_given": None})
    a = feature_rows([r], use_context=True)
    r["priority_review"] = 1
    r["threat_labels"] = ["VM01"]
    r["context"]["priority_review"] = 0
    assert a == feature_rows([r], use_context=True)
    assert a[0]["notice_given"] == "__unknown__"
    assert "reference_controls" not in a[0]


def test_train_only_vocabulary_deterministic_and_no_test_argument(tmp_path):
    from dt102.models import train_model, load_model, predict_probability
    train = [make_record(i) for i in range(20)]
    valid = [make_record(i + 100) for i in range(8)]
    valid[0]["text"] += " validationonlycanary"
    config = {"method": "text_context", "seed": 42, "C_grid": [1.0], "smoke": True}
    train_model(train, valid, config, tmp_path / "a")
    train_model(train, valid, config, tmp_path / "b")
    a, _ = load_model(tmp_path / "a")
    b, _ = load_model(tmp_path / "b")
    assert "validationonlycanary" not in a.named_steps["features"].named_transformers_["text"].vocabulary_
    np.testing.assert_allclose(predict_probability(a, valid), predict_probability(b, valid))
    with pytest.raises(FileExistsError):
        train_model(train, valid, config, tmp_path / "a")


def test_training_refuses_overlap_and_synthetic_research(tmp_path):
    from dt102.models import train_model
    records = [make_record(i) for i in range(8)]
    with pytest.raises(ValueError, match="overlap"):
        train_model(records, records, {"smoke": True}, tmp_path / "bad")
    with pytest.raises(ValueError, match="synthetic"):
        train_model(records, [make_record(99)], {}, tmp_path / "research")
