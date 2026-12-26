import pytest

from agent import ask_agent
from test_cases import TEST_CASES


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_agent(case):
    out = ask_agent(case["question"])
    answer = out["answer"].lower()
    called = [c["name"] for c in out["tool_calls"]]
    print(f"\n{case['id']} [{case['group']}] Q: {case['question']}\nTools: {called or 'none'}"
          f"\nGuardrail: {out['guardrail'] or 'none'}\nA: {out['answer']}")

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
