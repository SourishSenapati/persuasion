# STP & Marketing Unit Economics Reference Manual

Grounded in OpenStax *Principles of Marketing* (2024, CC-BY 4.0, `mean_conf=0.9998`), *Introductory Business Statistics 2e* (`mean_conf=0.9785`), and *Principles of Finance 2e* (`mean_conf=0.9993`).

## 1. STP Framework (*Principles of Marketing*, pp. 169–203)
- **Segmentation Dimensions:**
  - *B2C:* Demographic, Geographic, Psychographic, Behavioral (usage rate, loyalty, benefits sought).
  - *B2B:* Industry/SIC, Firm Size/Volume, Operating Complexity, Purchasing Structure (centralized procurement vs plant/engineering owner).
- **Target Selection Gate:** Score each segment on (1) Measurable size & purchasing power, (2) Accessible acquisition channels, (3) Differentiated responsiveness, and (4) Positive LTV - CAC margin.
- **Positioning Statement Formula:**
  `For [Target Segment] who [Specific Need/Constraint], [Brand/Product] is the [Category] that [Primary Differentiated Benefit] because [Verifiable Proof / Mechanism].`

## 2. Core Unit Economics Formulas (*Principles of Marketing*, pp. 92–93, 531)

1. **Customer Lifetime Value (Simple Retention Model, p. 93):**
   $$\text{CLV} = (\text{Annual Profit Per Customer} \times \text{Average Years Retained}) - \text{CAC}$$
   - Worked OpenStax Table 2.1 benchmarks:
     - *Segment A:* `($18,000 * 12) - $750 = $215,250`
     - *Segment D:* `($34,000 * 2) - $1,600 = $66,400` -> Increasing retention from 2 to 8 years lifts Segment D to `($34,000 * 8) - $1,600 = $270,400`, flipping segment priority!
2. **Subscription / Margin-Adjusted LTV & Payback:**
   $$\text{LTV} = \frac{\text{ARPA} \times \text{Gross Margin \%}}{\text{Monthly Churn Rate}}$$
   $$\text{CAC Payback (months)} = \frac{\text{CAC}}{\text{ARPA} \times \text{Gross Margin \%}}$$
3. **Blended & Channel-Level CAC (p. 531):**
   $$\text{CAC} = \frac{\text{Total Acquisition Spend (Media + Creative + Agency + Promo)}}{\text{New Customers Acquired}}$$
   - **Channel Audit Rule (Table 15.1 insight):** Always compute CAC per channel rather than hiding behind blended averages! In OpenStax Table 15.1 (`$4,650,000` spend / `810,000` customers = `$5.74` blended CAC):
     - TV (`$1.25M / 400k = $3.13`), Catalog (`$750k / 250k = $3.00`), SEM (`$550k / 90k = $6.11`), Outdoor (`$1.5M / 70k = $21.43`), Agency Fees (`$600k / 0`).
     - Comparing channel CAC against `$90` lifetime profit immediately flags Outdoor (`$21.43` vs `$3.00–$6.11`) as inefficient expansion spend relative to Catalog/TV/SEM.
4. **Message Component Map (p. 489):**
   - `Headline` -> Captures target audience attention
   - `Subheading` -> Clarifies scope/eligibility
   - `Body Copy` -> Answers questions & builds proof
   - `CTA` -> Triggers measurable conversion event
