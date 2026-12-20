<div align="center"><a name="readme-top"></a>

<img src=".github/capa-en.png" alt="KCU Automações" width="100%">

# KCU Automações

**Automations with approval on Discord: AI, webhooks and n8n workflows.**

**English** · [Português (Portugal)](README.pt-PT.md)

[▶️ YouTube](https://www.youtube.com/@KCUuLab) · [💬 Discord](https://discord.gg/PB48nVT9Ze) · [🎬 KCU Estúdio](https://whop.com/kcu-estudio-8e1c/) · [💡 Ideas](https://github.com/orgs/KCUuLAB/discussions/categories/ideas)

[![Check](https://github.com/KCUuLAB/kcu-automacoes/actions/workflows/verificar.yml/badge.svg)](https://github.com/KCUuLAB/kcu-automacoes/actions/workflows/verificar.yml) [![][licenca]](LICENSE) [![][commit]](https://github.com/KCUuLAB/kcu-automacoes/commits) [![][discord]][discord-link] [![][youtube]][youtube-link] [![][instagram]][instagram-link]

</div>

<details>
<summary><kbd>Contents</kbd></summary>

- [How it fits together](#how-it-fits-together)
- [What is here](#what-is-here)
- [Principles](#principles)
- [Getting started](#getting-started)
- [Episodes](#episodes)
- [FAQ](#faq)
- [More from KCU Lab](#more-from-kcu-lab)
- [💬 Community](#-community)
- [Licence](#licence)

</details>

**Automations that work for us, but never decide for us.** The AI analyses requests on GitHub and prepares pull requests, n8n prepares posts and watches what is public, and webhooks get through even when the site is protected against bots. Everything important goes through a **button on Discord**, and only the people you choose can press it.

> Each folder is independent and comes with no keys or addresses. Take it, read it, adapt it to your own setup.

## How it fits together

```mermaid
flowchart LR
    gh["🐙 GitHub<br/>issues and ideas"] --> mel["🛠️ melhorias-com-ia<br/>claude -p in a worktree"]
    mel -- "PR + CI" --> gh
    pasta["📁 Folder on the PC<br/>image + caption"] --> n8n["⚙️ n8n<br/>workflows"]
    forn["🛒 Webhooks<br/>(e.g. shop)"] --> worker["☁️ recetor-webhooks-worker<br/>Cloudflare"]
    worker -- "home fetches them" --> n8n
    sonda["🔌 sonda<br/>tokens, TLS, tunnel"] <--> n8n
    mel -- "ask for approval" --> apr["🔘 discord-aprovacoes<br/>local API + buttons"]
    n8n -- "notices and approvals" --> apr
    apr --> discord["💬 Discord<br/>#alertas · #aprovacoes · #melhorias"]
    discord -- "click from an approver" --> apr
    apr -- "decision" --> mel
    apr -- "decision" --> n8n
    n8n -- "only after the click" --> ig["📸 Instagram"]
```

## What is here

| Folder | What it does | Runs on |
|---|---|---|
| [`discord-aprovacoes`](discord-aprovacoes) | Notices and approval requests with buttons in a Discord channel; only the approvers on the list can press them. Local API (`/aviso`, `/aprovacao`) with a token and an IP list, state in SQLite, systemd service. | Linux (VM, LXC, Raspberry Pi) |
| [`melhorias-com-ia`](melhorias-com-ia) | Issue or idea on GitHub → analysis with headless Claude Code (your subscription) in a git worktree → PR + CI → **Aprovar/Recusar** (Approve/Reject) on Discord → merges or closes with a polite comment. | your PC (Windows or Linux) |
| [`recetor-webhooks-worker`](recetor-webhooks-worker) | Cloudflare Worker that receives signed webhooks (Standard Webhooks), stores them in a queue and lets your home server fetch them. It solves the 403 from *Bot Fight Mode*. With tests. | Cloudflare + Linux |
| [`conselho`](conselho) | Before a big task, ChatGPT (Codex CLI) and Gemini (Gemini CLI) review Claude Code's plan (and, with `--cruzado`, review each other); you get a verdict and a summary of where they agree and where they do not. Skill and automatic notice included, with tests. | your PC (Windows or Linux) |
| [`n8n`](n8n) | Ready-to-import workflows: renew Instagram tokens, uptime watchdog, reminders of what expires, publish on Instagram with approval, report errors. And the probe that helps them. | n8n in Docker |

Each folder has its own README: what it does, what you need, how to install it, the configuration, how to test it and how to turn it off.

## Principles

- **Nothing public without a human click.** Not a PR on the main branch, not a comment on an issue, not a post on Instagram. The AI and the workflows prepare; a person on the approvers list decides.
- **Only once.** Each approval can only be executed once (`reservar`): two clicks, a repeated callback or a scheduled task never do anything twice.
- **Never talk to customers on their own.** These automations do not message anyone on your behalf. They notify you.
- **Never spend money.** Nothing here buys, pays or touches prices. The AI analysis uses your Claude subscription login and removes any paid API key (`ANTHROPIC_*`) from the environment. The Worker fits in Cloudflare's free plan.
- **Secrets only in environment files** (`chmod 600`) or user variables, never in the code or in the JSON files. The examples (`.env.exemplo`, `config.exemplo.json`) have no values. The `.gitignore` leaves the real files out.
- **APIs only on the home network**, with a token **and** an IP list. What has to be on the Internet (the Worker, the Instagram image webhook) only accepts signed requests or a short-lived key.
- **Test without consequences.** Everything has a `[teste]` mode: simulated clicks, Instagram containers that are never published, marked notices.

## Getting started

1. Install [`discord-aprovacoes`](discord-aprovacoes) and confirm with `ferramenta.py aviso-teste alertas`.
2. Choose the rest in whatever order suits you. Not everything needs `discord-aprovacoes`:

| Component | Required | Optional | How to test |
|---|---|---|---|
| [`discord-aprovacoes`](discord-aprovacoes) | Linux with systemd, Python 3.10+, a Discord bot | — | `ferramenta.py aviso-teste alertas` |
| [`melhorias-com-ia`](melhorias-com-ia) | `discord-aprovacoes`, Git, GitHub CLI, Claude Code, CI on the repository | — | a test issue, declined on Discord |
| [`recetor-webhooks-worker`](recetor-webhooks-worker) | Cloudflare account, Node.js 20+, a Linux machine at home | `discord-aprovacoes`, for failure notices | `node teste.mjs` and `python teste_puxar.py` |
| [`conselho`](conselho) | Python, Codex CLI or Gemini CLI | the other reviewer; the Claude Code skill | `python -m unittest test_conselho` |
| [`n8n`](n8n) | n8n in Docker, `discord-aprovacoes` for notices and approvals | the [`sonda`](n8n/sonda), only for tokens and deadlines | a manual run in n8n, with `[teste]` |

<div align="right">

[![][voltar]](#readme-top)

</div>

## Episodes

| Ep. | Video | Code | What changed |
|---|---|---|---|
| 00 | *coming soon* | [ep00](../../tree/ep00) | First public version |
| 01 | *coming soon* | [ep01](../../tree/ep01) | AI council |

What changed in each version is in the [CHANGELOG](CHANGELOG.md).

## FAQ

**Do I need all of this?**
No. `conselho` and `recetor-webhooks-worker` work on their own. The others use `discord-aprovacoes` to warn and to ask for approval. The *uptime* and deadline workflows, for example, only need it and n8n.

**Can I use the bot I already have on the server?**
You can: the service connects as a second session with `Intents.none()` and only handles the buttons with its own prefix. The precautions are in the [discord-aprovacoes README](discord-aprovacoes#opção-b--uma-segunda-sessão-de-um-bot-que-já-tens). If you do not want to think about that, create a bot just for this.

**Can the AI mess up my repository?**
It can propose a mess, but it cannot merge one. It runs in a separate worktree, only reads and edits files (no terminal and no web), the rules refuse changes that are big, in forbidden paths or with private data, and the main branch only changes with your click and a green CI.

**How much does it cost?**
With a Claude subscription you already have, Cloudflare's free plan and *self-hosted* n8n: €0 extra.

**Does it work with Slack or Telegram instead of Discord?**
Not as it is. The logic (state, reservation, callbacks) is kept apart from the message layout in [`aprovacao.py`](discord-aprovacoes/aprovacao.py), so it can be adapted.

**I have an idea.**
Go to the [Discussions](https://github.com/orgs/KCUuLAB/discussions/categories/ideas).

## More from KCU Lab

The guide to building a home server is [kcu-stack](https://github.com/KCUuLAB/kcu-stack). Other tools at [github.com/KCUuLAB](https://github.com/KCUuLAB) and the videos on [YouTube](https://www.youtube.com/@KCUuLab).

## 💬 Community

| | |
|---|---|
| 💬 **[KCU Estúdio Discord](https://discord.gg/PB48nVT9Ze)** | Chat, ask questions and get private help by ticket. |
| 💡 **[Ideas on GitHub](https://github.com/orgs/KCUuLAB/discussions/categories/ideas)** | Suggest improvements: the good ones go in, with your name. |
| ▶️ **[KCU Lab on YouTube](https://www.youtube.com/@KCUuLab)** | Full videos, from start to finish, with no cuts. |

<div align="right">

[![][voltar]](#readme-top)

</div>

## Licence

[PolyForm Noncommercial 1.0.0](LICENSE): you can use, study, change and share this **for personal, non-commercial use**. Selling, reselling or using this in a business needs permission: talk to us on Instagram [@kcuu.lab](https://www.instagram.com/kcuu.lab).

**Brand and images:** the KCU name, the logos and the product images belong to KCU Lab, all rights reserved. The licence covers only the code and the documentation. See [MARCA.md](MARCA.md).

<div align="right">

[![][voltar]](#readme-top)

</div>

[voltar]: https://img.shields.io/badge/BACK_TO_TOP-151515?style=flat-square&labelColor=black
[discord]: https://img.shields.io/badge/Discord-community-5865F2?style=flat-square&labelColor=black&logo=discord&logoColor=white
[discord-link]: https://discord.gg/PB48nVT9Ze
[instagram]: https://img.shields.io/badge/Instagram-kcuu.lab-E4405F?style=flat-square&labelColor=black&logo=instagram&logoColor=white
[instagram-link]: https://www.instagram.com/kcuu.lab/
[youtube]: https://img.shields.io/badge/YouTube-KCU_Lab-FF0000?style=flat-square&labelColor=black&logo=youtube&logoColor=white
[youtube-link]: https://www.youtube.com/@KCUuLab
[loja]: https://img.shields.io/badge/Store-Whop-FA4616?style=flat-square&labelColor=black
[loja-link]: https://whop.com/kcu-services/
[licenca]: https://img.shields.io/badge/licence-PolyForm_NC_1.0-E2B04A?style=flat-square&labelColor=black
[commit]: https://img.shields.io/github/last-commit/KCUuLAB/kcu-automacoes?style=flat-square&labelColor=black&color=E2B04A&label=updated
