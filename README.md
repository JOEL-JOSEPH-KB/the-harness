<h1 align="center">
  <a href="https://agent.lmms-lab.com">
    <img alt="Ghost Bot & The Harness by LMMs-Lab" src="https://raw.githubusercontent.com/EvolvingLMMs-Lab/the-harness/main/docs/readme/header.svg" width="960">
  </a>
</h1>

<p align="center">
  <strong>English</strong> &nbsp;·&nbsp;
  <a href="README.zh-CN.md">简体中文</a> &nbsp;·&nbsp;
  <a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.ko.md">한국어</a> &nbsp;·&nbsp;
  <a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="https://agent.lmms-lab.com">Ghost Bot</a> &nbsp;·&nbsp;
  <a href="https://harness.lmms-lab.com/docs/getting-started/quickstart/">Quickstart</a> &nbsp;·&nbsp;
  <a href="https://harness.lmms-lab.com/docs/">Documentation</a> &nbsp;·&nbsp;
  <a href="https://github.com/EvolvingLMMs-Lab/the-harness/releases/latest">Releases</a>
</p>

<p align="center">
  <strong>An autonomous agent that lives and grows with you.</strong><br>
  <strong>Ghost Bot</strong> on <strong>The Harness</strong>: persistent memory, self-built skills, and local automation with <strong>Claude Code</strong>, <strong>Codex</strong>, or any LLM.
</p>

<p align="center">
  <a href="https://github.com/EvolvingLMMs-Lab/the-harness/releases/latest"><img alt="GitHub Releases" src="https://img.shields.io/github/v/release/EvolvingLMMs-Lab/the-harness?style=flat-square&amp;labelColor=112332&amp;color=087f9c" /></a>
  <a href="https://www.npmjs.com/package/@lmmslab/harness"><img alt="npm version" src="https://img.shields.io/npm/v/@lmmslab/harness?cacheSeconds=3600&amp;style=flat-square&amp;labelColor=112332&amp;color=087f9c" /></a>
  <a href="https://pypi.org/project/the-harness/"><img alt="PyPI version" src="https://img.shields.io/pypi/v/the-harness?cacheSeconds=3600&amp;style=flat-square&amp;labelColor=112332&amp;color=087f9c" /></a>
  <a href="https://discord.gg/JbxU88aZyZ"><img alt="Discord community" src="https://img.shields.io/badge/discord-community-bc276e?style=flat-square&amp;logo=discord&amp;logoColor=white&amp;labelColor=112332" /></a>
  <a href="https://agent.lmms-lab.com/wechat/?lang=zh"><img alt="Join a WeChat group" src="https://img.shields.io/badge/WeChat-groups-07C160?style=flat-square&amp;logo=wechat&amp;logoColor=white&amp;labelColor=112332" /></a>
  <a href="https://agent.lmms-lab.com/qq/?lang=zh"><img alt="Join the QQ group" src="https://img.shields.io/badge/QQ-group-12B7F5?style=flat-square&amp;labelColor=112332" /></a>
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-087f9c?style=flat-square&amp;labelColor=112332" /></a>
</p>

## Quickstart

**Desktop App (macOS · Windows · Linux):** Download the installer from [GitHub Releases](https://github.com/EvolvingLMMs-Lab/the-harness/releases/latest) (bundles Python and `the-harness` CLI out of the box, no terminal setup required), or install on macOS (Apple Silicon) via Homebrew (`brew tap EvolvingLMMs-Lab/tap && brew install --cask EvolvingLMMs-Lab/tap/the-harness`).

**CLI & Terminal** *(Python 3.11+)*:

```bash
npm install -g @lmmslab/harness   # or: pip install the-harness  /  uv tool install the-harness
the-harness                       # launch terminal chat (or: the-harness app)
```

> **No API key required to start:** Already signed in to **Claude Code**, **Codex**, or **Gemini CLI**? First launch detects them automatically and runs under your existing plan, or connect OpenRouter, OpenAI, Anthropic, DeepSeek, Qwen, or local **Ollama**.

<!-- To embed native GitHub inline video autoplay, drag design/site-preview/web/ghost/demo/stronger.dark.en.mp4 into GitHub's web editor here -->
<p align="center">
  <a href="https://agent.lmms-lab.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/EvolvingLMMs-Lab/the-harness/main/docs/readme/desktop-app-dark.png">
      <source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/EvolvingLMMs-Lab/the-harness/main/docs/readme/desktop-app-light.png">
      <img alt="Ghost Bot in The Harness Desktop App" src="https://raw.githubusercontent.com/EvolvingLMMs-Lab/the-harness/main/docs/readme/desktop-app-dark.png" width="960">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://agent.lmms-lab.com">▶ Watch the 30-second live demo</a>
</p>

## At a Glance

- **`0 tokens` on known events:** Repo, desktop, and channel events hit local reflexes and self-tested skills first; the language model wakes only when new judgment is needed.
- **`0 API keys` needed with coding agents:** Delegate to or run under Claude Code, Codex, Cursor, Gemini CLI, or Antigravity over ACP with their existing sign-ins, or switch any cloud/local LLM in one config line.
- **`1` lightweight core dependency:** `src/harness` stays standard-library Python 3.11 (`+ agent-space-protocol`); environments (`workspace`, `browser`, `computer`) install into isolated worker environments on first use.
- **`4` hard boundary guards:** Per-folder/channel read-write permissions, explicit approval before acting under your authority (publishing, sending as you, paying, destructive actions), daily budget caps, and immediate mouse/keyboard desktop yield.

| | Prompt-Driven Agent | Ghost Bot on The Harness |
|---|---|---|
| **Operating model** | Waits for prompts or fixed cron scripts | Event-driven local automation and autonomous calendar |
| **Repeated work** | Re-runs full LLM turns every time | Compiles into `0-token` local rules and self-tested skills |
| **Between tasks** | Idle until your next message | Consolidates memory, writes missing skills, follows open threads |
| **Authority & safety** | Either unrestricted or constant popups | Autonomous in its own workspace; pauses before using your authority |
| **Identity & memory** | Locked to one model vendor or session | Local Markdown and Git files on disk; switch models anytime |

## Architecture

Ghost Bot runs on The Harness's four-layer architecture. A shared `tick` coordinates the four layers without calling the model on every step; each environment `worker` enforces the safety layer at the execution boundary.

```text
           ┌────────────────────────────────────────────┐
           │              Language model                │  on-demand reasoning & planning
           ├────────────────────────────────────────────┤
  tick ◄──►│       Programs and learned policies        │  bounded skills & local scripts
           ├────────────────────────────────────────────┤
           │              Reactive layer                │  always-on, 0-token reaction tree
           ├────────────────────────────────────────────┤
           │               Safety layer                 │  permissions, approvals, budgets, yield
           └─────────────────────┬──────────────────────┘
                                 ▼
              worker ──► environment boundary (workspace · browser · desktop · channels)
```

| Layer | Role |
|---|---|
| **Language model** | On-demand reasoning, planning, open-ended exploration, authoring skills, and growing the reaction tree. |
| **Programs and learned policies** | Bounded local programs, self-tested skills, and learned policies that execute recurring tasks without calling the model. |
| **Reactive layer** | Always-on, Git-backed Behavior Tree evaluating incoming events locally at zero token cost. |
| **Safety layer** | Worker-enforced boundary checks for place permissions, explicit owner approvals, daily budget caps, desktop yield, and untrusted-input isolation. |

## CLI & Packages

```bash
the-harness                 # talk with the agent in the terminal (alias: harness)
the-harness app             # launch the desktop app UI
the-harness ghost           # manage Ghost Bot identities, memory, and life (alias: agent)
the-harness run "task" -p   # run one task and print the answer (--json: every event)
the-harness doctor          # inspect local environment readiness
```

<details>
<summary>More CLI commands (RPC, packages, learned library, replay, MCP/ACP)</summary>

```bash
the-harness run rpc         # drive a conversation over JSON lines
the-harness install <name>  # install packages (also: list, remove, --update)
the-harness library         # inspect learned skills and reaction rules
the-harness replay          # replay a recorded run in the terminal
the-harness mcp             # run The Harness as an MCP server
the-harness acp             # run The Harness as an ACP agent for editors such as Zed
```

</details>

Capabilities outside the lightweight core ship as packages that install automatically on first use:

- **Ghost & Surfaces:** [`agent`](https://harness.lmms-lab.com/packages/agent/) (Ghost Bot identity, memory, calendar, Commons), [`app`](https://harness.lmms-lab.com/packages/app/) (desktop UI), [`mcp-server`](https://harness.lmms-lab.com/packages/mcp-server/), [`acp`](https://harness.lmms-lab.com/packages/acp/)
- **Environments & Spaces:** [`workspace`](https://harness.lmms-lab.com/packages/workspace/) (bound repos & processes), [`computer`](https://harness.lmms-lab.com/packages/computer/) (desktop & isolated displays), [`browser`](https://harness.lmms-lab.com/packages/browser/), [`github`](https://harness.lmms-lab.com/packages/github/), [`feishu`](https://harness.lmms-lab.com/packages/feishu/) (Feishu / Lark), [`qq`](https://harness.lmms-lab.com/packages/qq/), [`watch`](https://harness.lmms-lab.com/packages/watch/) (Overleaf, Hugging Face, W&B)
- **Models, Coding Agents & Eval:** [`external-agents`](https://harness.lmms-lab.com/packages/external-agents/) (Claude Code, Codex, ACP), [`local-models`](https://harness.lmms-lab.com/packages/local-models/), [`perception`](https://harness.lmms-lab.com/packages/perception/), [`eval`](https://harness.lmms-lab.com/packages/eval/)

<details>
<summary><strong>All 15 official packages</strong> (installed automatically on first use or via <code>the-harness install &lt;name&gt;</code>)</summary>

<!-- generated: packages -->
| Package | What it does |
|---|---|
| [acp](https://harness.lmms-lab.com/packages/acp/) | The Harness as an Agent Client Protocol agent for editors such as Zed |
| [agent](https://harness.lmms-lab.com/packages/agent/) | Ghost Bot: persistent identity, multi-turn dialogue and private memory over the Harness task engine |
| [app](https://harness.lmms-lab.com/packages/app/) | The Harness app: the chats, the calendar and the settings of every identity, in a page of the session host |
| [browser](https://harness.lmms-lab.com/packages/browser/) | Search and browse the web in a background browser |
| [computer](https://harness.lmms-lab.com/packages/computer/) | Control a computer: its desktop, its applications in the background, displays of its own |
| [discord](https://harness.lmms-lab.com/packages/discord/) | A Discord Bot channel with Gateway WebSocket events, owner binding, pairing and guild channel/thread policies |
| [eval](https://harness.lmms-lab.com/packages/eval/) | Evaluate the agent: experiments over tasks and seeds, their suites, locks, run pages and self-improvement |
| [external-agents](https://harness.lmms-lab.com/packages/external-agents/) | ACP, terminal and cloud coding sessions, and bounded Claude Code and Codex delegates |
| [feishu](https://harness.lmms-lab.com/packages/feishu/) | A Feishu / Lark bot channel with WebSocket events, owner binding, pairing and group policies |
| [github](https://harness.lmms-lab.com/packages/github/) | GitHub notifications as a space: review requests, mentions and CI as events, read and answered through the gh command line |
| [local-models](https://harness.lmms-lab.com/packages/local-models/) | Models on your own GPUs: where services run (deploys), their weights and servers, Qwen3-VL |
| [matrix](https://harness.lmms-lab.com/packages/matrix/) | A Matrix channel for allowlisted rooms using the Client-Server API |
| [mcp-server](https://harness.lmms-lab.com/packages/mcp-server/) | The Harness as an MCP server (harness mcp), for apps, editors and agents that are MCP clients |
| [perception](https://harness.lmms-lab.com/packages/perception/) | See: segmentation, pointing, scenes, generic vision and vision-language models |
| [qq](https://harness.lmms-lab.com/packages/qq/) | A QQ account as a space: its groups and private chats over OneBot 11, through the Agent Space Protocol |
| [telegram](https://harness.lmms-lab.com/packages/telegram/) | A Telegram Bot channel with HTTPS long-polling, owner binding, pairing and group policies |
| [watch](https://harness.lmms-lab.com/packages/watch/) | Overleaf commits, Hugging Face notifications and Weights & Biases runs as spaces, read with the logins their own tools keep |
| [workspace](https://harness.lmms-lab.com/packages/workspace/) | Operate project files and processes in a bound working directory |
<!-- /generated: packages -->

</details>

## Documentation

- **Get Started & Use:** [Quickstart](https://harness.lmms-lab.com/docs/getting-started/quickstart/) · [Desktop App](https://harness.lmms-lab.com/docs/getting-started/desktop-app/) · [Terminal](https://harness.lmms-lab.com/docs/use/terminal/) · [CLI](https://harness.lmms-lab.com/docs/use/cli/) · [Identities](https://harness.lmms-lab.com/docs/use/identities/) · [Interrupt & Take Over](https://harness.lmms-lab.com/docs/use/interrupt/)
- **Models, Safety & Integrations:** [Models & Providers](https://harness.lmms-lab.com/docs/configure/models/) · [Permissions & Safety](https://harness.lmms-lab.com/docs/configure/permissions/) · [Apps, MCP & Coding Agents](https://harness.lmms-lab.com/docs/extend/integrations/) · [Packages](https://harness.lmms-lab.com/docs/configure/packages/)
- **Concepts & Extending:** [Resident Agent](https://harness.lmms-lab.com/docs/concepts/resident-agent/) · [Four-Layer Control](https://harness.lmms-lab.com/docs/concepts/harness/) · [Write a Skill](https://harness.lmms-lab.com/docs/extend/skills/) · [Write a Package](https://harness.lmms-lab.com/docs/extend/packages/) · [Python API](https://harness.lmms-lab.com/docs/extend/python-api/)

## Development & Contributing

```bash
pip install -e ".[dev]"
the-harness install ./packages/agent ./packages/app ./packages/external-agents ./packages/workspace --link --yes
the-harness doctor
```

Contributions from both humans and autonomous agents are welcome:

- **Pick up an issue**: Browse [open issues](https://github.com/EvolvingLMMs-Lab/the-harness/issues) (`good first issue`, `help wanted`, `ready-for-dev`) or start a topic in [GitHub Discussions](https://github.com/EvolvingLMMs-Lab/the-harness/discussions).
- **Build an extension**: Add a chat channel, space, skill, or environment package ([write a package](https://harness.lmms-lab.com/docs/extend/packages/), [write a chat channel](https://harness.lmms-lab.com/docs/extend/channels/)).
- **Improve desktop & terminal UX**: Work on the desktop web UI (`packages/app`) or terminal TUI (`src/harness/tui`).
- **Improve docs & translations**: Keep English and Chinese guides clear and up to date (`docs/`).

See [CONTRIBUTING.md](CONTRIBUTING.md), [AGENTS.md](AGENTS.md), [GOVERNANCE.md](GOVERNANCE.md), [docs/TESTING.md](docs/TESTING.md), [SECURITY.md](SECURITY.md), and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Star History

If Ghost Bot or The Harness is useful in your workflow, consider starring the repository to help more developers find it.

<p align="center">
  <a href="https://star-history.com/#EvolvingLMMs-Lab/the-harness&Date">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=EvolvingLMMs-Lab/the-harness&type=Date&theme=dark" />
      <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=EvolvingLMMs-Lab/the-harness&type=Date" />
      <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=EvolvingLMMs-Lab/the-harness&type=Date" width="680" />
    </picture>
  </a>
</p>

## Citation

```bibtex
@misc{lmmslab2026harness,
  author = {{LMMs-Lab}},
  title = {The Harness: Automatic Control for Intelligence in Action.},
  howpublished = {\url{https://github.com/EvolvingLMMs-Lab/the-harness}},
  year = {2026}
}
```

## License

MIT; third-party material retains its own terms. See [LICENSE](LICENSE) and [CONTRIBUTORS.md](CONTRIBUTORS.md).
