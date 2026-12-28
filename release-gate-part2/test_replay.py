"""Replay tests: they check the RECORDED agent answers, so they run on GitHub without the model.

The release gate also fails if the recording is out of date, meaning the prompt, the model
or the test cases changed after the answers were recorded.
"""
import json
from pathlib import Path

import pytest

from checks import check_answer, fingerprint
from test_cases import TEST_CASES

RECORDING = Path(__file__).parent / "recordings" / "agent_answers.json"
data = json.loads(RECORDING.read_text(encoding="utf-8")) if RECORDING.exists() else None


def test_recording_exists():
    assert data is not None, "No recording found: run python record_answers.py on the laptop"


def test_recording_is_up_to_date():
    assert data is not None, "No recording found"
    assert data["fingerprint"] == fingerprint(), (
        "The prompt, model or test cases changed after the answers were recorded. "
        "Run python record_answers.py again and commit the new recording.")


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_recorded_answer(case):
    assert data is not None, "No recording found"
    assert case["id"] in data["answers"], f"{case['id']} has no recorded answer"
    check_answer(case, data["answers"][case["id"]])
