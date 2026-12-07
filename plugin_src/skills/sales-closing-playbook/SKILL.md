---
name: sales-closing-playbook
description: >-
  End-to-end consultative B2B and B2C sales execution skill covering
  pre-approach reconnaissance, buyer-temperament sizing, structured discovery
  calls, motive-aligned demos, and low-friction closing. Grounded in Hawkins
  The Selling Process, Whitehead Principles of Salesmanship, Kitson, and Sheldon.
---

# Sales & Closing Playbook

Use this skill when designing sales call scripts, discovery questionnaires, live demo structures, proposal decks, buyer-persona playbooks, or closing sequences. If the user needs verbatim pushback/rebuttal handling, pair with `sales-objection-handling`; for initial cold emails/DMs, pair with `cold-outreach-reply-engine`.

## 1. The 12-Step Pipeline & Buyer Thought Mapping

Align every seller step (*Norval Hawkins, The Selling Process*, 1920, p. 7) to the buyer's 6 mental stages (*Harry Kitson, The Mind of the Buyer*, 1921, p. 19):

| Seller Execution Step (Hawkins) | Buyer Mental Stage (Kitson) | Mandatory Exit Gate Before Advancing |
| :--- | :--- | :--- |
| 1. **Pre-Approach Reconnaissance** | (Pre-call) | Verified prospect's workflow, equipment/stack, decision chain, and economic pain |
| 2. **Approach & Pattern Interrupt** | Attention + Good Feeling | Bypassed form-pitch defenses via concrete operational observation (p. 149) |
| 3. **Temperament Sizing & Discovery** | Interest + Imagination | Buyer articulated current cost/bottleneck in their own words |
| 4. **Motive-Mapped Value Proof** | Desire + Confidence | Buyer confirmed mechanism solves their exact bottleneck with believable proof |
| 5. **Objection Isolation & Resolution** | Removal of Doubt | Root blocker verified resolved (never contradicted bluntly) |
| 6. **Bounded Decision & Signature** | Decision & Action | Concrete next date, owner, or signed bounded pilot secured |
| 7. **Get-Away & Referral Loop** | Post-Sale Satisfaction | Onboarding milestone set cleanly; future expansion/referral loop opened |

---

## 2. Pre-Approach Checklist (Whitehead, pp. 124–128)

Before any discovery call or pitch, document:
1. **Operational Reality:** What existing tools, vendors, plant systems, or workflows do they already run?
2. **Economic Cost of Status Quo:** Where is money, time, compliance risk, or yield leaking today?
3. **Buyer Temperament Classification (Whitehead, p. 17):**
   - *Cold Critical:* Strip all adjectives; lead with raw benchmarks, limits, and failure bounds.
   - *Self-Important ("Do Not Teach Him His Own Business"):* Open with respectful diagnostic questions seeking their operational perspective first.
   - *Easy-Going / Agreeable:* Beware fake agreement; pin down concrete dates, sign-off owners, and measurable next steps.
   - *Nervous / Risk-Averse:* De-risk aggressively with small bounded pilots, transparent exit criteria, and reversible commitments.
   - *Irresolute / Overwhelmed:* Collapse open menus into exactly two clear options (`Option A: Pilot Scope` vs `Option B: Full Diagnostic`).

---

## 3. Structured 4-Stage Discovery Call Script

Never pitch before diagnosing (Hawkins, p. 265: poor closes stem from skipped preparation and sizing-up).

1. **Context (2 min):** *"Before showing anything on our side, I read [specific observation about their ops/product] — how are you currently handling [target workflow] from end to end?"*
2. **Bottleneck & Cost Quantification (5 min):**
   - *"Where does that process slow down or drop accuracy under peak load?"*
   - *"Roughly how many engineering hours / dollars / scrap units does that cost per month right now?"*
3. **Decision & Switching Criteria (3 min):**
   - *"If you evaluated a replacement or bolt-on this quarter, what specific metric would it need to beat in a 2-week test?"*
   - *"Besides yourself, who owns technical sign-off vs procurement sign-off?"*
4. **Tailored Proof Presentation (5 min):** Show **only** the 1–2 mechanisms solving the pain they just quantified (Moody, 1919, p. 249: deliver facts in digestible doses; never overwhelm).

---

## 4. Closing Decision Tree (Hawkins p. 288, Eastman p. 88)

As Hawkins emphasizes (p. 288), *Decision and Signature require shifting from pitch mode to concrete commitment prompts*:

```text
Buyer shows buying signals (asks about timeline, onboarding, pricing, team fit)
├─ Ask a low-pressure Confirmation Check:
│  "Does solving [bottleneck] by [metric] check the box for your Q[X] target?"
├─ If YES & low/moderate risk -> Assumptive Logistics Close (Eastman, p. 88):
│  "Great — shall we lock Tuesday 10:00 AM or Thursday 3:00 PM for technical kickoff with [Stakeholder]?"
├─ If YES & high perceived risk -> Bounded Pilot / Risk-Reversal Close:
│  "Instead of committing to a full rollout today, let us run a 14-day bounded pilot on [narrow scope]
│   with clear pass/fail criteria of [X]. If it hits [X], we proceed; if not, zero obligation."
└─ If HESITANT -> Binary Narrowing Close:
   "Usually teams decide between starting with [Scope A] or waiting until [Quarter B] —
    which makes more practical sense for your schedule right now?"
```

## Corpus Lookup & References
- Deep sales principles & citations: [sales_corpus_notes.md](./references/sales_corpus_notes.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category sales --q "preparation approach close decision motive" --limit 6
  ```
