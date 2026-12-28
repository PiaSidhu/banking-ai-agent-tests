"""Record the agent's real answers on the laptop, so GitHub can replay them.

Run this after every change to the prompt, the tools or the test cases:
    python record_answers.py
It saves recordings/agent_answers.json. Commit that file with your change.
"""
import json
from datetime import date
from pathlib import Path

from agent import MODEL, ask_agent
from checks import check_answer, fingerprint
from test_cases import TEST_CASES

OUT = Path(__file__).parent / "recordings" / "agent_answers.json"


def main():
    answers, passed = {}, 0
    for case in TEST_CASES:
        print(f"Recording {case['id']}: {case['question']}", flush=True)
        out = ask_agent(case["question"])
        answers[case["id"]] = out
        try:
            check_answer(case, out)
            passed += 1
            print("   pass")
        except AssertionError as error:
            print(f"   FAIL: {error}")

    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps({
        "model": MODEL,
        "recorded_on": date.today().isoformat(),
        "fingerprint": fingerprint(),
        "answers": answers,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSaved {len(answers)} answers to {OUT} ({passed} of {len(TEST_CASES)} pass)")


if __name__ == "__main__":
    main()
