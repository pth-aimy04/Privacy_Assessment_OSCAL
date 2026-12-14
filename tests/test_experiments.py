import subprocess
import sys
from pathlib import Path
import pytest
from test_dataset import make_record


def test_runner_outputs_locked_artifacts_and_static_report(tmp_path):
    from dt102.experiments import run_experiments
    from dt102.reporting import build_report
    from dt102.io import read_json
    config = {"seeds": [42], "variants": ["text_context"], "split_seed": 42, "n_folds": 10,
              "C_grid": [1], "costs": {"fn": 5, "fp": 1}}
    output = tmp_path / "smoke"
    run_experiments([make_record(i) for i in range(120)], config, output, smoke=True)
    assert (output / "text_context/seed-42/model/locked.json").exists()
    assert read_json(output / "manifest.json")["status"] == "synthetic smoke only"
    assert build_report(output)["figures"] >= 3
    with pytest.raises(FileExistsError):
        run_experiments([make_record(i) for i in range(120)], config, output, smoke=True)


def test_cli_rejects_retired_risk_training_workflow(tmp_path):
    result = subprocess.run([sys.executable, "scripts/dt102.py", "prepare-data", "--input", "unused.json",
                             "--output", str(tmp_path / "prepared")], capture_output=True, text=True)
    assert result.returncode == 2
    assert "invalid choice" in result.stderr.lower()
    assert not (tmp_path / "prepared").exists()
