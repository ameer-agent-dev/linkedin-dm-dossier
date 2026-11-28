#!/usr/bin/env python3
"""Deterministic linter for linkedin-dm-dossier warm DM drafts (Public Edition v2.0.0).

Validates the required 30-SECOND LEAD DOSSIER (INTERNAL) block (all 5 fields,
ICP Breakdown sum/range, and exact ICP Fit Score tier mapping), raw copy-paste
hygiene, word count (< 45 words), sentence count (2 to 3 sentences),
unsolicited raw URL bans, raw HTML entity bans, anti-spam opener, invented
rapport, and AI-tell bans, robotic sign-off bans, unified lowercase tool and
company names (with sentence-initial Make exemption), uppercase AI, zero prose
dashes (including U+2015 and U+2212), zero Markdown formatting, verified asset
slug validation (loaded from --assets or ../references/repo_matcher.md), and
optional --source proof-of-reading overlap checks.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

MAX_WORDS_EXCLUSIVE = 45
MIN_WORDS = 8
MIN_SENTENCES = 2
MAX_SENTENCES = 3

FALLBACK_REPO_PHRASE = "No direct repo match (use peer builder or ops question angle)"

DEFAULT_ASSETS_PATH = Path(__file__).resolve().parent.parent / "references" / "repo_matcher.md"

VERIFIED_ASSETS: set[str] = set()

REPO_LIKE_SLUG_RE = re.compile(
    r"^(?:n8n-.+|.+-(?:auditor|compiler|distiller|updater|verifier|monitor|"
    r"gatekeeper|triage|sync|tracker|engine|automation|matcher|bot|skill|"
    r"workflow|pipeline))$",
    re.IGNORECASE,
)

VALID_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$", re.IGNORECASE)
PLACEHOLDER_RE = re.compile(r"\{\{[^}]*\}\}")
MD_TABLE_SEP_RE = re.compile(r"^\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?$")

SOURCE_STOPWORDS = {
    "across",
    "against",
    "almost",
    "already",
    "always",
    "another",
    "around",
    "because",
    "before",
    "behind",
    "between",
    "beyond",
    "cannot",
    "comment",
    "comments",
    "company",
    "during",
    "either",
    "enough",
    "everyone",
    "everything",
    "fixture",
    "however",
    "inside",
    "instead",
    "invented",
    "little",
    "matter",
    "myself",
    "neither",
    "nothing",
    "others",
    "outside",
    "people",
    "please",
    "profile",
    "prospect",
    "really",
    "should",
    "simple",
    "someone",
    "something",
    "synthetic",
    "thanks",
    "theirs",
    "things",
    "thinking",
    "though",
    "through",
    "together",
    "toward",
    "towards",
    "unless",
    "whereas",
    "whether",
    "within",
    "without",
    "yourself",
}

BANNED_SPAM_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("great post", re.compile(r"\bgreat\s+posts?\b", re.IGNORECASE)),
    ("i saw your company is growing", re.compile(r"\bsaw\s+your\s+company\s+is\s+growing\b", re.IGNORECASE)),
    ("hope you are doing well", re.compile(r"\bhope\s+you(?:'re|\s+are)\s+doing\s+well\b", re.IGNORECASE)),
    ("hope this finds you well", re.compile(r"\bhope\s+this\s+finds\s+you\s+well\b", re.IGNORECASE)),
    ("pick your brain", re.compile(r"\bpick(?:ing)?\s+your\s+brain\b", re.IGNORECASE)),
    ("quick question", re.compile(r"\bquick\s+questions?\b", re.IGNORECASE)),
    ("just reaching out", re.compile(r"\bjust\s+reach(?:ed|ing)?\s+out\b", re.IGNORECASE)),
    ("i noticed your profile", re.compile(r"\bnotic(?:ed|ing)\s+your\s+profile\b", re.IGNORECASE)),
    ("pitch deck", re.compile(r"\bpitch\s+decks?\b", re.IGNORECASE)),
    ("hop/jump on a quick call", re.compile(r"\b(?:hop|jump)(?:ping)?\s+on\s+a\s+quick\s+call\b", re.IGNORECASE)),
    ("touch base", re.compile(r"\btouch(?:ed|ing)?\s+base\b", re.IGNORECASE)),
    ("circle back", re.compile(r"\bcircl(?:e|ed|ing)\s+back\b", re.IGNORECASE)),
    ("synergy", re.compile(r"\bsynerg(?:y|ies|istic)\b", re.IGNORECASE)),
    ("leverage", re.compile(r"\bleverag(?:e|ed|ing)\b", re.IGNORECASE)),
    ("delve", re.compile(r"\bdelv(?:e|ed|ing)\b", re.IGNORECASE)),
    ("game changer", re.compile(r"\bgame[\s-]changers?\b", re.IGNORECASE)),
    ("transformative", re.compile(r"\btransformativ(?:e|ely)\b", re.IGNORECASE)),
    # Invented-rapport spam bans
    ("hit close to home", re.compile(r"\bhit(?:s|ting)?\s+close\s+to\s+home\b", re.IGNORECASE)),
    ("been there", re.compile(r"\bbeen\s+there\b", re.IGNORECASE)),
    ("invented rapport habit (always ...ing)", re.compile(r"\balways\s+\w+ing\b", re.IGNORECASE)),
    # S2 AI-tell parity patterns
    ("landscape", re.compile(r"\blandscapes?\b", re.IGNORECASE)),
    ("crucial", re.compile(r"\bcrucial(?:ly)?\b", re.IGNORECASE)),
    ("whereas", re.compile(r"\bwhereas\b", re.IGNORECASE)),
    ("it is worth noting", re.compile(r"\bit(?:'s|\s+is)\s+worth\s+noting\b", re.IGNORECASE)),
    ("as someone who", re.compile(r"\bas\s+someone\s+who\b", re.IGNORECASE)),
    ("i am excited to share", re.compile(r"\bi(?:'m|\s+am)\s+excited\s+to\s+share\b", re.IGNORECASE)),
    ("let's dive in", re.compile(r"\blet(?:'s|\s+us)\s+dive\s+in\b", re.IGNORECASE)),
    (
        "contrastive reframing (it is not X, it is Y)",
        re.compile(r"\bit(?:'s|\s+is)\s+not\s+[^.!?\n]{1,60}[,;]\s*it(?:'s|\s+is)\b", re.IGNORECASE),
    ),
    (
        "superficial -ing participial tail",
        re.compile(
            r",\s*(?:highlighting|underscoring|showcasing|reflecting|emphasizing|"
            r"ensuring|demonstrating|fostering|paving|signaling|illustrating|"
            r"reinforcing|enabling|driving|unlocking|streamlining|transforming|"
            r"empowering|reshaping)\b",
            re.IGNORECASE,
        ),
    ),
    (
        "engagement bait (Thoughts?/Agree?)",
        re.compile(r"(?:^|[.!?]\s+)(?:thoughts|agree)\s*\?", re.IGNORECASE),
    ),
]

BANNED_SIGNOFF_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("best regards", re.compile(r"\bbest\s+regards\b", re.IGNORECASE)),
    ("warm regards", re.compile(r"\bwarm\s+regards\b", re.IGNORECASE)),
    ("kind regards", re.compile(r"\bkind\s+regards\b", re.IGNORECASE)),
    ("sincerely", re.compile(r"\bsincerely\b", re.IGNORECASE)),
    ("looking forward to hearing from you", re.compile(r"\blooking\s+forward\s+to\s+hearing\s+from\s+you\b", re.IGNORECASE)),
    ("thanks in advance", re.compile(r"\bthanks\s+in\s+advance\b", re.IGNORECASE)),
    ("cheers", re.compile(r"\bcheers\b\s*[!,.\n]*$", re.IGNORECASE)),
]

BANNED_LEGACY_TERMS = [
    "upwork",
    "fiverr",
    "freelancer.com",
    "toptal",
]

LOWERCASE_TOOLS = [
    "n8n",
    "claude",
    "gemini",
    "chatgpt",
    "openclaw",
    "hermes",
    "python",
    "github",
    "mcp",
    "docker",
    "slack",
    "notion",
    "cursor",
    "langchain",
    "make",
    "zapier",
    "openai",
    "anthropic",
    "linkedin",
    "reddit",
    "shopify",
    "stripe",
    "woocommerce",
    "terraform",
]

OPTION_HEADER_RE = re.compile(
    r"^\s*Option\s+([123])(?:\s*\([^)]*\))?\s*:?\s*(.*)$",
    re.IGNORECASE,
)

RAW_URL_RE = re.compile(
    r"(?:https?://\S+|\bwww\.\S+|\bgithub\.com/\S+)",
    re.IGNORECASE,
)

HTML_ENTITY_RE = re.compile(r"&(?:[a-z]{2,12}|#\d{2,6}|#x[0-9a-f]{2,6});", re.IGNORECASE)

HYPHENATED_TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9-])([A-Za-z0-9]+(?:-[A-Za-z0-9]+)+)(?![A-Za-z0-9-])"
)

DOSSIER_HEADER = "30-SECOND LEAD DOSSIER (INTERNAL):"


def _clean_slug_candidate(raw: str) -> str | None:
    """Clean a candidate slug string and skip empty values or unfilled {{...}} placeholders."""
    cleaned = raw.strip().strip("`").strip()
    if not cleaned or PLACEHOLDER_RE.search(cleaned):
        return None
    if cleaned.lower() in {"none", "none yet", "n/a", "tbd"}:
        return None
    if not VALID_SLUG_RE.fullmatch(cleaned):
        return None
    return cleaned.lower()


def _parse_markdown_assets(text: str) -> set[str]:
    """Parse backticked slugs from Markdown repo_matcher.md tables, skipping {{...}} placeholders."""
    slugs: set[str] = set()
    lines = text.splitlines()
    slug_col_idx: int | None = None
    in_table = False

    for idx, raw_line in enumerate(lines):
        stripped = raw_line.strip()
        if not stripped.startswith("|"):
            in_table = False
            slug_col_idx = None
            continue

        if MD_TABLE_SEP_RE.match(stripped):
            in_table = True
            continue

        cells = [c.strip() for c in stripped.strip("|").split("|")]

        # Detect header row when the next line is a Markdown table separator
        if idx + 1 < len(lines) and MD_TABLE_SEP_RE.match(lines[idx + 1].strip()):
            slug_col_idx = None
            for col_i, header in enumerate(cells):
                low = header.lower()
                if any(key in low for key in ("slug", "repo", "asset", "skill")):
                    slug_col_idx = col_i
                    break
            in_table = False
            continue

        if not in_table:
            continue

        if slug_col_idx is not None and slug_col_idx < len(cells):
            cell = cells[slug_col_idx]
            backticked = re.findall(r"`([^`]+)`", cell)
            candidates = backticked if backticked else [cell]
            for cand in candidates:
                cleaned = _clean_slug_candidate(cand)
                if cleaned:
                    slugs.add(cleaned)
        else:
            for cell in cells:
                for cand in re.findall(r"`([^`]+)`", cell):
                    cleaned = _clean_slug_candidate(cand)
                    if cleaned and "-" in cleaned:
                        slugs.add(cleaned)

    return slugs


def load_verified_assets(assets_path: Path | None = None) -> set[str]:
    """Load verified asset slugs from JSON list, plain newline file, or Markdown repo_matcher.md."""
    target = assets_path if assets_path is not None else DEFAULT_ASSETS_PATH
    if not target.is_file():
        return set()

    raw_text = target.read_text(encoding="utf-8")
    stripped = raw_text.strip()
    if not stripped:
        return set()

    # 1. JSON list of slugs
    if target.suffix.lower() == ".json" or stripped.startswith("["):
        data = json.loads(stripped)
        if not isinstance(data, list):
            raise ValueError("JSON assets file must contain a JSON array of slug strings.")
        slugs: set[str] = set()
        for item in data:
            if isinstance(item, str):
                cleaned = _clean_slug_candidate(item)
                if cleaned:
                    slugs.add(cleaned)
        return slugs

    # 2. Markdown repo_matcher.md table
    if target.suffix.lower() in {".md", ".markdown"} or any(
        line.strip().startswith("|") for line in raw_text.splitlines()
    ):
        return _parse_markdown_assets(raw_text)

    # 3. Plain newline-delimited text file
    slugs = set()
    for line in raw_text.splitlines():
        item = line.strip()
        if not item or item.startswith("#"):
            continue
        item = re.sub(r"^[-*]\s+", "", item)
        cleaned = _clean_slug_candidate(item)
        if cleaned:
            slugs.add(cleaned)
    return slugs


def normalize_text(text: str) -> str:
    """Normalize curly quotes/apostrophes, horizontal bars, and repeated spaces."""
    normalized = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u00a0", " ")
        .replace("\u2015", "\u2014")
    )
    normalized = re.sub(r"[ \t]{2,}", " ", normalized)
    return normalized


def expected_icp_tier(score: int) -> str:
    """Return the exact tier label for an ICP score in 0..10."""
    if 8 <= score <= 10:
        return "High-Priority Warm Outreach"
    if 5 <= score <= 7:
        return "Selective Peer Touch"
    return "Low Fit / Do Not Pitch"


def extract_dossier_section(text: str) -> tuple[bool, list[str]]:
    """Extract lines belonging to the 30-SECOND LEAD DOSSIER (INTERNAL) block."""
    lines = text.splitlines()
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        if line.strip() == DOSSIER_HEADER:
            start_idx = idx
            break

    if start_idx is None:
        return False, []

    dossier_lines: list[str] = []
    for line in lines[start_idx + 1 :]:
        stripped = line.strip()
        if stripped.startswith("3 COPY-PASTE WARM DM OPTIONS") or OPTION_HEADER_RE.match(stripped):
            break
        if stripped:
            dossier_lines.append(stripped)
    return True, dossier_lines


def check_dossier(full_text: str, verified_assets: set[str]) -> tuple[list[str], str]:
    """Validate the required 30-SECOND LEAD DOSSIER (INTERNAL) block and all 5 fields."""
    errors: list[str] = []
    found_header, dossier_lines = extract_dossier_section(full_text)
    if not found_header:
        errors.append(f"Missing required dossier header: '{DOSSIER_HEADER}'")
        return errors, ""

    fields: dict[str, str] = {}
    field_prefixes = (
        "Role & Company:",
        "Likely Manual Ops Bottleneck:",
        "Best Matching Repo/Skill:",
        "ICP Breakdown:",
        "ICP Fit Score:",
    )

    for line in dossier_lines:
        for prefix in field_prefixes:
            if line.startswith(prefix):
                fields[prefix] = line[len(prefix) :].strip()
                break

    for prefix in ("Role & Company:", "Likely Manual Ops Bottleneck:"):
        if prefix not in fields:
            errors.append(f"Missing required dossier line: '{prefix}'")
        elif not fields[prefix]:
            errors.append(f"Dossier field '{prefix}' must be non-empty")

    repo_value = fields.get("Best Matching Repo/Skill:", "")
    if "Best Matching Repo/Skill:" not in fields:
        errors.append("Missing required dossier line: 'Best Matching Repo/Skill:'")
    elif not repo_value:
        errors.append("Dossier field 'Best Matching Repo/Skill:' must be non-empty")
    else:
        if repo_value.lower() != FALLBACK_REPO_PHRASE.lower():
            primary_token = repo_value.split()[0].strip("`()[].,;:")
            if primary_token.lower() not in verified_assets:
                errors.append(
                    f"Unverified primary slug in 'Best Matching Repo/Skill:': '{primary_token}' "
                    f"(must be a verified asset slug from --assets or references/repo_matcher.md, "
                    f"or exact fallback phrase '{FALLBACK_REPO_PHRASE}')"
                )
            sec_match = re.search(r"secondary:\s*([a-z0-9-]+)", repo_value, re.IGNORECASE)
            if sec_match:
                sec_slug = sec_match.group(1).lower()
                if sec_slug not in verified_assets:
                    errors.append(
                        f"Unverified secondary slug in 'Best Matching Repo/Skill:': '{sec_slug}'"
                    )

    breakdown_sum: int | None = None
    if "ICP Breakdown:" not in fields:
        errors.append("Missing required dossier line: 'ICP Breakdown:' (format: a+b+c+d+e)")
    else:
        raw_breakdown = fields["ICP Breakdown:"]
        parts_match = re.fullmatch(
            r"(\d+)\s*\+\s*(\d+)\s*\+\s*(\d+)\s*\+\s*(\d+)\s*\+\s*(\d+)",
            raw_breakdown,
        )
        if not parts_match:
            errors.append(
                f"Invalid 'ICP Breakdown:' format '{raw_breakdown}' (expected 'a+b+c+d+e' with 5 integers 0..2)"
            )
        else:
            nums = [int(g) for g in parts_match.groups()]
            if any(n < 0 or n > 2 for n in nums):
                errors.append(
                    f"Invalid 'ICP Breakdown:' values '{raw_breakdown}' (each of the 5 integers must be between 0 and 2)"
                )
            else:
                breakdown_sum = sum(nums)

    if "ICP Fit Score:" not in fields:
        errors.append("Missing required dossier line: 'ICP Fit Score:' (format: X/10 (Tier Label))")
    else:
        raw_score = fields["ICP Fit Score:"]
        score_match = re.fullmatch(r"(\d+)/10\s*\(([^)]+)\)", raw_score)
        if not score_match:
            errors.append(
                f"Invalid 'ICP Fit Score:' format '{raw_score}' (expected 'X/10 (Tier Label)')"
            )
        else:
            score_val = int(score_match.group(1))
            tier_label = score_match.group(2).strip()
            if score_val < 0 or score_val > 10:
                errors.append(
                    f"ICP Fit Score out of range: '{score_val}/10' (must be between 0/10 and 10/10)"
                )
            else:
                expected_tier = expected_icp_tier(score_val)
                if tier_label != expected_tier:
                    errors.append(
                        f"ICP Fit Score tier mismatch for {score_val}/10: found '({tier_label})', "
                        f"expected '({expected_tier})'"
                    )
            if breakdown_sum is not None and score_val != breakdown_sum:
                errors.append(
                    f"ICP Fit Score ({score_val}/10) does not match ICP Breakdown sum ({breakdown_sum})"
                )

    return errors, repo_value


def extract_dm_options(text: str) -> dict[int, str]:
    """Extract Option 1, Option 2, and Option 3 DM bodies from output text."""
    options: dict[int, list[str]] = {}
    current_opt: int | None = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        match = OPTION_HEADER_RE.match(line)
        if match:
            current_opt = int(match.group(1))
            options.setdefault(current_opt, [])
            trailing = match.group(2).strip()
            if trailing:
                options[current_opt].append(trailing)
            continue

        if current_opt is not None:
            if line.strip().startswith("30-SECOND LEAD DOSSIER"):
                current_opt = None
                continue
            if line.strip():
                options[current_opt].append(line.strip())

    return {k: " ".join(v).strip() for k, v in options.items()}


def count_words(dm_text: str) -> int:
    """Count whitespace-delimited words in a DM."""
    return len([tok for tok in dm_text.split() if tok.strip()])


def count_sentences(dm_text: str) -> int:
    """Count sentences while ignoring dots inside URLs or decimal numbers."""
    cleaned = re.sub(r"https?://\S+", "URL", dm_text)
    cleaned = re.sub(r"\b\d+\.\d+\b", "NUM", cleaned)
    cleaned = re.sub(
        r"\b(?:github|linkedin|n8n|freelancer)\.(?:com|io)\b",
        "DOMAIN",
        cleaned,
        flags=re.IGNORECASE,
    )
    parts = [p.strip() for p in re.split(r"[.!?]+", cleaned) if p.strip()]
    return len(parts)


def check_markdown(dm_text: str) -> list[str]:
    """Detect Markdown formatting artifacts and raw HTML entities."""
    errors: list[str] = []
    if "**" in dm_text or "__" in dm_text:
        errors.append("Markdown bold/underline syntax (** or __) is forbidden")
    if "`" in dm_text:
        errors.append("Markdown backticks (`) are forbidden")
    if re.search(r"(^|\s)#{1,6}\s", dm_text):
        errors.append("Markdown heading (#) is forbidden")
    if re.search(r"\[[^\]]+\]\([^)]+\)", dm_text):
        errors.append("Markdown link syntax [text](url) is forbidden")
    if re.search(r"(?<!\*)\*[^*\s][^*]*\*(?!\*)", dm_text):
        errors.append("Markdown italic (*text*) is forbidden")
    if re.search(r"(^|\n)\s*[-*]\s+", dm_text):
        errors.append("Markdown list bullet (- or *) is forbidden")
    for entity in HTML_ENTITY_RE.findall(dm_text):
        errors.append(f"Raw HTML entity is forbidden in DM copy: '{entity}'")
    return errors


def check_raw_urls(dm_text: str, allow_links: bool = False) -> list[str]:
    """Reject unsolicited raw URLs in first warm DMs unless explicitly allowed."""
    if allow_links:
        return []
    errors: list[str] = []
    for match in RAW_URL_RE.finditer(dm_text):
        errors.append(
            f"Unsolicited raw URL is forbidden in first warm DM: '{match.group(0)}' "
            "(use permission-based sharing or pass --allow-links if prospect requested a link)"
        )
    return errors


def check_prose_dashes(dm_text: str) -> list[str]:
    """Detect em-dashes, en-dashes, horizontal bars (U+2015), minus signs (U+2212), double hyphens, and spaced hyphens."""
    errors: list[str] = []
    if "\u2015" in dm_text:
        errors.append("Horizontal bar dash (U+2015) is forbidden in DM copy")
    if "\u2212" in dm_text:
        errors.append("Unicode minus sign (U+2212) is forbidden in DM copy")
    normalized = normalize_text(dm_text)
    if "\u2014" in dm_text or ("\u2014" in normalized and "\u2015" not in dm_text):
        errors.append("Em-dash is forbidden in DM copy")
    if "\u2013" in normalized:
        errors.append("En-dash is forbidden in DM copy")
    if "--" in normalized:
        errors.append("Double hyphen (--) is forbidden in DM copy")
    if re.search(r"\s-\s", normalized):
        errors.append("Spaced hyphen ( - ) used as a prose dash is forbidden")
    return errors


def check_capitalization(dm_text: str) -> list[str]:
    """Enforce uppercase AI and unified lowercase tool/company names (exempting sentence-initial Make)."""
    errors: list[str] = []
    normalized = normalize_text(dm_text)
    for match in re.finditer(r"\b(ai|Ai|aI)\b", normalized):
        errors.append(f"AI must be uppercase (found '{match.group(1)}')")

    for tool in LOWERCASE_TOOLS:
        pattern = re.compile(rf"\b({re.escape(tool)})\b", re.IGNORECASE)
        for match in pattern.finditer(normalized):
            found = match.group(1)
            if found != tool:
                if tool == "make" and found == "Make":
                    prefix = normalized[: match.start()]
                    if not prefix.strip() or re.search(r"(?:[.!?]|\n)\s*$", prefix):
                        continue
                errors.append(f"Tool/company name '{tool}' must be lowercase (found '{found}')")
    return errors


def check_banned_phrases(dm_text: str) -> list[str]:
    """Detect banned spam openers, invented rapport, AI-tell patterns, robotic sign-offs, and legacy terms."""
    errors: list[str] = []
    normalized = normalize_text(dm_text).lower()

    for label, pattern in BANNED_SPAM_PATTERNS:
        if pattern.search(normalized):
            errors.append(f"Banned spam/AI-tell phrase detected: '{label}'")

    for label, pattern in BANNED_SIGNOFF_PATTERNS:
        if pattern.search(normalized):
            errors.append(f"Banned robotic sign-off detected: '{label}'")

    for term in BANNED_LEGACY_TERMS:
        if term in normalized:
            errors.append(f"Out-of-scope legacy marketplace term detected: '{term}'")

    return errors


def check_hyphenated_slugs(
    text: str,
    context_label: str,
    verified_assets: set[str],
) -> list[str]:
    """Flag repo/skill-shaped hyphenated tokens not in verified_assets without false positives on English compounds."""
    errors: list[str] = []
    scrubbed = re.sub(
        r"https?://github\.com/[a-z0-9_.-]+/",
        " ",
        text,
        flags=re.IGNORECASE,
    )
    scrubbed = re.sub(r"\bgithub\.com/[a-z0-9_.-]+/", " ", scrubbed, flags=re.IGNORECASE)

    for match in HYPHENATED_TOKEN_RE.finditer(scrubbed):
        token = match.group(1).lower()
        if not REPO_LIKE_SLUG_RE.match(token):
            continue
        if token in verified_assets:
            continue
        errors.append(
            f"Unverified repo/skill-shaped slug in {context_label}: '{token}' "
            "(must be listed in --assets or references/repo_matcher.md)"
        )
    return errors


def check_repo_slugs(
    full_text: str,
    repo_value: str,
    verified_assets: set[str],
) -> list[str]:
    """Verify GitHub URL repo slugs and repo/skill-shaped hyphenated slugs in Best Matching Repo/Skill."""
    errors: list[str] = []

    for match in re.finditer(
        r"github\.com/[a-z0-9_.-]+/([a-z0-9-]+)",
        full_text,
        re.IGNORECASE,
    ):
        slug = match.group(1).lower()
        if slug not in verified_assets:
            errors.append(f"Unverified repository slug in URL: '{slug}'")

    if repo_value:
        errors.extend(
            check_hyphenated_slugs(repo_value, "'Best Matching Repo/Skill:'", verified_assets)
        )

    return errors


def extract_concrete_tokens(text: str, strip_fixture_banner: bool = False) -> tuple[set[str], set[str]]:
    """Extract concrete numbers and 6+ character non-stopword tokens for proof-of-reading checks."""
    cleaned = text
    if strip_fixture_banner:
        cleaned = "\n".join(
            line
            for line in text.splitlines()
            if not line.strip().upper().startswith("SYNTHETIC FIXTURE:")
        )
    normalized = normalize_text(cleaned).lower()
    numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", normalized))
    words = {
        tok
        for tok in re.findall(r"\b[a-z]{6,}\b", normalized)
        if tok not in SOURCE_STOPWORDS
    }
    return numbers, words


def check_source_overlap(dm_text: str, source_text: str) -> list[str]:
    """Require each DM option to share at least one concrete number or 6+ char non-stopword token with source."""
    source_nums, source_words = extract_concrete_tokens(source_text, strip_fixture_banner=True)
    dm_nums, dm_words = extract_concrete_tokens(dm_text, strip_fixture_banner=False)
    if (source_nums & dm_nums) or (source_words & dm_words):
        return []
    return [
        "Proof-of-reading failure: DM shares zero concrete numbers or 6+ character "
        "non-stopword tokens with --source prospect text"
    ]


def lint_text(
    full_text: str,
    allow_links: bool = False,
    source_text: str | None = None,
    verified_assets: set[str] | None = None,
) -> dict[str, object]:
    """Run all deterministic checks on the drafted output."""
    assets = verified_assets if verified_assets is not None else load_verified_assets()
    options = extract_dm_options(full_text)
    report: dict[str, object] = {
        "passed": True,
        "options_found": sorted(options.keys()),
        "verified_assets_count": len(assets),
        "global_errors": [],
        "option_results": {},
    }

    global_errors: list[str] = []
    dossier_errors, repo_value = check_dossier(full_text, assets)
    global_errors.extend(dossier_errors)

    for required_idx in (1, 2, 3):
        if required_idx not in options or not options[required_idx]:
            global_errors.append(f"Missing required DM Option {required_idx}")

    global_errors.extend(check_repo_slugs(full_text, repo_value, assets))

    option_results: dict[str, dict[str, object]] = {}
    for idx in sorted(options.keys()):
        dm_text = options[idx]
        words = count_words(dm_text)
        sentences = count_sentences(dm_text)
        errs: list[str] = []

        if words < MIN_WORDS:
            errs.append(f"Too short ({words} words; minimum is {MIN_WORDS})")
        if words >= MAX_WORDS_EXCLUSIVE:
            errs.append(f"Exceeds word cap ({words} words; must be strictly under {MAX_WORDS_EXCLUSIVE})")
        if sentences < MIN_SENTENCES or sentences > MAX_SENTENCES:
            errs.append(f"Sentence count out of range ({sentences}; must be {MIN_SENTENCES} to {MAX_SENTENCES})")

        errs.extend(check_markdown(dm_text))
        errs.extend(check_raw_urls(dm_text, allow_links=allow_links))
        errs.extend(check_prose_dashes(dm_text))
        errs.extend(check_capitalization(dm_text))
        errs.extend(check_banned_phrases(dm_text))
        errs.extend(check_hyphenated_slugs(dm_text, f"Option {idx}", assets))
        if source_text is not None:
            errs.extend(check_source_overlap(dm_text, source_text))

        option_results[f"Option {idx}"] = {
            "word_count": words,
            "sentence_count": sentences,
            "errors": errs,
        }

    has_errors = bool(global_errors) or any(
        bool(item["errors"]) for item in option_results.values()
    )
    report["passed"] = not has_errors
    report["global_errors"] = global_errors
    report["option_results"] = option_results
    return report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate linkedin-dm-dossier output for full 5-field Lead Dossier "
            "structure, ICP Breakdown arithmetic and tier mapping, word count "
            "(< 45 words), sentence count (2-3), raw URL ban, HTML entity ban, "
            "anti-spam, invented-rapport, and AI-tell bans, unified lowercase "
            "tool names (with sentence-initial Make exemption), uppercase AI, "
            "zero prose dashes (including U+2015 and U+2212), zero Markdown, "
            "verified asset slug checks (--assets or ../references/repo_matcher.md), "
            "and optional --source proof-of-reading."
        )
    )
    parser.add_argument(
        "--file",
        type=str,
        default="-",
        help="Path to the drafted dossier/DM text file, or '-' to read from stdin (default: '-').",
    )
    parser.add_argument(
        "--source",
        type=str,
        default=None,
        help="Optional path to pasted prospect source text; requires every DM option to share concrete overlap.",
    )
    parser.add_argument(
        "--assets",
        type=str,
        default=None,
        help=(
            "Optional path to verified asset slugs (JSON array, plain newline text file, "
            "or Markdown repo_matcher.md table). Defaults to ../references/repo_matcher.md."
        ),
    )
    parser.add_argument(
        "--allow-links",
        action="store_true",
        help="Allow raw URLs inside DM options when the prospect explicitly requested a link.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit machine-readable JSON output.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.file == "-":
        raw_text = sys.stdin.read()
    else:
        file_path = Path(args.file)
        if not file_path.is_file():
            print(f"ERROR: File not found: {file_path}", file=sys.stderr)
            return 2
        raw_text = file_path.read_text(encoding="utf-8")

    if not raw_text.strip():
        print("ERROR: Input text is empty.", file=sys.stderr)
        return 2

    source_text: str | None = None
    if args.source is not None:
        source_path = Path(args.source)
        if not source_path.is_file():
            print(f"ERROR: Source file not found: {source_path}", file=sys.stderr)
            return 2
        source_text = source_path.read_text(encoding="utf-8")
        if not source_text.strip():
            print("ERROR: Source file is empty.", file=sys.stderr)
            return 2

    verified_assets: set[str]
    if args.assets is not None:
        assets_path = Path(args.assets)
        if not assets_path.is_file():
            print(f"ERROR: Assets file not found: {assets_path}", file=sys.stderr)
            return 2
        try:
            verified_assets = load_verified_assets(assets_path)
        except Exception as exc:
            print(f"ERROR: Failed to parse assets file {assets_path}: {exc}", file=sys.stderr)
            return 2
    else:
        verified_assets = load_verified_assets(DEFAULT_ASSETS_PATH)

    result = lint_text(
        raw_text,
        allow_links=args.allow_links,
        source_text=source_text,
        verified_assets=verified_assets,
    )

    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"LINT RESULT: {status}")
        for g_err in result["global_errors"]:
            print(f"  [GLOBAL] {g_err}")
        for opt_name, details in result["option_results"].items():
            wc = details["word_count"]
            sc = details["sentence_count"]
            errs = details["errors"]
            opt_status = "OK" if not errs else "FAIL"
            print(f"  [{opt_name}] {opt_status} (words={wc}, sentences={sc})")
            for err in errs:
                print(f"    - {err}")

    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
