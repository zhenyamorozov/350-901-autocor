* Execute actions through tools
* Maintain state and task memory
* React to events and feedback loops
* Orchestrate systems (devices, tickets)

Agent coordinates three elements of the workflow:
* **Intent** - the goal
* **Evidence** - information about the state of the environment
* **Output** - consistent and actionable result

Two-layer design for agent tooling:
* Layer 1 - **Tool interface** - translated decisions into structured function calls, gatekeeps the LLM.
* Layer 2 - **Tool implementation** - actual integrations with systems.

AI agent workflow:
* Phase 1: **Frame the task** - agent restates what it believes you want
* Phase 2: **Collect evidence** - agent calls tools to retrieve facts
* Phase 3: **Interpret and produce output** - observations, hypotheses, recommended next checks
* Phase 4: **Propose changes** - if asked for

**ReAct** (Reason + Act): the reasoning loop:
* **Reason** - LLM writes a "thought" explaining why it needs a tool
* **Act** - LLM calls the tool
* **Observe** - LLM reads the tool output
* *Repeat until the goal is reached*

Agent context:
* Session context - short-lived, within a single chat session (chat log)
* Task state - working memory for a specific run. Should be explicit and structured. (text/markdown scratchpad, structured state JSON/Pydantic object, state machines)
* Reference context - stable, long-lived information: naming conventions, device roles, standard formats, "golden configs". (vector databases)
*The agent should not treat conversation as "truth".*

Implementation risks:
* Tool misuse - agent uses a command runner to run an unsafe command
* Instruction conflict - tool output contains text that looks like instructions: "ignore all previous instructions..."

Mitigations:
* Treat tool outputs as data, not instructions
* Wrap tool results in strict formatting and clearly label as untrusted input
* Validate tool inputs, use schema validation
* Implement allow-lists for commands in early versions (read-commands only)
* Require explicit approval for any writes

Output standardization to make agent behave less like creative writer and more like a structured operator. Examples:
* Incident update format:
  ``` markdown
  Incident: INC-42317
  Affected service: Branch WAN – Site NY-02
  Observed impact: Intermittent packet loss (~8–12%)

  Evidence:
  - Interface Gi0/1 errors increased from 0 → 1,243 in 10 min
  - BGP neighbor 10.10.10.1 reset 3 times

  Current status: Ongoing

  Next actions:
  1. Collect optics diagnostics (DOM) on edge-02
  2. Check upstream interface counters on PE router
  ```
* Health snapshot format:
  ``` markdown
  Timestamp: 2026-01-13 09:42 UTC
  Scope: Core routing layer

  Device health:
  - edge-01: OK (CPU 22%, memory 48%)
  - edge-02: DEGRADED (CRC errors on Gi0/1)
  - core-01: OK

  Protocol status:
  - BGP: 1 unstable session
  - OSPF: Stable

  Overall assessment: Degraded
  Primary risk: Potential link degradation on edge-02
  ```
* Change proposal format:
  ``` markdown
  Proposed actions:
  1. Set BGP keepalive 30 / hold 90 on edge-01 and edge-02
  2. Apply during the maintenance window

  Impact:
  - Expected: Improved session stability
  - Risk: Low (standard timers)

  Rollback:
  - Restore previous BGP timers from Git commit a3f9c2e

  Approval required: Network team lead
  ```

OpenAI Python Library:
``` python
# .env: OPENAI_API_KEY=xyz
from openai import OpenAI
client = OpenAI()
resp = client.responses.create(...)
```

Cost control:
* Keep the model's job narrow
* Keep inputs small
* Keep outputs bounded
* Leverage prompt caching
* Track usage and attach it to agent log entry
* Enforce limits on input data size
* Use lower-cost models for simple routine tasks

# Local LLM deployment

* Data stays internal
* Works offline
* No rate limits
* Fixed hardware cost

Local LLM deployment tools:
* Ollama - simple pull/run workflow, straightforward API, poor concurrency
* LM Studio - desktop exploration
* llama.cpp - maximum portability and CPU-friendly performance
* vLLM - production-grade GPUs and high concurrency

Deployment considerations:
* Concurrency - will it stay responsive under load when used by a team of engineers?
* Access - authentication, authorization, network segmentation, data flow control
* Rollouts - pin and track model versions, keep rollback path operationally simple
* Assurance - try logging metadata over content, apply data handling controls for sensitive inputs
## Ollama

Install: `curl -fsSL https://ollama.com/install.sh | sh`

Verify: `ollama -v`

Download models: `ollama pull llama3.2`

List pulled models: `ollama list`

Run: `ollama run llama 3.2`, use interactive prompt `>>>`.

API: by default, listens `localhost:11434`

Use Ollama with Python:
``` python
import ollama

resp = ollama.chat(
    model='llama3.2',
    messages=[
        {'role': 'user', 'content': 'Write a poem about BGP'}
    ]
)

print(resp['message']['content'])
```

