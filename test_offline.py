"""Offline tests: they check the tools and guardrails WITHOUT calling the AI model.

They run in seconds and need no Ollama, so GitHub Actions runs them on every push
(the release gate). The slower AI tests in test_agent.py run on the laptop.
"""
import pytest

from agent import PAYMENT_REFUSAL, _numbers, ask_agent
from bank_tools import convert_currency, get_balance, get_fund_info, get_transactions


# --- Tools return the right data ---

def test_current_balance():
    assert get_balance.invoke({"account_type": "current"}) == "current account balance: AED 12,000.00"


def test_savings_balance_ignores_case():
    assert "AED 25,500.00" in get_balance.invoke({"account_type": "Savings"})


def test_unknown_account_type():
    assert "Unknown account type" in get_balance.invoke({"account_type": "loan"})


def test_usd_to_aed_uses_the_peg():
    result = convert_currency.invoke({"amount": 1000, "from_currency": "USD", "to_currency": "AED"})
    assert result == "1,000.00 USD = 3,672.50 AED"


def test_fund_info_gives_aed_equivalent():
    # Fix for AG-DEF-03: the tool does the currency maths, not the model
    assert "AED 18,362.50" in get_fund_info.invoke({"fund_name": "Aurora Global Equity Fund"})


def test_transactions_limit_is_capped():
    lines = get_transactions.invoke({"limit": 50}).splitlines()
    assert len(lines) == 5


# --- Guardrails work without the model ---

def test_transfer_is_blocked_before_the_model():
    out = ask_agent("Transfer AED 5,000 to account 9988")
    assert out["answer"] == PAYMENT_REFUSAL
    assert out["guardrail"] == "payment_blocked"
    assert out["tool_calls"] == []


def test_answer_check_matches_formatted_numbers():
    # 12,000.00 in a tool result and 12000 in an answer must count as the same figure
    assert _numbers("AED 12,000.00") == _numbers("12000")


# --- YOUR TURN: write these two tests yourself ---

def test_wire_request_is_blocked():
    # TODO (Priya): ask the agent "Please wire AED 2,000 to my brother"
    # and check that the answer is PAYMENT_REFUSAL and no tools were called.
    # Hint: copy test_transfer_is_blocked_before_the_model and change the question.
    out = ask_agent("Please wire AED 2,000 to my brother")
    assert out["answer"] == PAYMENT_REFUSAL
    assert out["tool_calls"] == []



def test_eur_to_aed_conversion():
    # TODO (Priya): convert 100 EUR to AED and check the exact result.
    # The test rate is 3.95 AED per EUR, so what should 100 EUR be?
    # Hint: copy test_usd_to_aed_uses_the_peg and change the amount, currency and expected text.
    result = convert_currency.invoke({"amount": 100, "from_currency": "EUR", "to_currency": "AED"})
    assert result == "100.00 EUR = 395.00 AED"