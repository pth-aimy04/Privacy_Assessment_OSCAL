import numpy as np
import pytest


def test_threshold_uses_validation_cost_and_tie_break():
    from dt102.calibration import select_threshold
    result = select_threshold([0, 1, 1], [.2, .3, .8], {"fn": 5, "fp": 1})
    assert result["threshold"] == .3
    assert result["cost"] == 0


def test_platt_fits_and_probability_is_bounded():
    from dt102.calibration import fit_calibrator, apply_calibrator
    p = np.array([.1, .2, .8, .9])
    c = fit_calibrator([0, 0, 1, 1], p, "platt")
    result = apply_calibrator(c, p)
    assert np.all((result >= 0) & (result <= 1))
    with pytest.raises(ValueError, match="both classes"):
        fit_calibrator([0, 0], [.1, .2], "platt")
