---
name: startup-venture-execution
description: >-
  Venture validation, Knightian uncertainty de-risking, financial modeling,
  and operational efficiency skill grounded in Frank Knight Risk Uncertainty
  and Profit, OpenStax Entrepreneurship & Principles of Finance 2e, and
  Harrington Emerson The Twelve Principles of Efficiency. Use when evaluating
  startup ideas, writing GTM plans, computing burn/runway/break-even, or auditing ops.
---

# Startup Strategy, Uncertainty Pricing & Execution

Use this skill for startup concept validation, business model design, customer discovery scripts, runway/break-even calculations, pivot decisions, and operational efficiency audits.

## 1. Knightian Uncertainty De-Risking Matrix (*Risk, Uncertainty, and Profit*, 1921)

Per Frank Knight (pp. 50, 293, 301), economic profit comes from bearing and collapsing **unmeasurable uncertainty** faster than competitors:

| Category | Definition | Operational Action |
| :--- | :--- | :--- |
| **Measurable Risk** | Known failure/event probability distributions (server downtime, defect rate, shipping delay) | Insure, buffer, price into COGS, or automate away — do not treat as core venture edge |
| **True Uncertainty** | Unknown willingness-to-pay, novel GTM channel conversion, regulatory timing, retention half-life | Design **5-to-14-day falsification experiments** ranked by **assumption kill-rate per dollar spent** |

---

## 2. Non-Leading Customer Discovery Script (*OpenStax Entrepreneurship*, pp. 415–418)

Never ask *"Would you buy this?"* (generates polite false positives). Ask past-behavior and budget-evidence questions:
1. *"Walk me through the last time [specific operational failure/task] happened — what did it cost in hours, lost deals, or scrap?"*
2. *"What workaround or vendor are you paying for right now to handle it, and what breaks in that workaround?"*
3. *"Who holds budget authority if a tool cuts that bottleneck by [X], and what internal security/compliance gate must it pass?"*
4. *"If we run a bounded pilot on [narrow real dataset/workflow] next Tuesday, would you commit [specific pilot fee or engineering sponsor time]?"*

---

## 3. Mandatory Financial & Runway Sanity Checks (Compute via Python)

Never hand-wave venture numbers (*OpenStax Entrepreneurship*, pp. 346, 351, 368; *Principles of Finance 2e*, p. 506):
1. **Net Monthly Burn:** $\text{Burn} = \text{Monthly Cash Outflows (Operating + Capex)} - \text{Monthly Cash Collections}$
2. **Runway Months:** $\text{Runway} = \text{Unrestricted Cash} / \text{Net Monthly Burn}$ (Trigger bridge/cut/pivot plan at `<= 6` months remaining!)
3. **Unit Break-Even:** $Q_{\text{BE}} = \frac{\text{Fixed Monthly Overhead}}{\text{Unit Price} - \text{Variable Cost per Unit}}$
4. **Capital Allocation Check (p. 506):** Never evaluate multi-year equipment/build investments using simple payback alone — compute discounted **NPV / IRR** including post-payback cash flows.

### Pivot Decision Tree (*OpenStax Entrepreneurship*, pp. 368–369)
```text
Discovery / Early Sales Conversion Stalls (< target threshold after 20+ qualified ICP tests)
├─ High problem urgency confirmed, wrong buyer profile -> CUSTOMER SEGMENT PIVOT (re-target budget owner)
├─ Buyer likes your team/tech, ignores current feature -> CUSTOMER NEED PIVOT (solve adjacent costly pain)
├─ High CAC / zero scalable channel yield -> CHANNEL / PRICING MODEL PIVOT
└─ Core problem lacks real budget everywhere -> KILL & REDEPLOY RUNWAY EARLY
```

---

## 4. Operational Efficiency Audit (Emerson's 12 Principles, 1912, pp. 9, 238)

Audit early-stage execution against Emerson's standard-cost formula:
$$\text{Total Efficiency } E = \frac{\sum \text{Standard Cost}}{\sum \text{Actual Cost}}$$
Eliminate invisible drag by verifying: (1) Written Ideals & Measurable Goals, (2) Reliable Immediate Records (daily/weekly conversion & burn ledger), (3) Planning & Despatching (single owner + explicit due date per task), (4) Standardized Operations before hiring headcount.

## Corpus Lookup & References
- Full Knight, OpenStax & Emerson notes: [startup_corpus_notes.md](./references/startup_corpus_notes.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category startup --q "uncertainty profit runway break-even efficiency" --limit 6
  ```
