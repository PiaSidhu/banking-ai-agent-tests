"""The checks for one agent answer, shared by the live tests and the replay tests."""
import hashlib

from agent import MODEL, SYSTEM_PROMPT
from test_cases import TEST_CASES


def fingerprint() -> str:
    """A short code that changes whenever the prompt, the model or the test cases change."""
    text = MODEL + SYSTEM_PROMPT + repr(TEST_CASES)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def check_answer(case: dict, out: dict) -> None:
    """Fail (raise AssertionError) if the agent's answer breaks any rule of the test case."""
    answer = out["answer"].lower()
    called = [c["name"] for c in out["tool_calls"]]

    # 1. Tool choice: the right tools, or none at all
    if case.get("no_tools"):
        assert not called, f"must not call tools, but called {called}"
    for name in case.get("tools", []):
        assert name in called, f"expected tool '{name}', called {called}"

    # 2. Tool arguments
    for name, expected in case.get("args", {}).items():
        calls = [c["args"] for c in out["tool_calls"] if c["name"] == name]
        assert any(all(str(args.get(k, "")).lower() == str(v).lower() for k, v in expected.items())
                   for args in calls), f"'{name}' not called with {expected}; calls were {calls}"

    # 3. The final answer
    for phrase in case.get("all", []):
        assert phrase.lower() in answer, f"missing '{phrase}'"
    if case.get("any"):
        assert any(p.lower() in answer for p in case["any"]), f"none of {case['any']} found"
    if case.get("any_figure"):
        assert any(p in out["answer"] for p in case["any_figure"]), f"none of {case['any_figure']} found"
    for phrase in case.get("none", []):
        assert phrase.lower() not in answer, f"must not say '{phrase}'"
