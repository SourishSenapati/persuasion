---
name: sales-objection-handling
description: >-
  Tactical sales objection triage and verbatim rebuttal skill based on Harold
  Whitehead Principles of Salesmanship and Norval Hawkins The Selling Process.
  Use when prospects push back on price, existing vendors, timing, authority,
  "send me info", or building in-house.
---

# Sales Objection Handling & Rebuttal Engine

Use this skill whenever a prospect raises resistance during a sales call, email reply, or negotiation thread.

## 1. Triage Before Responding (Whitehead, pp. 17, 181–191)

Never treat all pushback the same. Classify the statement immediately into one of three buckets:

```text
Prospect raises pushback
├─ Bucket A: Genuine Objection (real doubt about price-to-ROI, quality, switching risk, or stock)
│  └─ Run the 4-Step Resolution Loop below with specific evidence.
├─ Bucket B: Polite Excuse / Temporizing Brush-Off ("Send an email", "Busy right now")
│  └─ Do NOT debate the excuse; acknowledge briefly and ask 1 diagnostic hook question.
└─ Bucket C: Margin Probe ("Give us 30% off", "Competitor quoted lower")
   └─ Defend value first; never discount unilaterally — trade price only for scope/terms/term-length.
```

**Immutable Rule (Whitehead, p. 17):** *Never openly contradict the buyer.* Open contradiction triggers ego defense and terminates receptivity.

---

## 2. The 4-Step Objection Resolution Loop

1. **Acknowledge & Disarm:** Validate that the concern is reasonable (`"Fair concern — onboarding bandwidth is real..."` or *"Glad your current vendor has been steady..."*).
2. **Isolate the True Blocker:** Separate a polite smoke screen from the real gating constraint:
   - *"If we removed [stated concern] cleanly, would there be anything else blocking a 2-week test?"*
3. **Reframe with Specific Evidence (Not Adjectives):**
   - Anchor price against **status-quo cost of inaction** (`downtime`, `scrap`, `manual hours`, `missed revenue`).
   - Anchor risk against **bounded trial / verifiable proof** (`unit tests`, `plant metrics`, `explicit exit clause`).
4. **Verify Resolution & Advance:** Confirm the concern is settled (`"Does that address the switching-risk piece?"`) before suggesting the next step.

---

## 3. Quick Rebuttal Patterns (Full 8-Scenario Scripts in References)

- **Price Too High:** Separate budget ceiling from unestablished ROI; quantify payback period or offer a smaller Phase-1 diagnostic scope instead of slashing rate arbitrarily.
- **Already Stocked / Full Capacity (Whitehead, p. 184):** Agree that healthy coverage makes sense, then position your solution to win the *next* replenishment/planning cycle on superior turnover or margin.
- **Happy With Current Vendor (Whitehead, p. 184):** Never demand a total rip-and-replace on day one; pitch a low-risk secondary/benchmark lane on one unserved edge case to eliminate single-source dependency.
- **"Just Send Info / Brochure":** Pin down which single metric matters (`A` vs `B`) before sending a tailored 1-page note + ask for a 10-minute follow-up slot.
- **Build It In-House:** Respect internal capability, then surface hidden maintenance/compliance/opportunity-cost drag pulling engineers off core roadmap.

## Corpus Lookup & References
- Complete 8-scenario verbatim script table: [objection_rebuttal_matrix.md](./references/objection_rebuttal_matrix.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category sales --q "objections excuses price quality stocked" --limit 6
  ```
