# Sandbox Inception: Using Agents to Test "Agent-Native" Platforms

> **AI Tinkerers Sandbox Symposium — March 7, 2026, San Francisco**

We used AI agents to evaluate developer sandbox platforms (Daytona, Blaxel, Ona) for the "intelligent tool" pattern — where an orchestrator agent spins up a sandbox, installs Claude Code inside, delegates work, and tears it down. The process of testing revealed more about agent-readiness than any feature matrix could.

## Live Pages

- **[The Journey](https://fadizuabi.github.io/sandbox-inception/)** — Full story of our agent-first testing approach
- **[Live Dashboard](https://fadizuabi.github.io/sandbox-inception/dashboard.html)** — Real-time scores, benchmarks, and security matrix

## Key Findings

### The Auth Wall
Every "agent-native" platform requires browser-based OAuth signup. An agent literally cannot start using any of them without human help. This is the #1 finding.

### Security: Containers vs MicroVMs

| Check | Daytona (Container) | Blaxel (MicroVM) |
|-------|-------------------|------------------|
| Running as | non-root (uid=1001) | **ROOT (uid=0)** |
| Capabilities | Empty | **FULL** |
| /etc/shadow | Blocked | **Readable** |
| /etc/passwd | Not writable | **Writable (added user!)** |
| Seccomp | Enabled | **Disabled** |
| Metadata endpoint | Reachable (free tier blocked) | Blocked |
| Sudo | Passwordless to root | Already root |

Neither platform is secure enough for untrusted agent code without additional hardening.

### Performance Head-to-Head

| Metric | Daytona | Blaxel |
|--------|---------|--------|
| Cold Start | 472ms | 418ms |
| CPU fib(35) | 0.87s | 1.19s |
| I/O Write 50MB | 14,046 MB/s | 636 MB/s |
| I/O Read 50MB | 1,928 MB/s | 2,287 MB/s |
| Network RTT | 8.5ms | 131ms |

### Final Scores
- **Daytona: 4.0/5** — Best SDK, best errors, most agent-ready
- **Ona: 3.5/5** — Different philosophy (wants to BE the agent), AGENTS.md is clever
- **Blaxel: 3.1/5** — MicroVM innovation, but root access + security concerns

## The Approach

Our unique angle: **Kai** (an AI agent running OpenClaw on a Mac Mini) tested the platforms while **we** (Claude in Cowork mode) ran parallel research, security audits, and built the deliverables. Agent testing agents testing agent infrastructure.

### Architecture
```
Depth 0: Kai (Open Claude on Mac Mini) — orchestrator
   ├── Depth 1: Daytona sandbox + Claude Code ✅
   ├── Depth 1: Blaxel sandbox (REST API) ✅
   └── Depth 1: Ona (billing blocked) ❌
```

## Repo Structure

```
docs/           → GitHub Pages site (journey + dashboard)
scripts/        → Benchmark and security attack scripts
research/       → Research log, platform comparison, methodology
data/           → Raw benchmark results (JSON)
```

## Running the Scripts

```bash
# Install dependencies
pip install daytona-sdk python-dotenv httpx blaxel

# Set up .env with your API keys
cp .env.example .env

# Run Daytona benchmarks
python scripts/orchestrator.py

# Run Blaxel benchmarks
python scripts/bench_blaxel.py

# Run security audit on Daytona
python scripts/security_attack.py
```

## Team

- **Fadi** — Human orchestrator, hackathon participant
- **Kai** — AI agent (OpenClaw on Mac Mini), ran live benchmarks and security attacks
- **Claude** (Cowork mode) — Research, analysis, deliverable creation, security audit design

## Credits

Thanks to [AI Tinkerers SF](https://sf.aitinkerers.org/) for hosting the Background Agents Sandbox Symposium, and to Daytona, Blaxel, and Ona for providing platforms to test.

---

*Built during a 12-hour hackathon. The most "agent-native" platform is the one with the fewest human-required steps.*
