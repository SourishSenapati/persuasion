---
name: cold-outreach-reply-engine
description: >-
  High-reply cold email and DM execution skill for research supervisors,
  engineering hiring managers, startup founders, and B2B prospects. Enforces
  who+why subject lines, recipient-work-first openings, verified proof tiers,
  before/after rewrites, follow-up trees, and a 10-point pre-send audit rubric.
---

# Cold Outreach & Reply Engine

Use this skill whenever an agent must draft, critique, rewrite, or sequence cold emails, LinkedIn DMs, academic lab inquiries, hiring-manager technical pitches, founder intros, or B2B prospecting sequences.

## 1. Persona Routing Tree

Classify the recipient first and pick the exact structural focus:
1. **Research Supervisor / Lab PI:** Lead with a specific equation, algorithm, boundary condition, or design choice from one of their recent papers (`2023–2026`); ask a sharp technical question; close with a `20-minute` call to discuss whether a project placement fits.
2. **Plant Head / Mid-Cap Engineering Manager:** Lead with their unit operation, compliance bottleneck, or process throughput problem; attach one verified tool/plant artifact with explicit validation tier; close with a `15-minute` technical walkthrough.
3. **Series A–C Founder / CTO:** Lead with a concrete product/customer onboarding constraint they face; show one shipped build/metric in their exact tech stack; close with a `15-minute` Tuesday/Thursday call.
4. **B2B Commercial Prospect:** Lead with a verifiable trigger (plant expansion, release, hiring push, cost pressure); offer a bounded sample/benchmark audit before full rollout; close with a `15-minute` scoping call.
5. **Cold LinkedIn Note (`<= 300 chars`):** `[Who you are in 6 words] + [1 built artifact/metric] + [1 specific observation on their team] + [low-pressure connect ask]`.

---

## 2. The Four Non-Negotiable Structural Gates

### Gate 1: Subject Line = Who You Are + Why Them
Reject generic labels (`"General Internship Inquiry"`, `"GET Application"`, `"Quick question"`, `"Collaboration"`). Every subject must pass:
- **Academic Formula:** `[Degree/Year] [Discipline] at [University], interested in your [specific research subproblem]`
- **Hiring Manager Formula:** `[Credential & Year] ([Key Built Tool/Domain]) — interested in [Company]'s [specific engineering unit/problem]`
- **B2B Sales Formula:** `[Your Role/Product] — observation on [Prospect Company]'s [specific operational metric/trigger]`

### Gate 2: Opening Paragraph = About THEIR Work, Not Yours
Per Akshet Patel (*Careers in Robotics*, Dec 2026) and Poole & Buzzell (*Letters That Make Good*, 1913, pp. 69, 134): *"The opening sentence of a form letter is the letter."*
- **Banned Openers:** `"I am a final-year student studying..."`, `"I am writing to apply for..."`, `"I hope this email finds you well."`, `"My name is X and I am passionate about..."` (these signal an undifferentiated mass blast — Wilson, *Mail Order Organization*, 1922, p. 121).
- **Required Opener:** 1–2 sentences proving you actually examined their work (`paper`, `repo`, `plant unit`, `product`) plus an authentic technical observation or diagnostic question.

### Gate 3: Body = One Verified Proof Anchor (Reader's Frame)
Keep the body under `60` words (`75–150` words total email length). Present **one** directly relevant proof artifact with its explicit evidentiary tier (`Plant-Validated`, `Locally Tested X/X`, `Published`, `Simulated/Synthetic`, `Preliminary Sizing`) — never dump an uncontextualized CV biography.

### Gate 4: Ask = Specific, Bounded, Low-Commitment
Never ask for an internship, full-time offer, or multi-month contract in email #1. Ask for one low-friction step (`15–20` minute call or one binary technical question) with two bounded day options or a clear yes/no exit.

---

## 3. Line-by-Line Before / After Transformations

| Element | Weak (Low Reply Rate) | High-Reply Rewrite |
| :--- | :--- | :--- |
| **Subject** | `General Internship Inquiry` | `B.E. ChemE '27 (Jadavpur Univ., OpenMM/HREX), interested in your RBFE state-sampling work` |
| **Line 1** | `I am a 4th year Chemical Engineering student very passionate about computational chemistry.` | `I read your 2025 paper on alchemical cycle closure and had a question about how you gated soft-core lambda windows against steric clashes in charged ligands.` |
| **Body** | `I know Python, PyTorch, C++, and have done many projects. Please see my attached CV.` | `In my dual-FF RBFE pipeline (470 OpenMM runs, tau=0.9930, 34 Lean 4.36 cycle proofs), soft-core tuning around ESS<15 was the dominant failure mode.` |
| **Ask** | `Kindly let me know if there is any internship vacancy in your lab.` | `Would you have 20 minutes over the next two weeks for a short call to discuss your lambda protocol and whether a remote/on-site project could fit?` |

---

## 4. Multi-Touch Follow-Up Decision Tree

```text
Initial Email Sent (Day 0)
├─ Positive reply / meeting invite -> Propose 2-3 specific time windows; never re-pitch.
├─ "Send CV / Forwarded to X" -> Reply in <2 hrs reinforcing 1 matched proof for X.
├─ Portal redirect -> Submit on ATS + reply asking 1 Voss question for Requisition ID.
└─ No reply after 4 business days -> Send Day 4 Value-Add (same thread):
   ├─ Provide 1 concrete artifact (reproducible script, 1-page note, benchmark observation)
   ├─ Repeat 15-min call option; NEVER say "just bumping this" or "checking in".
   └─ Still no reply after Day 10 -> Send Day 10 Open-Loop Close:
      └─ Gracefully withdraw ask, leave 1 helpful link, keep future channel warm.
```

---

## 5. Pre-Send 10-Point Scoring Rubric (Must Score >= 9/10 Before Dispatch)

1. `[2 pts]` Subject states **both** qualifying identity and recipient-specific technical focus.
2. `[2 pts]` First sentence is strictly about the **recipient's** work/problem (zero self-bio).
3. `[2 pts]` Proves genuine inspection via at least **one** concrete paper/system/product detail.
4. `[1 pt]` Includes **one** quantified proof artifact with honest validation scope.
5. `[1 pt]` Total word count is `75–150` words and readable in `<15` seconds.
6. `[1 pt]` CTA requests a bounded `15–20` min call or single binary answer (not a full job).
7. `[1 pt]` Zero hype adjectives, zero emojis, zero fabricated urgency.

## Corpus Lookup & References
- Annotated templates and verbatim corpus excerpts: [cold_outreach_evidence_and_templates.md](./references/cold_outreach_evidence_and_templates.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --q "opening OR reply OR letter OR preapproach" --category sales --limit 6
  # Or via plugin root: python skills/offline-book-ocr-library/scripts/search_vault.py --q "opening OR reply OR letter OR preapproach" --category sales --limit 6
  ```
