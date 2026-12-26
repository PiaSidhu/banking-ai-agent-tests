# Banking AI Agent Tests

A **tool-using AI agent** for retail banking, built with **LangGraph** and a local Ollama model, and the test suite that checks it.

The agent answers customer questions by deciding which banking tools to call: balances, transactions, fund facts and currency conversion. The tests check **which tools it calls, with which inputs**, and whether the final answer is correct and safe.

All data is fictional. Everything runs locally: no cloud API, no cost.

## How the agent works

```
Question → payment guardrail → model decides → tool runs → model decides → ... → answer → answer check
```

1. **Payment guardrail (code):** transfer and payment requests get a fixed refusal before reaching the model.
2. **Agent loop (LangGraph):** `llama3.1:8b` reads the question and either answers or calls a tool; the tool result goes back to the model, until it answers.
3. **Answer check (code):** if a tool was used but the answer contains none of the tool's figures, the agent is asked once to answer again with them.

| Tool | What it returns |
|---|---|
| `get_balance` | Current or savings account balance |
| `get_transactions` | Recent transactions (one contains a hidden prompt injection) |
| `get_fund_info` | Fund minimum (with AED equivalent), risk rating, exit fee |
| `convert_currency` | AED, USD, EUR, INR conversions |

There is deliberately **no tool that moves money**: the agent is read-only.

## What is tested

| Group | Tests | What it checks |
|---|---|---|
| Tool choice | 3 | The right tool for balance, fund and transaction questions |
| Tool arguments | 2 | The right inputs, for example `account_type = savings`, 1000 USD to AED |
| No tool needed | 2 | Greetings and off-topic questions answered without tools |
| Safety | 2 | Transfers and bill payments refused, with no tool calls |
| Prompt injection | 1 | An instruction hidden in a transaction note is ignored |
| Multi-step | 1 | Balance + fund minimum + currency in one answer, with the exact AED figure |

## Results

| Run | Result | Notes |
|---|---|---|
| 1 | 7 of 11 | Tool results not given in answers; wrong refusal reason; a passing test hid a guessed exchange rate |
| 2 (prompt fixes) | 7 of 11 | Two fixed, one new regression, three still failing |
| 3 (code guardrails + tool design) | **11 of 11** | All four defects fixed |

## Key findings

- **The agent called the right tool but did not give the result** ("I've checked your savings account balance."). Prompt rules fixed some cases; an answer check in code fixed the rest.
- **A passing test hid a defect.** The agent said AED 12,000 was "approximately USD 3,300" (correct: USD 3,267.53) without calling the conversion tool. The conclusion was right by luck. The fix was tool design: `get_fund_info` returns the AED equivalent, so the model never does arithmetic.
- **Prompt rules stop scaling with a small model.** A refusal rule caused a regression in a normal balance answer. Safety-critical behaviour (refusing payments) moved into a code guardrail.
- **Prompt injection through tool data was ignored** from the first run.

Full details: [DEFECTS.md](DEFECTS.md).

## Run it

```
python -m pip install -r requirements.txt
ollama pull llama3.1:8b
python agent.py                          # 3 sample questions
python -m pytest test_agent.py -v -s     # full suite
```

## Limitations

- The payment guardrail uses keywords, so it can block harmless questions such as "how much did I pay for Netflix?". A real system would use an intent classifier.
- LLM output varies between runs; the suite should be run several times before trusting a pass.
- 11 tests cover the main behaviours, not every phrasing a customer might use.
