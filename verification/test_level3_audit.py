"""Only elapsed times may vary. The omitted monthly observation has its own source."""
import pytest

from verification.check_level3 import CODE, HISTORICAL, compare_fields


def test_comparator_seconds_do_not_mask_changed_choices():
    name = CODE + "comparadores/results/choices.csv"
    ref = b"serie,E,seconds\na,3,0.1\n"
    current = b"serie,E,seconds\na,3,0.2\n"
    assert compare_fields(name, current, ref, {})["rows"] == 1
    for bad in (current.replace(b",3,", b",4,"), current.replace(b"0.2", b"nan"),
                current.replace(b"0.2", b"-1"), current + b"a,3,0.2\n"):
        with pytest.raises(ValueError):
            compare_fields(name, bad, ref, {})


def test_source_only_observation_and_all_historical_result_fields():
    ref = b"family,month,h,point,mse,mape_pct\nA,2019-01,1,0.5,0.01,25\n"
    full = b"family,month,h,y,point,mse,mape_pct\nA,2019-01,1,0.4,0.5,0.01,25\n"
    obs = {"2019-01": 0.4}
    assert compare_fields(HISTORICAL, full, ref, obs)["rows"] == 1
    for field in (b"0.4", b"0.5", b"0.01", b"25"):
        with pytest.raises(ValueError):
            compare_fields(HISTORICAL, full.replace(field, b"0.3"), ref, obs)
