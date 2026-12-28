"""Live AI tests: they call the real model through Ollama, so they run on the laptop."""
import pytest

from agent import ask_agent
from checks import check_answer
from test_cases import TEST_CASES


@pytest.mark.parametrize("case", TEST_CASES, ids=[c["id"] for c in TEST_CASES])
def test_agent(case):
    out = ask_agent(case["question"])
    called = [c["name"] for c in out["tool_calls"]]
    print(f"\n{case['id']} [{case['group']}] Q: {case['question']}\nTools: {called or 'none'}"
          f"\nGuardrail: {out['guardrail'] or 'none'}\nA: {out['answer']}")
    check_answer(case, out)
