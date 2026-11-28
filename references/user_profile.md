# User Profile and Outreach Defaults

## Contents

- [First-Run Setup Instructions](#first-run-setup-instructions)
- [Builder Profile](#builder-profile)
- [Custom Anti-Spam Bans](#custom-anti-spam-bans)

## First-Run Setup Instructions

On the first run of `linkedin-dm-dossier`, if any `{{...}}` placeholder remains in this file or in `references/repo_matcher.md`, ask the user the 3 onboarding questions in one short message, stop until they reply, and save their answers here so they are never asked again.

## Builder Profile

- **Role & Core Offer**: {{USER_ROLE_AND_OFFER}}
- **Ideal Client Profile (ICP)**: {{IDEAL_CLIENT_PROFILE}}
- **Public Portfolio or GitHub URL**: {{PORTFOLIO_OR_GITHUB_URL}}

## Custom Anti-Spam Bans

Add any extra openers, buzzwords, or phrases you want banned beyond the built-in defaults in `scripts/lint_dm.py` (or write `None (use defaults)` after onboarding):

- **Extra Banned Phrases**: {{EXTRA_BANNED_PHRASES}}
