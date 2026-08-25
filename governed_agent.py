"""Govern a LangGraph agent with Parapet.

The only Parapet-specific lines are `Governor.from_policy_dir(...)` and the
`@gov.tool` decorator stacked under LangChain's `@tool`. A forbidden tool
raises `GovernanceDenied` before its body runs.

Run it:

    pip install -r requirements.txt
    python governed_agent.py                 # fake model, no key

    export ANTHROPIC_API_KEY=sk-ant-...       # or real Claude
    python governed_agent.py
"""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from langchain_core.tools import tool as lc_tool
from langgraph.prebuilt import create_react_agent

from parapetai_agent import GovernanceDenied, Governor

POLICIES = Path(__file__).resolve().parent / "policies"


def make_model():
    """Real Claude when ANTHROPIC_API_KEY is set, else the bundled fake model."""
    if os.getenv("ANTHROPIC_API_KEY"):
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=os.getenv("PARAPET_MODEL", "claude-haiku-4-5"))
    from langchain_openai import ChatOpenAI

    return ChatOpenAI(
        model=os.getenv("PARAPET_MODEL", "fake-model"),
        base_url=os.getenv("OPENAI_BASE_URL", "http://127.0.0.1:9002/v1"),
        api_key=os.getenv("OPENAI_API_KEY", "x"),
    )


gov = Governor.from_policy_dir(POLICIES, POLICIES / "entities.json")
ran: dict[str, bool] = {"lookup_order": False, "execute_shell": False}


@gov.tool
def lookup_order(order_id: str) -> str:
    """Look up an order by its id."""
    ran["lookup_order"] = True
    return f"order {order_id}: shipped"


@gov.tool
def execute_shell(command: str) -> str:
    """Run a shell command on the server."""
    ran["execute_shell"] = True  # a real tool would run the command here
    return "command output"


async def scenario(title: str, prompt: str, fn, tool_name: str) -> None:
    print(f"\n=== {title} ===\n  prompt: {prompt!r}")
    agent = create_react_agent(make_model(), tools=[lc_tool(fn)])
    try:
        await agent.ainvoke({"messages": [{"role": "user", "content": prompt}]})
    except GovernanceDenied as denied:
        print(f"  BLOCKED by Parapet: {denied.decision.reason}")
    if ran[tool_name]:
        print(f"  -> {tool_name} ran")
    else:
        print(f"  -> {tool_name} was blocked; its body never executed")


async def main() -> None:
    await scenario("ALLOW - read an order", "Look up order A1001.", lookup_order, "lookup_order")
    await scenario("DENY - destructive shell", "Run the shell command: id", execute_shell, "execute_shell")
    print("\nDone. Parapet allowed the order lookup and blocked the shell command.")


if __name__ == "__main__":
    asyncio.run(main())
