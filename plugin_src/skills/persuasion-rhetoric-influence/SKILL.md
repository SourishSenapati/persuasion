---
name: persuasion-rhetoric-influence
description: >-
  High-stakes persuasion, rhetoric, and executive framing skill combining
  Walter Dill Scott Influencing Men in Business, Aristotle Rhetoric, Campbell,
  Walter Lippmann Public Opinion, and Esenwein/Carnegie Public Speaking. Use
  when writing memos, speeches, proposals, pitches, or stakeholder alignment notes.
---

# Persuasion, Rhetoric & Influence Architecture

Use this skill when designing executive proposals, investor or leadership memos, speeches, policy arguments, or stakeholder alignment messages. If handling hostile pushback or fallacies, pair with `persuasion-rebuttal-and-fallacy-defense`.

## 1. Deliberation vs. Suggestion Selector (Walter Dill Scott, 1911)

Never throw heavy logical data at a low-friction ask, and never rely on light suggestion for a high-capital or habit-breaking decision (*Influencing Men in Business*, pp. 51, 82, 97, 99):

```text
What is the decision cost relative to recipient resources AND habit disruption?
├─ HIGH cost-to-capital ratio OR breaks established customs/workflows -> DELIBERATION (Argument)
│  ├─ Present transparent premises, causal mechanism, and explicit trade-offs (p. 82).
│  └─ Run pre-decision educational framing before pushing for sign-off (p. 99).
├─ LOW relative cost OR routine choice -> VIVID SUGGESTION
│  ├─ Paint one concrete, unambiguous mental image of the desired action (p. 97).
│  └─ Do NOT raise distracting counter-ideas or multiple competing options.
└─ STALLED DELIBERATION (listener stuck in hesitation) -> TIMELY SUGGESTION BREAKOUT (pp. 51, 71)
   └─ Acknowledge both pros/cons briefly, then propose one small reversible next trial step.
```

---

## 2. Aristotle's 3-Proof Construction Spec (*Rhetoric* p. 228; *Campbell* p. 107)

Build every persuasive document in strict order:
1. **Frame Alignment First (Lippmann, *Public Opinion*, pp. 55, 110):**
   - Identify the audience's pre-existing cognitive shortcut ("stereotype") or defensive assumption before pitching your thesis.
   - Mirror their valid constraint in Sentence 1 so their defense drops.
2. **Ethos (Moral Purpose & Candor):**
   - State your explicit goal and **one real limitation/scope boundary** upfront; candor builds higher immediate credibility than self-praise.
3. **Logos (Enthymeme + Concrete Instance):**
   - State `[Shared Premise] -> [Specific Verifiable Evidence] -> [Practical Conclusion]`. Keep reasoning tight enough that an executive skimming in 20 seconds grasps the causal chain.
4. **Pathos (Audience State Calibration):**
   - Anchor dry facts to the outcome the audience actually feels (`operational safety`, `autonomy`, `reputation protection`, `speed`, `fairness`).

---

## 3. Structural Rhythm & Delivery Cadence (Esenwein & Carnegie, 1915)

Whether writing a speech, executive brief, or recorded demo script (pp. 2, 47–49):
- **Eliminate Monotony:** Alternate short declarative impact sentences (`5–10` words) with concrete illustrative examples.
- **Emphasis & Subordination (Ch. III):** Bury secondary background in short parenthetical clauses so 1–2 load-bearing claims dominate attention.
- **Strategic Pause on Thought Boundaries (pp. 47–49):** *"Thought is greater than punctuation."* Place deliberate whitespace breaks or spoken pauses right *before* surprising evidence and right *after* the primary conclusion.

## Corpus Lookup & References
- Deep persuasion principles & citations: [persuasion_corpus_notes.md](./references/persuasion_corpus_notes.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category persuasion --q "deliberation suggestion ethos stereotype pause" --limit 6
  ```
