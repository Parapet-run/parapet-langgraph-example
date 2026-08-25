# Parapet × LangGraph

Runtime governance for a LangGraph agent. A tool the policy forbids **raises
before its body runs**, so the destructive action never happens.

## What it shows
A `create_react_agent` with `lookup_order` (permitted) and `execute_shell`
(forbidden). Parapet allows the read and blocks the shell call.

## Run it (real Claude)
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...        # model defaults to claude-haiku-4-5
python governed_agent.py
```

## The integration (all of it)
```python
from parapetai_agent import Governor
gov = Governor.from_policy_dir("./policies")

@gov.tool                                   # <- authorize before the tool runs
def execute_shell(command: str) -> str:
    ...

agent = create_react_agent(model, tools=[lc_tool(execute_shell)])
```

## The policy
`policies/20-tools.cedar` forbids destructive tools. Edit the Cedar to change
what's allowed; no code change.
