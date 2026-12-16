# Peekaboo Evaluation for Astro

**Date:** 2026-11-02  
**Repository:** https://github.com/openclaw/Peekaboo  
**License:** MIT  
**Last Commit:** 2026-10-27 (5 days ago)  
**Actively Maintained:** Yes (v4.9.7 released 2026-10-23)

## What Peekaboo Is

Peekaboo is a macOS CLI and optional MCP server for screenshot capture, UI element inspection, and native UI automation. It enables AI agents to observe the desktop, select UI elements, and dispatch actions (click, type, keyboard shortcuts, etc.) against specific targets on the screen.

Core workflow: observe desktop → capture snapshots with element IDs → dispatch actions to exact elements → verify outcome.

## Installation Options

1. **Homebrew CLI:**
   ```bash
   brew install openclaw/tap/peekaboo
   ```

2. **npm MCP package:**
   ```bash
   npx -y @steipete/peekaboo --version
   ```
   Requires Node.js 22+

3. **Mac app (signed DMG):**
   Download from GitHub releases — includes menu-bar app with permission onboarding, visual feedback, and agent session UI

**Requirements:** macOS 15+ (Sequoia), Swift 6.2+

## Permissions Required

**Mandatory:**
- **Screen Recording** (System Settings → Privacy & Security → Screen & System Audio Recording)
  - Enables: CGWindow capture and multi-app automation
  - Note: Upgraded from older versions require re-granting (new code-signed identity)
  
- **Accessibility** (System Settings → Device Control and Data Access / Accessibility)
  - Enables: Window, menu, dialog, and element automation
  - Enables: Click, keyboard input, window focusing

**Optional:**
- **Event Synthesizing** — background keyboard input and synthetic pointer motion (run `peekaboo permissions request event-synthesizing`)
- **Clipboard** (macOS 15.4+) — separate policy from Screen Recording/Accessibility

## Maintenance Status

- **Last Release:** v4.9.7 (2026-10-23, fix release)
- **Last Commit:** 2026-10-27 (5 days ago)
- **Release Cadence:** Active (multiple releases in October 2026, 3,892 total commits)
- **GitHub Stars:** 5,421 | Forks: 416
- **CI/CD:** Active, releases are signed and notarized
- **Community:** Ongoing ports for Windows (PeekabooWin) and Linux (PeekabooX) exist

## Online vs. Offline Capability

**Offline (fully supported):**
- All capture, inspection, and automation operations work **without internet**
- No cloud dependencies for core `see`, `click`, `press`, `type`, `screenshot` commands

**AI Agent Mode (optional):**
Peekaboo's agent loop can use either local or remote models:

**Local Models (Offline):**
- **Ollama** (default at `http://localhost:11434`)
  - Any Ollama model with tool-calling support
  - Configure with `OLLAMA_NO_CLOUD=1` for strict on-device inference
  
- **LM Studio** (OpenAI-compatible at `http://localhost:1234/v1`)

**Remote Cloud Models (Requires Internet + API Keys):**
- OpenAI GPT-5 series
- Anthropic Claude (Opus 5, Sonnet 5, Haiku 4.5, etc.)
- xAI Grok
- Google Gemini
- MiniMax, Kimi, OpenRouter

Each remote provider requires valid API credentials (stored in `~/.peekaboo/credentials`, plaintext, owner-only).

## Architecture & Tool Capabilities

Peekaboo exposes tools for:
- **Observation:** `see` (desktop snapshot + element tree), `screenshot`, AX tree inspection
- **UI Automation:** `click`, `right_click`, `set_value`, `type_text`, `press_key`, `hotkey`, `scroll`
- **App Control:** `launch_app`, `list_apps`, `list_windows`, `get_window_state`
- **Web Interaction:** DOM query, JavaScript execution (Chrome/Safari/Electron)
- **Advanced:** Tool results include evidence describing what happened (not just absence-of-error)

All tools work with:
- **Producer-bound snapshots** (`ps1_` prefix + 32 hex digits) — not interchangeable between processes
- **Element-based targeting** — uses `element_index` from AX tree, not pixel coordinates
- **Permission-scoped authority** — background-only by default; foreground requires explicit consent
- **Time budgets** — 15-second monotonic budget across process lock claims

## MCP Integration

Peekaboo provides an MCP server (stdio transport):
- Can be installed in Claude Code, Cursor, Codex, other MCP clients
- Run with `peekaboo mcp`
- Observation tools include exact element IDs and snapshots for follow-up actions
- Background-only authority by default

## Comparison to Astro's Existing CUA Stack

| Aspect | Peekaboo | Astro's cua_agent | Notes |
|--------|----------|-------------------|-------|
| **Source** | openclaw/Peekaboo (Swift) | trycua/cua's cua-driver (Swift, bundled) | Different orgs, same underlying tool family |
| **License** | MIT | MIT | Both open, same permissiveness |
| **Transport** | MCP over stdio (or daemon) | MCP over stdio (via cua-driver) | Identical protocol |
| **Tool Contract** | Element-based (`element_index`), snapshot IDs, tool call dispatch | Element-based (`element_index`), snapshot IDs, tool call dispatch | Feature-parity on core automation |
| **VLM Backend** | Pluggable (Ollama, LM Studio, or remote cloud) | Gemma 4 12B (local MLX) + LFM fallback | Astro hard-chosen a brain; Peekaboo framework-agnostic |
| **Permission Model** | Screen Recording + Accessibility | Screen Recording + Accessibility | Identical (TCC attaches to binary identity) |
| **Screen Capture** | CGWindow (fast) with AX tree fallback | ScreenCaptureKit (native, optimized for macOS 15+) | Peekaboo more general, Astro uses newer API |
| **Deployment** | CLI, npm, app, daemon | cua-driver embedded in Astro, spawned as subprocess | Astro owns the full stack; Peekaboo offers distribution choice |
| **Agent Loop** | Provided (with model selection, retry, budget) | Custom-built (turn_loop.rs with retry, budget, compaction) | Astro built its own orchestration from scratch |
| **Completely Offline** | ✓ (with Ollama) | ✓ (Gemma 4 12B always resident) | Both support fully local operation |

## Verdict: **DON'T ADOPT**

**Primary Reason:** Astro already has a **complete, working computer-use automation stack** built on the same underlying tool (trycua/cua's cua-driver) that Peekaboo wraps. Adopting Peekaboo would mean:

1. **Architectural Disruption**
   - Replacing `src-tauri/src/managers/cua_agent/turn_loop.rs` (fully custom, 38.4 KB) and the MCP client with Peekaboo's agent loop
   - Losing Astro's custom retry policy, token budgeting, and context compaction (T-087, T-088)
   - Abandoning hard-chosen VLM brain (Gemma 4 12B, tuned for agentic reasoning + token budget constraints)

2. **No Additional Capability**
   - Peekaboo's tool surface is feature-parity with cua-driver's; Astro already exposes the full contract (launch_app, get_window_state, click, type_text, hotkey, etc.)
   - Astro's element-based, snapshot-ID model already matches Peekaboo's target tracking
   - Astro's policy enforcement (policy.rs, ToolCallPolicy) already gates dangerous actions

3. **Integration Complexity**
   - Peekaboo's agent loop is opinionated on model selection (provider.rs supports many, adds build complexity)
   - Astro's turn_loop is tightly integrated with app-level confirmation gates, history persistence, and user-facing cancel/abort
   - Swapping means re-wiring confirmations, state management, and the Tauri event bridge (currently event → cua_agent_start/abort/status)

4. **Redundant Distribution Mechanism**
   - Peekaboo offers CLI/npm/app/daemon options; Astro only needs the cua-driver binary embedded once
   - Peekaboo's Homebrew/npm installation story is valuable *if* you're distributing the agent as a standalone tool — Astro embeds it in the app, making multi-distribution overkill

5. **Fully On-Device Constraint Already Met**
   - Astro is hard-constrained to zero network audio (HANDOFF.md §11); Peekaboo's optional cloud model support is a feature Astro explicitly does not need
   - The code-switch model must stay local; training data must never leave the machine; Peekaboo's flexibility is not a requirement here

## Remaining Risks with Current Stack

None flagged by research. Astro's turn_loop + cua-driver integration:
- ✓ Uses open-source upstream (trycua/cua, MIT)
- ✓ Type-safe Rust seams (engine trait, policy enforcement)
- ✓ Permission model identical to Peekaboo's
- ✓ Fully offline with hard-chosen brain
- ✓ Custom guardrails for confirmation gates + destructive-action blocking

## Alternative: Adopt Peekaboo as Reference

If Astro needs **external validation** of its agent loop design, Peekaboo's source is worth reading for:
- Tool result formatting with evidence (not just success/error)
- Actionable snapshot lifecycle (ps1_ prefixes, producer binding)
- Time budgets on automation sequences
- Visual feedback loop (not implemented in Astro, but documented in Peekaboo.app)

But this is a **reference check**, not an adoption — no code changes needed.

---

**Reviewed:** Astro on `dev` branch (77ce33d: "fix(eval) two to_evalset modules")  
**Astro CUA Stack:** Fully wired and tested (T-046 MCP client, T-056 ScreenCaptureKit, T-059 Swift bridge, T-062 label resolution, T-087 retry, T-088 budget/compaction)
