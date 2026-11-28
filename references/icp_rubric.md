# ICP Scoring Rubric and Outreach Safety Grounding

## Contents

- [Deterministic ICP Scoring Matrix](#deterministic-icp-scoring-matrix)
- [Score Tiers and Action Guidance](#score-tiers-and-action-guidance)
- [Anti-Spam and Account Safety Rules](#anti-spam-and-account-safety-rules)
- [Research Grounding](#research-grounding)

## Deterministic ICP Scoring Matrix

Score every prospect from `0` to `10` by summing 5 criteria (each scored `0`, `1`, or `2`). Do not estimate or round intuitively; add the exact points from the table below and report them in the dossier as `ICP Breakdown: a+b+c+d+e` immediately above `ICP Fit Score: X/10 (Tier Label)` where `X = a+b+c+d+e`.

| Criterion | 0 Points | 1 Point | 2 Points |
| :--- | :--- | :--- | :--- |
| 1. Decision Authority & Role Fit | Student, unrelated consumer role, or no role stated | Individual contributor, recruiter, or adjacent team member | B2B founder, COO, VP/Head of Ops, Engineering/DevOps Manager, or technical lead matching `references/user_profile.md` |
| 2. Operational Pain Specificity | No workflow pain mentioned anywhere in pasted text | Broad mention of manual work, scaling, or tooling friction | Explicit recurring manual bottleneck, error rate, SLA risk, or hours lost |
| 3. Domain & Stack Alignment | Domain unrelated to your ICP or offer in `references/user_profile.md` | Adjacent B2B operations domain with partial workflow overlap | Direct match to a verified asset in `references/repo_matcher.md` or your core technical stack |
| 4. Warm Signal & Engagement Context | Cold profile paste with zero recent post, comment, or message | Public post or active profile bio with clear topical hook | Direct comment on a relevant thread, inbound DM, or active question asking for solutions |
| 5. B2B & Remote Collaboration Fit | Local B2C retail or non-commercial hobby account | Small agency or early-stage startup with unclear budget/ops scale | Established B2B company, funded startup, multi-client agency, or high-volume ops team |

### Tie-Breaking Rules

- If a criterion sits between two levels due to missing profile text, assign the lower score and note the gap in the dossier.
- Never inflate scores to justify outreach. A clear `4/10` saves time and protects account reputation.
- Always verify that the 5 integers in `ICP Breakdown: a+b+c+d+e` are each `0`, `1`, or `2`, sum exactly to `X`, and map to the exact tier label below.

## Score Tiers and Action Guidance

- **8/10 to 10/10 (`High-Priority Warm Outreach`)**: Send manually after reviewing all 3 options. Option 2 (Relevant Repo/Skill Share) or Option 3 (Low-Friction Ops Question) usually converts best when a direct pain point was stated.
- **5/10 to 7/10 (`Selective Peer Touch`)**: Prefer Option 1 (Peer Builder Note) or Option 3 (Low-Friction Ops Question) to start a conversation without pitching.
- **0/10 to 4/10 (`Low Fit / Do Not Pitch`)**: Still produce the dossier and 3 non-salesy peer options if requested, but flag in the dossier that pitching is not recommended.

## Anti-Spam and Account Safety Rules

1. **Tool-Permission Safety Boundary**: Real account safety lives in tool permissions, not prompt text alone. Do not grant browser automation, LinkedIn API, or messaging/send tools to sessions running this skill, and configure user-only invocation (`disable-model-invocation: true` in Claude Code or client equivalent).
2. **Zero Automation Behind Login**: Never use browser bots, session cookies, or headless scrapers to pull private LinkedIn profiles or auto-send DMs. Account bans destroy long-term B2B distribution.
3. **One Specific Detail Minimum**: Every DM must reference a concrete detail from the pasted text (a number, a tool, a specific bottleneck, or an exact claim). If a DM could be sent to 100 strangers unchanged, rewrite it.
4. **Permission-Based Proof Sharing**: Never drop raw links or pitch decks in a first cold/warm touch unless the prospect explicitly asked for a link. Offer to share the repo or case study if relevant (`Happy to share the link if useful`).
5. **Under 45 Words Hard Cap**: Mobile LinkedIn DMs truncate visually after 3 short lines. Keeping every draft under 45 words (maximum 44 words) and 2 to 3 sentences respects the reader's time and raises reply rates.

## Research Grounding

- Real-world lead-dossier agent patterns for sales and ops teams: [Reddit r/n8n: After implementing 100 AI agents for sales teams](https://www.reddit.com/r/n8n/comments/1qtxtld/after_implementing_100_ai_agents_for_sales_teams/)
- Anti-spam LinkedIn outreach principles focused on relevance over volume: [Reddit r/growmybusiness: How do you do LinkedIn outreach without coming across as spam](https://www.reddit.com/r/growmybusiness/comments/1ru2qe0/how_do_you_do_linkedin_outreach_without_coming/)
- LinkedIn automation ban risks and human-in-the-loop safety boundaries: [Reddit r/AI_Agents: LinkedIn automation ban avoidance](https://www.reddit.com/r/AI_Agents/comments/1spx6oh/linkedin_automation/)
