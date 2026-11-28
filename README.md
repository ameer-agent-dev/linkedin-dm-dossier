# linkedin-dm-dossier

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Standard-agentskills.io-06B6D4.svg)](https://agentskills.io)
[![Python 3 stdlib](https://img.shields.io/badge/Python-3%20stdlib-3776AB.svg)](scripts/lint_dm.py)
[![skills.sh](https://img.shields.io/badge/skills.sh-linkedin--dm--dossier-111827.svg)](https://skills.sh/ameer-agent-dev/linkedin-dm-dossier/linkedin-dm-dossier)

An open, account-safe, human-in-the-loop [Agent Skill](https://agentskills.io) (`v2.0.0`) that builds a **30-second ICP lead dossier** and **3 zero-spam warm LinkedIn DM drafts under 45 words** across Claude Code, Codex, Gemini CLI, OpenCode, and other [skills.sh](https://skills.sh) clients.

## Why This Skill Exists

Outbound DM prompts regularly drift over 50 words, drop unsolicited links in the first message, open with spammy templates (`"Hope you are doing well"`), or invent fake repo slugs. `linkedin-dm-dossier` keeps LinkedIn outreach strictly manual (no login scraping or auto-sending) and checks ICP score arithmetic, the 44-word hard ceiling, sentence counts, anti-spam rules, and proof-of-reading overlap via `scripts/lint_dm.py`.

## One-Command Install

```bash
npx skills add ameer-agent-dev/linkedin-dm-dossier
```

Manual install paths (copy the repository folder into your client's skills directory):

- **Claude Code**: `~/.claude/skills/linkedin-dm-dossier`
- **Codex**: `~/.codex/skills/linkedin-dm-dossier`
- **Gemini CLI**: `~/.gemini/skills/linkedin-dm-dossier`
- **OpenCode**: `~/.config/opencode/skills/linkedin-dm-dossier`

## 30-Second First-Run Onboarding (Works for Any Niche)

This skill ships with zero hardcoded personal data. On your first run, if `references/user_profile.md` or `references/repo_matcher.md` still contains `{{...}}` placeholders, your agent asks 3 quick questions once and saves your answers locally:

1. What is your role and who is your ideal B2B client/prospect (ICP)?
2. What is your public portfolio or GitHub URL, plus 1 to 5 real repos/case studies (slug + 1-line problem solved) to match prospects against (or reply `"none yet"`)?
3. Any extra spam openers or phrases you want banned (or reply `"use defaults"`)?

## Trigger Phrases & When Not to Use

**Trigger phrases:**

- `"Use linkedin-dm-dossier"`
- `"Build a lead dossier and 3 warm DMs for this commenter"`
- `"Match this prospect to my best repo or case study and draft a DM"`

**When Not to Use:**

- Do not use for writing public LinkedIn posts or commenting on feed posts.
- Do not use for automating LinkedIn login scraping or auto-sending messages.

## What's Inside

```text
linkedin-dm-dossier/
├── SKILL.md
├── LICENSE
├── .gitignore
├── README.md
├── references/
│   ├── icp_rubric.md
│   ├── repo_matcher.md
│   └── user_profile.md
└── scripts/
    └── lint_dm.py
```

Verified CLI usage (`python3 scripts/lint_dm.py --help`):

```bash
# Show all supported flags
python3 scripts/lint_dm.py --help

# Validate dossier + 3 DM drafts against pasted prospect source text
python3 scripts/lint_dm.py --file draft_output.txt --source pasted_prospect.txt

# Validate against a custom asset list or allow links when prospect asked for one
python3 scripts/lint_dm.py --file draft_output.txt --source pasted_prospect.txt --assets assets.json --allow-links --json
```

Supported flags verified from `--help`: `--file`, `--source`, `--assets`, `--allow-links`, and `--json`.

## Synthetic Walkthrough

*Synthetic example (invented prospect and slug for format illustration):*

**Input:**

```text
Maya Lin | Head of Finance Operations at Northstar Logistics
Comment: "Every Friday afternoon my team still spends 6 hours matching vendor PDF invoices against POs and receiving logs before we can approve payouts."
```

**Validated Output Excerpt:**

```text
30-SECOND LEAD DOSSIER (INTERNAL):
Role & Company: Head of Finance Operations at Northstar Logistics
Likely Manual Ops Bottleneck: Weekly 6-hour manual 3-way reconciliation of vendor PDF invoices against purchase orders and receiving logs before payout approval.
Best Matching Repo/Skill: example-invoice-sync (https://github.com/example-builder/example-invoice-sync)
ICP Breakdown: 2+2+2+2+1
ICP Fit Score: 9/10 (High-Priority Warm Outreach)

3 COPY-PASTE WARM DM OPTIONS:

Option 1 (Peer Builder Note)
Saw your comment on Friday invoice reconciliation taking six hours across vendor PDFs and POs. Manual 3-way matching breaks fast once supplier formats drift. Built a self-hosted n8n pipeline for that exact bottleneck.
```

## Part of the Open-Source LinkedIn Agent Skills Suite

| # | Skill | Role in Workflow | Install |
| :--- | :--- | :--- | :--- |
| 1 | [linkedin-niche-radar](https://github.com/ameer-agent-dev/linkedin-niche-radar) | 48-hour niche research & 3-style hook mining | `npx skills add ameer-agent-dev/linkedin-niche-radar` |
| 2 | [linkedin-post-engine](https://github.com/ameer-agent-dev/linkedin-post-engine) | Humanized posts, First Comments & C2PA-free visuals | `npx skills add ameer-agent-dev/linkedin-post-engine` |
| 3 | [linkedin-comment-engine](https://github.com/ameer-agent-dev/linkedin-comment-engine) | 6 proof-of-reading comments routed by post type | `npx skills add ameer-agent-dev/linkedin-comment-engine` |
| 4 | [linkedin-visual-studio](https://github.com/ameer-agent-dev/linkedin-visual-studio) | Deterministic PDF carousels & vector/metric cards | `npx skills add ameer-agent-dev/linkedin-visual-studio` |
| 5 | [linkedin-github-storyteller](https://github.com/ameer-agent-dev/linkedin-github-storyteller) | Commit-verified build-in-public LinkedIn posts | `npx skills add ameer-agent-dev/linkedin-github-storyteller` |
| 6 | [linkedin-dm-dossier](https://github.com/ameer-agent-dev/linkedin-dm-dossier) | 30-second ICP lead dossier & 3 warm DMs under 45 words | `npx skills add ameer-agent-dev/linkedin-dm-dossier` |
| 7 | [linkedin-analytics-loop](https://github.com/ameer-agent-dev/linkedin-analytics-loop) | Dwell-time/save analytics & git-apply voice patches | `npx skills add ameer-agent-dev/linkedin-analytics-loop` |

## Maintainer & License

Built and open-sourced by [Ameer Hamza](https://github.com/ameer-agent-dev) (AI Automation and Agentic AI Builder) under the [MIT License](LICENSE).
