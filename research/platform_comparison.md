# Sandbox Platform Comparison: Agent-as-Intelligent-Tool Pattern

## The Vision

An orchestrator Claude (running on your Mac Mini via Open Claude) controls multiple sandboxes as "intelligent tools." Each sandbox has its own Claude instance running inside it. The orchestrator doesn't execute code directly — it delegates tasks to sandbox-Claudes and collects results. Think of it as a distributed agent mesh, not a monolithic sub-agent hierarchy.

```
┌─────────────────────────────────────┐
│  ORCHESTRATOR (Mac Mini)            │
│  Open Claude / Claude Code          │
│                                     │
│  ┌───────┐  ┌───────┐  ┌───────┐  │
│  │Tool 1 │  │Tool 2 │  │Tool 3 │  │
│  └───┬───┘  └───┬───┘  └───┬───┘  │
└──────┼──────────┼──────────┼───────┘
       │          │          │
  ┌────▼────┐ ┌──▼──────┐ ┌▼────────┐
  │ Sandbox │ │ Sandbox  │ │ Sandbox  │
  │ Daytona │ │ Blaxel   │ │ Ona      │
  │ +Claude │ │ +Claude  │ │ +Claude  │
  └─────────┘ └──────────┘ └──────────┘
```

---

## Head-to-Head Comparison

### Quick Summary

| Feature | Daytona | Blaxel | Ona (ex-Gitpod) |
|---------|---------|--------|------------------|
| **Primary Focus** | Agent-native infra | Persistent sandbox platform | AI software engineer agents |
| **SDKs** | Python, TS, Ruby, Go | Python, TS, Go | Go, JS (via Gitpod SDK) |
| **Cold Start** | ~90-200ms claimed | <25ms resume from standby | Unknown (devcontainer-based) |
| **MCP Support** | Native (CLI integration) | Native (every sandbox exposes MCP) | Optional MCP extension |
| **Sandbox Model** | Ephemeral or persistent | Persistent w/ standby mode | Fresh per-agent, ephemeral |
| **Max Resources** | 4 vCPU, 8GB RAM, 10GB disk | 2-32GB RAM, auto CPU | Enterprise configurable |
| **Pricing** | $200 free credits | $200 free credits | Enterprise-focused |
| **Agent Pattern** | Explicit multi-agent support | Co-located agent+sandbox | Built-in agent execution |
| **File I/O** | Full (upload/download/search) | Full (read/write/grep/find/watch) | Via devcontainer |
| **Streaming** | PTY sessions, async logs | WebSocket, process logs | Via automations API |
| **Docker Support** | Custom images supported | Custom Dockerfiles | devcontainer.json native |

---

## Platform Deep Dives

### 1. DAYTONA — Best for DIY Agent Orchestration

**Why it fits the "intelligent tool" pattern:**
Daytona is the most explicitly designed for the exact pattern you want. Their docs literally show a "Project Manager + Developer Agent" architecture where a local agent orchestrates sandbox agents.

**How to implement the pattern:**
```python
from daytona import Daytona

daytona = Daytona()

# Create 3 sandboxes as "intelligent tools"
sandbox_a = daytona.create(language="python")
sandbox_b = daytona.create(language="typescript")
sandbox_c = daytona.create(language="python")

# Install Claude Code in each
for sb in [sandbox_a, sandbox_b, sandbox_c]:
    sb.process.exec("npm install -g @anthropic-ai/claude-code")

# Delegate a task to sandbox A
result = sandbox_a.process.exec(
    "claude --output-format json 'Build a REST API for user management'"
)

# Stream output from sandbox B in real-time
pty = sandbox_b.process.create_pty_session(
    on_data=lambda chunk: print(f"[Sandbox B]: {chunk}")
)
```

**Strengths:**
- Cleanest API for create → exec → destroy (3 lines)
- PTY sessions for real-time bidirectional communication with sandbox Claude
- Async SDK available (AsyncDaytona)
- MCP server means Claude Code can directly orchestrate sandboxes
- 90ms sandbox creation = near-instant tool provisioning
- $200 free credits to start

**Weaknesses:**
- Max 4 vCPU / 8GB RAM per sandbox
- Resource limits might constrain heavy workloads
- Newer platform, less battle-tested at scale

**Agent-friendliness prediction:** 8/10 — Most agent-ready out of the box.

---

### 2. BLAXEL — Best for Persistent, Cost-Efficient Agent Pools

**Why it fits the "intelligent tool" pattern:**
Blaxel's killer feature is standby mode — sandboxes suspend to near-zero cost but resume in <25ms. This means you can maintain a pool of Claude-loaded sandboxes always ready to go, paying almost nothing when idle.

**How to implement the pattern:**
```python
from blaxel.core import SandboxInstance

# Create persistent tool sandboxes (they'll standby when idle)
tool_a = await SandboxInstance.create_if_not_exists({
    "name": "tool-python",
    "image": "blaxel/base-image:latest",
    "memory": 4096,
})

# Every sandbox auto-exposes MCP
mcp_url = f"https://{tool_a.base_url}/mcp"

# Execute task
proc = await tool_a.process.exec({
    "name": "run-task",
    "command": "claude 'Analyze this codebase and find bugs'",
    "wait_for_completion": True,
    "timeout": 60000
})
print(proc.logs.stdout)
```

**Strengths:**
- <25ms resume = instant tool availability
- Every sandbox has built-in MCP server (no setup needed)
- Standby mode = keep 10 tools ready, pay near-zero when idle
- Richest file system API (grep, find, watch built in)
- WebSocket transport for reliable long-lived connections
- 50,000+ concurrent sandboxes supported
- Co-located agent+sandbox architecture = minimal latency

**Weaknesses:**
- Process exec has 60-second timeout with `waitForCompletion`
- Need `process.wait()` pattern for longer tasks
- Async-only Python SDK (no sync option)
- Less explicit multi-agent documentation than Daytona

**Agent-friendliness prediction:** 9/10 — Best infrastructure, slightly more setup.

---

### 3. ONA (ex-Gitpod) — Best for Enterprise & Git-Centric Workflows

**Why it fits the "intelligent tool" pattern:**
Ona is the most opinionated — it's specifically built for "AI software engineer agents" that work with Git repos. Each agent gets a full cloud environment with your tools, network access, and permissions. The catch: it's more of a managed agent platform than a raw sandbox API.

**How to implement the pattern:**
```yaml
# AGENTS.md in your repo — teaches Ona agents your conventions
## Project Architecture
- Backend: Python FastAPI in /api
- Frontend: React in /web
- Tests: pytest for backend, jest for frontend

## Commands
- Build: `make build`
- Test: `make test`
- Deploy: `make deploy-staging`
```

Ona agents are configured declaratively via devcontainer.json + automations.yml rather than imperative API calls.

**Strengths:**
- Enterprise-grade (SOC 2, VPC deployment, custom LLM providers)
- devcontainer.json = standard, portable configuration
- Built-in Git/GitHub/GitLab integration
- Fresh, isolated environment per agent (strongest security model)
- AGENTS.md for teaching agents your codebase conventions
- Custom LLM provider support (Anthropic, Vertex, Bedrock)

**Weaknesses:**
- Less raw API flexibility — more "platform" than "tool"
- Enterprise-focused pricing (less transparent)
- devcontainer startup is slower than Daytona/Blaxel
- Less documentation on programmatic sandbox control
- More oriented toward "autonomous agent" than "controlled tool"

**Agent-friendliness prediction:** 6/10 for raw tool use, 8/10 for managed agent workflows.

---

## Recommendation for Your Use Case

### For the "Intelligent Tool" pattern (orchestrator Claude → sandbox Claudes):

**1st Choice: Daytona** — Start here. It's the most explicit about the orchestrator-agent pattern, has the cleanest API, and their docs literally show the exact architecture you want. Create sandbox → install Claude → communicate → destroy. Done.

**2nd Choice: Blaxel** — Use for production. The standby mode is a game-changer for cost. Keep 5 Claude-loaded sandboxes on standby, resume any of them in 25ms when the orchestrator needs a tool. Built-in MCP per sandbox is chef's kiss.

**3rd Choice: Ona** — Use if you want managed agent execution tied to Git repos. Less flexible as a raw "intelligent tool" but stronger if your agents need to do actual software engineering (PRs, tests, deployments).

### The Dream Architecture:
```
Orchestrator Claude (Mac Mini)
├── Daytona sandbox (quick tasks, code execution)
├── Blaxel sandbox pool (persistent tools, always warm)
└── Ona agent (complex Git-based software engineering)
```

You don't have to pick just one — the orchestrator can use each platform for what it's best at.
