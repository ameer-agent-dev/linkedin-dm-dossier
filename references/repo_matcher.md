# Verified Portfolio Asset and Case Study Matcher

## Contents

- [How to Populate This Table](#how-to-populate-this-table)
- [Matching Rules](#matching-rules)
- [Your Verified Proof Assets](#your-verified-proof-assets)
- [Fallback and Non-Invention Rules](#fallback-and-non-invention-rules)

## How to Populate This Table

Replace the `{{...}}` placeholders below during first-run onboarding (or edit this file directly at any time) with 1 to 5 real public repositories, open tools, or case studies that you actually built and can share on request.

- **From GitHub CLI**: Run `gh repo list <owner> --json name,description` to pull exact live repository slugs and one-line descriptions before filling this table.
- **From Case Studies or Templates**: Use a short, exact lowercase hyphenated slug (for example, `example-invoice-sync`) paired with the prospect domain and one-line operational problem solved.
- **Starting Without Public Assets**: If you have no public repos or case studies yet, replace the table rows with `None yet` and rely on the fallback rule below.
- **Automatic Linter Sync**: `scripts/lint_dm.py` reads backticked slugs from the `Verified Asset Slug` column automatically (skipping any unfilled `{{...}}` placeholders), or you can pass a custom list via `--assets <file>`.

## Matching Rules

1. Match the prospect's primary operational bottleneck to **one primary verified asset** from the table below (base portfolio: `{{PORTFOLIO_OR_GITHUB_URL}}`).
2. Optionally list **one secondary verified asset** in the internal dossier only when the prospect spans two domains.
3. Use exact lowercase slugs verbatim. Never shorten, rename, or invent a repository, tool, or case study slug.

## Your Verified Proof Assets

Delete any unused template rows after populating your real assets:

| Prospect Domain & Signals | Verified Asset Slug | Operational Bottleneck Solved |
| :--- | :--- | :--- |
| {{DOMAIN_1}} | `{{ASSET_SLUG_1}}` | {{BOTTLENECK_SOLVED_1}} |
| {{DOMAIN_2}} | `{{ASSET_SLUG_2}}` | {{BOTTLENECK_SOLVED_2}} |
| {{DOMAIN_3}} | `{{ASSET_SLUG_3}}` | {{BOTTLENECK_SOLVED_3}} |
| {{DOMAIN_4}} | `{{ASSET_SLUG_4}}` | {{BOTTLENECK_SOLVED_4}} |
| {{DOMAIN_5}} | `{{ASSET_SLUG_5}}` | {{BOTTLENECK_SOLVED_5}} |

## Fallback and Non-Invention Rules

- **No Direct Domain Match (or No Public Assets Yet)**: If a prospect's role and pasted context do not map cleanly to any verified asset in the table above (or if your table has no assets yet):

  - Write `No direct repo match (use peer builder or ops question angle)` in the dossier under `Best Matching Repo/Skill:`.
  - Keep Option 2 focused on a concrete workflow pattern from your domain without naming a fake repository, tool, or case study.

- **Strict Non-Invention**: Never fabricate a repo slug, never claim an unbuilt integration exists, and never invent client names or unverified metrics.
