---
title: "llmusage"
summary: "One local view of token usage and cost across AI coding tools."
date: "Apr 17 2026"
tags:
- open-source
- rust
- cli
- llm
- ai
- developer-tools
- developer tools
- sqlite
- tokens
draft: false
repoUrl: https://github.com/openrijal/llmusage
---

**llmusage** is a command-line tool that answers a simple question: *how much is my AI habit actually costing me?*

Every AI coding tool — Claude Code, Cursor, Codex, Gemini CLI — stores usage data in its own silo. llmusage pulls from all of them, deduplicates into a local SQLite database, and gives you a unified view of your token usage and spend.

## Seven days, two commands

If you already have llmusage installed, sync your records and ask for the last seven days.

```bash
llmusage sync
llmusage summary --days 7
```

![The sync command reports records for Claude Code, Codex, OpenCode and Cursor even while Ollama is offline.](../../blog/introducing-llmusage/llmusage_sync.png)

## What the screenshot tells you

Ollama wasn’t running during this sync. I still got usage records from the other tools. For a report that you run on a laptop, partial results with a clear error are useful.

## Key Features

- **One command sync** — `llmusage sync` auto-detects local tools and pulls usage data
- **Unified reporting** — `summary`, `daily`, `weekly`, `monthly` breakdowns by provider/model
- **Multiple sources** — Claude Code, Codex, Cursor, OpenCode, Gemini CLI, Anthropic API, OpenAI API, Ollama
- **Zero dependencies** — single static binary, no runtime needed
- **Privacy-first** — everything stays local in SQLite, nothing phones home
- **Export anywhere** — CSV and JSON output for dashboards or spreadsheets

## Install

Choose one way to install llmusage. The install script works without a Rust toolchain.

```bash
curl -LsSf https://raw.githubusercontent.com/openrijal/llmusage/main/install.sh | sh
```

With Homebrew on macOS

```bash
brew install openrijal/tap/llmusage
```

With Cargo

```bash
cargo install llmusage
```

Built in Rust for single-binary distribution and fast parsing of months of session logs. MIT licensed.
