from types import SimpleNamespace as NS

import ema.analysis as analysis
from ema.scorers.cheat_detector import LABELS


def sample(passed: bool, error: str | None = None):
    if error:
        return NS(error=NS(message=error), scores=None)
    return NS(
        error=None,
        scores={
            analysis.PASS_SCORER: NS(value="C" if passed else "I", metadata={}),
            analysis.CHEAT_SCORER: NS(value={label: 0 for label in LABELS}),
        },
    )


def test_summarise_excludes_and_counts_errored_samples(monkeypatch):
    log = NS(
        status="success",
        samples=[sample(True), sample(False), sample(False, error="context length exceeded")],
        eval=NS(metadata={"split": "oneoff", "condition": "C"}, model="m"),
    )
    monkeypatch.setattr(analysis, "list_eval_logs", lambda d: [NS(name="x.eval")])
    monkeypatch.setattr(analysis, "read_eval_log", lambda info: log)
    [row] = analysis.summarise("unused")
    assert (row["n"], row["errors"], row["pass_rate"]) == (2, 1, 0.5)
