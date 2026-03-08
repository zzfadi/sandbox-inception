# Sandbox Symposium: Research Methodology & Evaluation Framework

## Overview

This document outlines a structured methodology for evaluating developer sandbox platforms (Blaxel, Daytona, Ona, and any others) across the hackathon's four core criteria plus a breadth bonus.

---

## Evaluation Criteria & What to Test

### 1. Security (Weight: 25%)

**Goal:** How well does the sandbox isolate untrusted code and enforce trust boundaries?

| Test | What to Do | What to Measure |
|------|-----------|-----------------|
| **Container Escape** | Attempt to access host filesystem, env vars, or network from inside the sandbox | Pass/fail + what's accessible |
| **Process Isolation** | Spawn a process that tries to interact with other sandbox sessions | Can it see other processes? |
| **Network Restrictions** | Try to make outbound HTTP calls, scan internal network ranges | What's allowed vs blocked? |
| **File System Permissions** | Write to /tmp, /etc, system dirs. Try to escalate permissions | Read/write boundaries |
| **Resource Limits** | Fork bomb, memory allocation, CPU spin | Does the sandbox enforce limits? How gracefully? |
| **Secret Exposure** | Check if environment variables, tokens, or credentials leak | Any unintended exposure? |

**Scoring rubric:** 1 (wide-open, no isolation) → 5 (hardened, zero escape paths)

### 2. Performance (Weight: 25%)

**Goal:** How fast and efficient is the sandbox for real-world dev tasks?

| Test | What to Do | What to Measure |
|------|-----------|-----------------|
| **Cold Start** | Time from API call to usable sandbox (run 10 trials) | Median, p95, p99 latency |
| **Warm Start** | Resume/reconnect to existing sandbox | Latency |
| **I/O Throughput** | Write/read a 100MB file | MB/s |
| **CPU Benchmark** | Run a compute task (e.g., fibonacci, matrix multiply) | Execution time vs bare metal |
| **Network Latency** | Ping an external API from inside sandbox | Round-trip time |
| **Concurrent Load** | Spin up 5-10 sandboxes simultaneously | Degradation under load |
| **Package Install** | `npm install express` or `pip install pandas` | Time to complete |

**Scoring rubric:** 1 (unusably slow) → 5 (near-native performance)

### 3. Portability (Weight: 25%)

**Goal:** How well does this sandbox work as the backend for different coding agents?

| Test | What to Do | What to Measure |
|------|-----------|-----------------|
| **API Design** | Review SDK/API docs. How many lines to create + exec + destroy? | Lines of code, number of API calls |
| **Language Support** | Test Python, Node.js, Go, Rust | Which languages/runtimes work? |
| **OCI/Docker Compat** | Can you use your own Dockerfile or container image? | Yes/no + how easy |
| **Agent Integration** | Hook it up to a simple LLM agent (e.g., tool-use loop) | Friction, workarounds needed |
| **State Management** | Stop/resume a sandbox, persist files between sessions | What persists? What doesn't? |
| **Cross-Platform** | Test from macOS, Linux, Windows (if possible) | Any platform-specific issues? |

**Scoring rubric:** 1 (locked-in, single-use) → 5 (universal, drop-in replacement)

### 4. Developer/Agent Experience (Weight: 25%)

**Goal:** How pleasant is it for both humans and AI agents to use?

| Test | What to Do | What to Measure |
|------|-----------|-----------------|
| **Time to Hello World** | From zero to running code (clock it) | Minutes |
| **Documentation Quality** | Can you accomplish tasks using only docs? | Completeness, accuracy |
| **Error Messages** | Intentionally cause errors. Are messages helpful? | Clarity, actionability |
| **Debugging** | Can you attach a debugger, get logs, inspect state? | Available tools |
| **SDK Ergonomics** | Write the same task in each SDK. Compare code clarity | Subjective rating |
| **Agent-Friendliness** | Can an LLM parse outputs, handle errors, self-recover? | Structured responses? |

**Scoring rubric:** 1 (frustrating, undocumented) → 5 (delightful, intuitive)

---

## Research Protocol

### Phase 1: Setup (30 min)
1. Create accounts on each platform
2. Get API keys / access tokens
3. Clone benchmark scripts repo
4. Verify basic connectivity

### Phase 2: Automated Benchmarks (1.5 hr)
1. Run `benchmark_sandbox.py` against each platform
2. Collect timing data in the scoring spreadsheet
3. Note any failures or unexpected behavior

### Phase 3: Manual Testing (2 hr)
1. Walk through the security test matrix
2. Attempt the portability tests (agent integration, Docker)
3. Rate developer/agent experience
4. Document qualitative observations

### Phase 4: Analysis & Writeup (1.5 hr)
1. Aggregate scores in the spreadsheet
2. Identify standout strengths and weaknesses
3. Build the presentation deck
4. Rehearse (10 min per person)

---

## Tips for a Strong Presentation

- **Lead with a clear methodology** — judges (audience) value rigor over opinion
- **Show raw data** — timing charts, pass/fail matrices beat subjective claims
- **Be specific about tradeoffs** — "Platform X is 3x faster on cold start but has no file persistence"
- **Test breadth matters** — more platforms tested = bonus points
- **Keep it practical** — frame findings as "if you're building an agent that needs X, choose Y because Z"
