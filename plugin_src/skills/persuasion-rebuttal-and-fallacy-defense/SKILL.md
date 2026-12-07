---
name: persuasion-rebuttal-and-fallacy-defense
description: >-
  Defensive dialectic and calm executive rebuttal skill grounded in Arthur
  Schopenhauer The Art of Controversy and Gustave Le Bon The Crowd. Use when
  answering adversarial critique, code/design review pushback, manipulative
  framing, shifting goalposts, or high-tension stakeholder debates.
---

# Rebuttal & Fallacy Defense Protocol

Use this skill when responding to sharp objections, hostile reviews, bad-faith debate tactics, or emotional pushback in emails, negotiations, technical reviews, or live discussions.

## 1. Three-Step Calm Rebuttal Loop

Never mirror hostility or chase red herrings. Every defense runs in three disciplined lines:
1. **Name the Boundary / Clarify the Term:** Expose scope inflation or wordplay calmly without accusing bad faith.
2. **Isolate the Verifiable Premise:** Separate unproven auxiliary assumptions from the actual evidence on the table.
3. **Anchor Back to Objective Criteria:** Return the exchange to the measurable metric, constraint, or original decision goal.

---

## 2. Diagnostic Triage Against Schopenhauer's Stratagems (*The Art of Controversy*, pp. 11–26)

Identify which move is happening and apply the exact counter:

| Pattern Detected | Diagnostic Signal | Actionable Counter-Move |
| :--- | :--- | :--- |
| **Extension** | Counterparty exaggerates your qualified point into `"so you're claiming X works 100% everywhere"` | Snap back to your exact bounded condition (`"My claim applies specifically under [condition X], not globally."`) |
| **Homonymy / Equivocation** (pp. 15–16) | Counterparty silently switches one keyword between two meanings (e.g., *"accuracy"* offline vs plant) | Split the term explicitly (`"Let us separate [Meaning A] from [Meaning B] — which metric are we testing?"`) |
| **Diversion** (p. 26) | Counterparty drops the losing point and attacks an unrelated side topic | Park the side topic cleanly (`"Happy to review [side topic] next, right after we close [original criterion]."` ) |
| **False Auxiliary Premise** (p. 13) | Counterparty pairs your valid premise with a hidden false premise to manufacture absurdity | Reject the unstated extra premise explicitly (`"That outcome only follows if we also assume [Y], which does not hold here."`) |
| **Counter-Instance Trap** (p. 13) | Counterparty cites one rare edge case to throw out the entire working rule | Acknowledge the edge case bounds (`"That outlier sits outside [regime]; for the 95% target case, [rule] stands."`) |
| **Crowd / Consensus Intimidation** (Le Bon) | Counterparty says `"nobody uses that"` / `"everyone agrees"` instead of offering data | Acknowledge convention respectfully, then ask for the concrete empirical failure mode or measured metric |

## Corpus Lookup & References
- Full verbatim Schopenhauer stratagems & scripts: [schopenhauer_and_fallacy_defense.md](./references/schopenhauer_and_fallacy_defense.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category persuasion --q "stratagem homonymy diversion premise opponent" --limit 6
  ```
