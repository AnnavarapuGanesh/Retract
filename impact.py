"""Only observations cross the evaluator boundary."""

from dataclasses import dataclass

STRATEGIES = ("S0", "S1", "S2", "S3", "S4", "S4-no-verifier", "S4-no-fields")


@dataclass(frozen=True)
class Observation:
    read: bool
    field: bool | None
    before: bool
    trials: tuple[bool, ...]
    valid: bool


def assess(strategy: str, obs: Observation) -> str:
    if strategy not in STRATEGIES:
        raise ValueError("unknown strategy")
    if strategy == "S0":
        return "redo"
    if strategy == "S1":
        return "redo" if obs.read else "clear"
    if strategy == "S2":
        if obs.field is None:
            return "review"
        return "redo" if obs.field else "clear"
    if strategy.startswith("S4"):
        if strategy != "S4-no-verifier" and not obs.valid:
            return "review"
        if strategy != "S4-no-fields":
            if obs.field is None:
                return "review"
            if not obs.field:
                return "clear"
    if len(obs.trials) != 5 or len(set(obs.trials)) != 1:
        return "review"
    return "redo" if obs.trials[0] != obs.before else "clear"
