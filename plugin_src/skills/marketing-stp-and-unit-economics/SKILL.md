---
name: marketing-stp-and-unit-economics
description: >-
  Quantitative marketing strategy skill covering Segmentation, Targeting, and
  Positioning (STP), Customer Lifetime Value (CLV), channel-level Customer
  Acquisition Cost (CAC), break-even volume, and A/B test sample sizing.
  Grounded in OpenStax Principles of Marketing, Introductory Business Statistics
  2e, and Principles of Finance 2e.
---

# Marketing STP & Unit Economics Modeling

Use this skill whenever evaluating target segments, building go-to-market budgets, pricing offers, auditing channel ROI, or sizing marketing split tests.

## 1. STP Execution Sequence (*OpenStax Principles of Marketing*, pp. 169–203)

1. **Segment Clearly:** Group prospects by actual purchasing behavior and operating constraints (B2B: industry, plant/team size, budget owner, compliance pressure; B2C: frequency, benefit sought, price sensitivity).
2. **Score Target Attractiveness:** Rank segments using:
   - Reachability (can we reach decision makers directly without wasted impressions?)
   - Urgency (are they actively losing time/money right now?)
   - **CLV vs CAC Spread** (never pick a segment before checking retention and acquisition economics).
3. **Lock Positioning Statement:**
   `For [Narrow ICP] struggling with [Costly Bottleneck], [Product/Service] delivers [Quantified Outcome] via [Unique Mechanism], verified by [Proof Tier].`

---

## 2. Mandatory Unit Economics Calculations (Always Verify in Python)

Never estimate CAC, LTV, or break-even in prose alone; compute exact figures via Python (`python`):

1. **Simple Retention CLV (*OpenStax*, p. 93):**
   $$\text{CLV} = (\text{Annual Profit Per Customer} \times \text{Average Retention Years}) - \text{CAC}$$
2. **Margin-Adjusted SaaS / Recurring LTV & Payback:**
   $$\text{LTV} = \frac{\text{ARPA} \times \text{Gross Margin}}{\text{Monthly Churn Rate}}, \quad \text{Payback (mo)} = \frac{\text{CAC}}{\text{ARPA} \times \text{Gross Margin}}$$
3. **Channel-Level CAC Audit (*OpenStax*, p. 531):**
   $$\text{CAC}_{\text{channel}} = \frac{\text{Media + Creative + Agency + Promo Cost}}{\text{Customers Acquired by Channel}}$$
   - **Audit Rule:** Never hide a `$0`-yield overhead or high-CAC experiment inside a blended average. Cut or rework any channel where `LTV / CAC < 3.0` or Payback exceeds runway tolerance.
4. **Campaign Break-Even Customers:**
   $$\text{Break-Even Customers} = \frac{\text{Fixed Campaign Spend}}{\text{Contribution Margin per Customer}}$$

---

## 3. A/B Split-Test Statistical Sanity Check (*Introductory Business Statistics 2e*)

Before calling an A/B headline or landing-page test a winner:
- Define baseline conversion rate $p_1$, minimum detectable lift $\Delta$, $\alpha = 0.05$, and power $1-\beta = 0.80$.
- Approximate per-variant sample size for two-proportion z-test:
  $$n \approx \frac{(z_{1-\alpha/2} + z_{1-\beta})^2 \cdot [p_1(1-p_1) + p_2(1-p_2)]}{(p_2 - p_1)^2}$$
- Never declare a winner on 15 clicks; either require full statistical power or inspect downstream qualified-meeting / purchase conversion (`Hopkins` cost-per-customer discipline).

## Corpus Lookup & References
- Formulas & OpenStax worked tables: [stp_and_unit_economics_models.md](./references/stp_and_unit_economics_models.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category marketing --q "lifetime value acquisition cost segmentation" --limit 6
  ```
