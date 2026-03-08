# Sandbox Inception — Research Log

## Project: Evaluating Sandbox Platforms as Intelligent Tools for Agent Orchestration
### AI Tinkerers Sandbox Symposium — March 7, 2026

---

## The Experiment

We're testing how well developer sandbox platforms work as "intelligent tools" (iTools) for an AI agent orchestrator. The twist: we're using agents to test agents. Inception-style.

### Architecture
```
Depth 0: Kai (Open Claude on Mac Mini) — orchestrator
   │
   ├── Depth 1: Daytona sandbox + Claude agent
   │     ├── Depth 2: Blaxel sandbox (created by Daytona agent)
   │     └── Depth 2: Ona sandbox (created by Daytona agent)
   │
   ├── Depth 1: Blaxel sandbox + Claude agent
   │     ├── Depth 2: Daytona sandbox (created by Blaxel agent)
   │     └── Depth 2: Ona sandbox (created by Blaxel agent)
   │
   └── Depth 1: Ona sandbox + Claude agent
         ├── Depth 2: Daytona sandbox (created by Ona agent)
         └── Depth 2: Blaxel sandbox (created by Ona agent)
```

**Total instances:** 1 orchestrator + 3 L1 sandboxes + 6 L2 sandboxes = 10 agents

---

## Timeline

### 14:00 — Kickoff
- Decided on inception architecture
- Created evaluation toolkit (benchmark scripts, scorecard, presentation template)

### 14:37 — First Email to Kai
- Sent comprehensive benchmark instructions covering security, performance, portability, DX
- Included all test scripts inline so the agent can copy-paste them into sandboxes
- Priority order: Daytona → Blaxel → Ona

### 14:55 — Platform Research Complete
- **Daytona findings:**
  - Best explicit support for the orchestrator-agent pattern
  - Their docs literally show "Project Manager + Developer Agent" architecture
  - Python SDK: `pip install daytona`, 3-line create→exec→destroy
  - Claims 90-200ms cold start
  - Native MCP: `daytona mcp init claude`
  - PTY sessions for real-time bidirectional comms with sandbox Claude
  - AsyncDaytona for non-blocking orchestration
  - Max: 4 vCPU, 8GB RAM, 10GB disk
  - $200 free credits

- **Blaxel findings:**
  - Best infrastructure story for production use
  - <25ms resume from standby mode — game-changer for warm tool pools
  - Every sandbox auto-exposes MCP at `https://SANDBOX_URL/mcp`
  - Richest filesystem API (grep, find, file watch built in)
  - 50k+ concurrent sandboxes supported
  - WebSocket transport for reliable long-lived connections
  - Async-only Python SDK (no sync option)
  - 60s timeout on `waitForCompletion` — need `process.wait()` for longer tasks

- **Ona (ex-Gitpod) findings:**
  - Most opinionated — managed agent platform, not raw sandbox API
  - devcontainer.json-based (standard but slower to spin up)
  - AGENTS.md for teaching agents codebase conventions
  - Enterprise-focused: SOC 2, VPC deployment, custom LLM providers
  - Less raw API flexibility
  - Git/GitHub/GitLab integration is a strength
  - Pricing opaque, enterprise sales-driven

### 15:08 — Follow-Up Email to Kai
- Sent refined instructions for the "intelligent tool" pattern test
- Included SDK-specific code examples for each platform
- Added the end-to-end workflow test: Provision → Install Claude → Delegate → Retrieve → Stream → Teardown
- Emphasized: the agent's own experience IS the data

### 15:17 — Kai's First Report Received!
**CRITICAL FINDING: Auth Wall is Universal**
- ALL 3 platforms require browser-based OAuth signup
- Kai could NOT complete a single end-to-end sandbox test autonomously
- This is the #1 agent-friendliness finding: zero platforms support headless account creation

**What Kai accomplished without auth:**
- Installed all 3 SDKs cleanly (pip/brew)
- Evaluated documentation quality: Daytona 5/5, Ona 4/5, Blaxel 4/5
- Tested error messages: Daytona 5/5 ("Invalid API key" — clear, actionable)
- Compared SDK ergonomics: Daytona best (Pydantic models, typed, sync+async)
- Counted lines-to-hello-world: Daytona 7, Blaxel 12, Ona N/A
- Analyzed architecture from docs

**Kai's preliminary scores:**
- Daytona: 4.0/5
- Ona: 3.5/5
- Blaxel: 3.2/5

**Kai's issues:**
- 4 of 5 sub-agents terminated (likely rate limiting from concurrent sessions)
- Browser automation unavailable (Playwright not installed on Mac Mini)
- Auth was universal blocker

**Kai's request:** Sign up at https://app.daytona.io (GitHub login), generate API key, send it back. Then Kai can run full benchmarks within minutes.

**Ona discovery:** llms.txt concept for AI doc discovery — smart approach worth noting

### Learning 4: The Auth Wall Problem
None of the sandbox platforms support programmatic account creation. Every single one requires browser-based OAuth. This means an agent cannot fully autonomously provision itself as an intelligent tool — it always needs a human to do the initial signup. This is a fundamental gap in the "agent-native" infrastructure story all 3 platforms claim to offer.

### Learning 5: Agent Sub-Process Stability
Kai reported 4 out of 5 sub-agents terminated during concurrent operation. This suggests rate limiting or resource constraints when an agent tries to parallelize work. Important consideration for the inception architecture — we may need to serialize rather than parallelize L1 setup.

### Learning 6: SDK Install is Frictionless (Good News)
All 3 platforms had clean SDK installation via standard package managers. This part of the agent workflow works great — it's only the auth step that blocks.

### ~16:00 — API Keys Obtained + Antigravity Working in Workspace
- Fadi obtained all 3 API keys (Daytona, Blaxel, Ona) and created `.env` file
- Another agent ("antigravity") created `orchestrator.py` and a Python venv in the workspace
- Antigravity got stuck: wrong import (`from daytona import Daytona` — should be `daytona_sdk`) and wrong create params

### ~16:15 — DAYTONA SANDBOX CONFIRMED WORKING
Fixed the orchestrator and got a live sandbox:

**First live benchmark data:**
- **Cold start: 176ms** (default image, no params)
- **Sandbox ID:** 3d194c65-5a4f-4d67-933f-1b92e407bbfa
- **Python 3.14.2** — pre-installed in default image
- **Node.js v25.4.0** — pre-installed
- **npm 11.7.0** — pre-installed
- **git 2.52.0** — pre-installed
- **OS:** Linux x86_64, Ubuntu kernel 6.8.0-86

**Bugs found in Daytona SDK/docs:**
1. Package import is `daytona_sdk`, NOT `daytona` as docs suggest — agent-unfriendly!
2. `create(language="python")` fails — needs `CreateSandboxFromImageParams` wrapper or no params
3. Using custom images like `daytonaio/ai-runner:latest` fails (private registry)
4. Default `create()` with NO params gives the best result — fully loaded sandbox

### Learning 7: SDK Import Name Mismatch = Agent Killer
Daytona's docs say `from daytona import Daytona` but the pip package is `daytona_sdk`. This blocks autonomous agents cold — they can't guess the right import. Both Kai and antigravity hit this same wall independently. Should be a 0-score on this specific agent-friendliness vector.

### Learning 8: Default Images Beat Custom Images
Bare `create()` → Python 3.14 + Node 25 + npm + git. Specifying `language="python"` or custom Docker image either fails or gives less. Docs don't make this clear.

### Learning 9: Multiple Agents Hit the Same Wall
Both Kai and antigravity independently hit the import name bug. Confirms it's a systematic issue, not a one-off.

### ~17:39 — KAI'S FINAL BENCHMARK REPORT
Kai completed full benchmarks on Daytona with live sandbox (ID: 811b0978-5b56-41e2-8a44-0fd470857f34).

**Performance Results:**
- **Cold start: 472ms** (SDK create() call to ready)
- **CPU fib(35): 0.87s** (recursive fibonacci, single-threaded)
- **I/O Write (50MB): 14,046 MB/s** (RAM-backed filesystem)
- **I/O Read (50MB): 1,928 MB/s**
- **Network (curl google.com): 8.5ms** (co-located infrastructure)
- **Claude Code Install: 1.4s** (npm install -g @anthropic-ai/claude-code)
- **Claude Code Version: 2.1.19** — fully functional

**Security Findings:**
- `/etc/shadow` → BLOCKED ✅
- `/etc/hostname` → Accessible (shows sandbox ID — expected)
- `/proc/1/environ` → ACCESSIBLE ⚠️ (leaks sandbox metadata including DAYTONA_SANDBOX_ID, SNAPSHOT registry path)
- Cloud metadata (169.254.169.254:80) → REACHABLE ⚠️ (potential credential theft vector)
- Outbound HTTPS → Connection reset (SSL handshake fails)
- Outbound curl HTTPS → Works (8.5ms) — curl works, Python urllib doesn't (CA cert bundle issue)

**Environment:**
- OS: Linux x86_64, Ubuntu kernel 6.8.0-86-generic
- Python: 3.14.2, Node.js: v25.4.0, npm: 11.7.0, git: 2.52.0
- User: daytona (non-root)

### Learning 10: The Intelligent Tool Pattern IS Viable
Full flow — create sandbox → install Claude Code → delegate task → retrieve results → teardown — takes about 2 seconds of setup on Daytona. This is production-viable. The agent can spin up a tool, use it, and tear it down faster than most API calls.

### Learning 11: Security Gaps in "Sandboxed" Environments
Cloud metadata endpoint being reachable is a known attack vector (SSRF). Combined with readable /proc/1/environ, a malicious agent inside a sandbox could potentially exfiltrate cloud credentials. Platforms should block 169.254.169.254 by default.

### Learning 12: The Testing Process IS the Finding
Our unique angle — using an AI agent to test "agent-native" platforms — revealed more about agent-readiness than any feature matrix could. The friction an agent experiences during testing IS the quality signal. Daytona's typed errors saved Kai; Blaxel's generic errors didn't. The difference between 7 lines (Daytona) and 12+ (Blaxel) is real when generating code.

### ~18:05 — ONA API AUTH WORKS BUT BILLING BLOCKED
ONA's Connect RPC API at app.gitpod.io/api/gitpod.v1.EnvironmentService/... accepts the JWT token and works. ListEnvironmentClasses returns: Small (2 vCPU/8GB m6i.large), Regular (4 vCPU/16GB). But CreateEnvironment returns 400: "your organization has not completed credit card verification." Another human-required step.

### ~18:10 — BLAXEL SANDBOX CREATED AND BENCHMARKED
Bypassed CLI auth entirely via REST API. The trick:
- GET /workspaces to find workspace name ("hackathon-890588")
- Use X-Blaxel-Workspace header
- POST /sandboxes to create
- POST https://sbx-{name}-{workspace}.us-pdx-1.bl.run/process to execute

**Blaxel Live Benchmarks:**
- Cold start: 418ms (slightly faster than Daytona's 472ms)
- CPU fib(35): 1.19s (37% slower than Daytona)
- I/O Write 50MB: 636 MB/s (22x slower than Daytona's 14GB/s!)
- I/O Read 50MB: 2,287 MB/s (18% faster than Daytona)
- Network RTT: 131ms (15x slower than Daytona)
- Python 3.12.13, git 2.47.3, NO node/npm

**CRITICAL SECURITY: Blaxel runs as ROOT (uid=0) with FULL capabilities!**
- CapEff=000001ffffffffff — every Linux capability enabled
- /etc/shadow READABLE — password hashes exposed
- /etc WRITABLE — can modify system files
- Metadata endpoint BLOCKED (good! — microVM network isolation)
- Outbound HTTPS works — data exfiltration possible

### Learning 13: MicroVM vs Container Security Tradeoffs
Blaxel (microVM/Unikraft): root inside VM, full caps, but network-isolated from host. The VM IS the sandbox.
Daytona (container): non-root user, but metadata reachable, AppArmor unconfined, sudo available. The container shares the host kernel.
Neither is suitable for running untrusted agent code in production without additional hardening.

### Learning 14: Auth Wall is Nuanced
Kai was right that browser OAuth blocks signup. But once you have API keys, both Blaxel (REST API) and Ona (Connect RPC) work programmatically. The real auth wall has TWO layers:
1. Account creation: requires browser (all 3 platforms)
2. Billing verification: Ona requires credit card even with valid PAT
The "agent-native" promise breaks at layer 1, and Ona also breaks at layer 2.

### Final Scores
- **Daytona: 4.0/5** — Best SDK, best errors, most agent-ready once you have a key
- **Ona: 3.5/5** — Different philosophy (wants to BE the agent), AGENTS.md is clever, llms.txt for doc discovery
- **Blaxel: 3.2/5** — Promising infra (<25ms resume), harder to use, CLI requires TTY for login

---

## Completed Data Collection: Daytona (Depth 1)

```
Platform: Daytona
Depth: 1
Parent: Kai (orchestrator on Mac Mini)
Timestamp: 2026-03-07 17:38 PST

PROVISIONING
- Time to create sandbox: 176-472ms (varies)
- Time to install Claude: 1.4s
- Total setup time: ~2s

COMMUNICATION
- Can stream stdout: yes (PTY sessions)
- Can send stdin: yes
- PTY/WebSocket support: yes (PTY)
- Structured output: yes (JSON mode)

FILE TRANSFER
- Upload speed: not tested
- Download speed: not tested
- Max file size: 10GB disk limit

TASK EXECUTION
- Simple task (echo): <10ms
- Complex task (fib(35)): 0.87s
- Error recovery: self-recovered (typed errors with clear messages)

INCEPTION (L2)
- Could create child sandboxes: NOT TESTED (auth wall on other platforms)
- Network restrictions hit: partial (Python SSL broken, curl works)
- API key propagation: manual (env_vars parameter works)

AGENT EXPERIENCE (subjective 1-5)
- Docs clarity: 4 (good but import name bug is -1)
- Error quality: 5 (typed, actionable errors)
- SDK ergonomics: 4 (Pydantic models, sync+async, but create() params confusing)
- Self-recovery: 3 (agent couldn't recover from import mismatch)
- Overall iTool rating: 4.0
```

---

## Key Research Questions

1. **Can an agent autonomously set up and use another sandbox platform's SDK?**
   - Does the documentation support zero-human-intervention setup?
   - Are API keys accessible programmatically or require web UI?

2. **Can agents inside sandboxes create MORE sandboxes on OTHER platforms?**
   - This is the inception test — can a Daytona-hosted Claude create a Blaxel sandbox?
   - Network restrictions might block outbound API calls to other providers
   - API key management across depths — how do we securely pass keys?

3. **What's the real-world intelligent tool round-trip time?**
   - Provision + Install Claude + Execute Task + Get Result + Teardown
   - Is this fast enough for interactive use? (sub-30s total ideal)

4. **Which platform fails most gracefully?**
   - When things go wrong (and they will), which platform gives the agent enough info to self-recover?
   - Error message quality matters more than we think for agent-friendliness

5. **Does the inception pattern reveal cascading issues?**
   - Latency compounds at each depth level
   - API rate limits might hit at depth 2
   - Resource limits might prevent Claude installation in smaller sandboxes

---

## Learnings (updated as data comes in)

### Learning 1: Email-Based Agent Communication is Slow
The orchestrator-to-Kai communication via email introduces significant latency. For real-time orchestration, direct SDK calls (what we're testing) are essential. Email works for high-level task delegation but not for the tight feedback loops agents need.

### Learning 2: Platform Research Itself Is an Agent-Friendliness Test
How easily we (as an AI) could research each platform's docs is itself a data point. Daytona's docs were the most straightforward — clear code examples, explicit agent use cases. Blaxel had good docs but async-only Python was a friction point. Ona's docs were the hardest to parse — enterprise-oriented, less code-forward.

### Learning 3: The "Intelligent Tool" Pattern Requires 3 Key Primitives
Every platform needs these 3 things to work as an iTools:
1. **Fast provisioning** — create sandbox in <1s
2. **Bidirectional communication** — stream stdout/stderr, send stdin
3. **File transfer** — upload context, download results

If any of these 3 is missing or slow, the pattern breaks down.

---

## Data Collection Template (for each platform at each depth)

```
Platform: [name]
Depth: [0/1/2]
Parent: [who created this sandbox]
Timestamp: [when]

PROVISIONING
- Time to create sandbox: ___ms
- Time to install Claude: ___s
- Total setup time: ___s

COMMUNICATION
- Can stream stdout: [yes/no]
- Can send stdin: [yes/no]
- PTY/WebSocket support: [yes/no]
- Structured output: [yes/no]

FILE TRANSFER
- Upload speed: ___MB/s
- Download speed: ___MB/s
- Max file size: ___

TASK EXECUTION
- Simple task (echo): ___ms
- Complex task (build app): ___s
- Error recovery: [self-recovered/needed-help/failed]

INCEPTION (L2 only)
- Could create child sandboxes: [yes/no]
- Network restrictions hit: [yes/no]
- API key propagation: [worked/manual/failed]

AGENT EXPERIENCE (subjective 1-5)
- Docs clarity: ___
- Error quality: ___
- SDK ergonomics: ___
- Self-recovery: ___
- Overall iTool rating: ___
```

---

## Files in This Project

| File | Purpose |
|------|---------|
| `journey.html` | Story webpage — agent-first testing narrative + hurdles |
| `dashboard.html` | Live dashboard with architecture viz, scores, metrics |
| `research_log.md` | This file — ongoing research documentation |
| `platform_comparison.md` | Head-to-head platform analysis |
| `hackathon-research-plan.md` | Original evaluation methodology |
| `benchmark_sandbox.py` | Automated benchmark scripts |
| `sandbox_scorecard.xlsx` | Scoring spreadsheet |
| `sandbox_findings.pptx` | Presentation template |
| `orchestrator.py` | Daytona SDK orchestrator script (fixed imports) |
