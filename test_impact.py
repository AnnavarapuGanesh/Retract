import pytest

from experiments import DEV, HELD, generate, run
from impact import STRATEGIES, Observation, assess


def test_blind():
    assert not set(DEV).intersection(HELD)
    for seed in DEV:
        assert list(generate(seed, 1)) == list(generate(seed, 1))
        results = [run(seed, 1, s) for s in STRATEGIES]
        assert results[0]["missed"] == 0
        assert len({r["tp"] + r["missed"] + r["deferred"] for r in results}) == 1


def test_variance():
    obs = Observation(True, True, True, (True, False, True, True, False), True)
    for name in STRATEGIES[3:]:
        assert assess(name, obs) == "review"
    with pytest.raises(ValueError):
        assess("unrecognised", obs)
    assert assess("S4", Observation(True, None, True, (), False)) == "review"
