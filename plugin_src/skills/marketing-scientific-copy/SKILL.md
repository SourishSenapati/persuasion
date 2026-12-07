---
name: marketing-scientific-copy
description: >-
  Direct-response advertising, landing-page architecture, headline engineering,
  and split-testing workflow combining Claude Hopkins Scientific Advertising,
  Hotchkiss Advertising Copy, Shaw, and OpenStax Principles of Marketing.
  Use when writing or auditing landing pages, ads, headlines, offers, or A/B tests.
---

# Scientific Marketing & Direct-Response Copy

Use this skill to write, audit, and optimize landing pages, ads, email funnels, and promotional offers around measurable customer acquisition (`CAC`) rather than vague slogans. For segmentation math and CLV/CAC modeling, pair with `marketing-stp-and-unit-economics`.

## 1. Hopkins's Operational Copy Laws (*Scientific Advertising*, 1923)

1. **Specifics Force Credibility (p. 42):** Replace qualitative boasts (*"ultra-fast"*, *"industry-leading"*) with exact falsifiable claims (*"cuts batch reconciliation from 4.5 hours to 11 minutes"*). Buyers know specific numbers invite verification and therefore carry far higher trust.
2. **Every Headline Selects Your Reader (pp. 61, 200):** Never write clever or cryptic headlines. Call out the exact target buyer and high-urgency outcome in plain words (`News Headline` vs `Story Headline`, Hotchkiss 1924, p. 304).
3. **Never Split the Argument Across Future Ads (p. 47):** Most prospects only read one page or email once. Put your full logical case (problem, mechanism, proof, risk reversal, CTA) cleanly in one self-contained asset.
4. **Pick Broad Positive Desires Over Rare Negative Appeals (p. 61):** Hopkins proved beauty/bright-teeth appeals beat decay/trouble appeals by multiples, and narrow 1%-affliction leads destroy broad media ROI. Lead with high-frequency desired outcomes unless targeting a hyper-filtered niche channel.
5. **Qualify Your Free Offers (pp. 76–85; *My Life in Advertising*, p. 159):** Never scatter freebies indiscriminately ("doorstep waifs"). Require a concrete qualifying action (reply, diagnostic form, bounded store voucher) so samples/audits convert at predictable cost per customer.

---

## 2. Headline Engineering Taxonomy (Hotchkiss 1924 & Shaw 1912)

Write **5–10 candidate headlines** before selecting (`Hotchkiss`, p. 302: changing only the headline produces large conversion shifts):
1. **Direct Quantified Outcome:** `[Achieve Specific Metric] in [Timeframe] Without [Primary Friction]`
2. **ICP Filter + Pain Fix:** `For [Exact Role/Industry] Tired of [Specific Bottleneck]: [Exact Mechanism]`
3. **News / Proof Lead (Inverted Pyramid, p. 304):** `How [Comparable Team/Benchmark] Cut [Cost/Latency] by [Exact %]`
4. **Diagnostic Question:** `Still Spending [X Hours/Cost] on [Broken Manual Workflow]?`
5. **Risk-Reversed Trial Offer:** `Test [Specific Deliverable] on [Your Real Data/Line] Before Paying a Rupee`

---

## 3. Landing Page & Offer Blueprint (Three-Tier Skim Compliant, Shaw p. 89)

Design every page so **Tier 1 readers** (headline + final CTA only), **Tier 2 readers** (subheads + bullets), and **Tier 3 readers** (full technical detail) all convert:
1. **Hero Section:** Buyer-filtering Headline + Clarifying Subhead (who it is for, exact mechanism, timeframe) + Primary Low-Friction CTA + 1 concrete verifiable proof line.
2. **Problem Agitation (Status Quo Cost):** Quantify the hidden cost of existing manual/broken alternatives without melodrama.
3. **Mechanism & Deliverables:** 3 crisp blocks explaining *how* it works (`Input -> Process -> Verified Output`).
4. **Evidence & Proof Stack:** Real benchmarks, test coverage, architecture specs, or honest scope limits (never fabricated testimonials!).
5. **Offer & Risk Reversal:** Transparent pricing/pilot boundary + exact risk-reversal guarantee or bounded evaluation step.
6. **Objection-Clearing FAQ + Repeat CTA:** Answer the top 3 buyer doubts (integration effort, timeline, security/exit terms) cleanly.

---

## 4. Keyed A/B Split-Test Protocol (Hopkins, pp. 5, 61)

Never ship major copy changes without a falsifiable test plan:
- **Rule:** Vary **one** major lever per test (`Headline Promise` OR `Offer Risk-Reversal` OR `CTA Friction`) with clean traffic split and unique tracking keys.
- **Stop-Loss Check:** Calculate minimum sample size (`marketing-stp-and-unit-economics`) and evaluate **net Cost Per Qualified Customer**, never vanity click-through rate alone.

## Corpus Lookup & References
- Deep marketing copy & Hopkins rules: [marketing_corpus_notes.md](./references/marketing_corpus_notes.md)
- Live offline verification command:
  ```bash
  python scripts/query_corpus.py --category marketing --q "headline test sample claim specific" --limit 6
  ```
