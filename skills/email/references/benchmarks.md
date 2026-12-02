# Email Marketing Benchmarks

This reference provides KPI benchmarks, thresholds, and performance targets for email campaigns. Use these numbers to score emails, set goals, and identify optimization opportunities. Every sourced figure names its report and data year; figures without a current named source are marked **estimate**.

---

## Measurement First: Apple Mail Privacy Protection

Apple Mail Privacy Protection (MPP) pre-fetches remote content, including tracking pixels, in the background by default, whether or not the person reads the email, and hides IP and location. Every report below except Brevo counts those machine opens.

- **Open rate is inflated and directional only.** Use it to spot sudden drops (deliverability) and to compare sends to the same list, never as a decision metric or an A/B test winner criterion.
- **Decision metrics:** click rate, conversions (placed-order or goal rate), revenue per email/recipient, unsubscribe rate, spam complaint rate, bounce rate.
- **"Real" open rate framing:** Brevo 2026 reports 20.73% excluding MPP vs 33.87% including it. Expect a true human open rate near ~21% where reports show ~31–43%.
- CTOR (clicks ÷ opens) inherits the inflated denominator, so it reads low on Apple-heavy lists.
- Mailbox AI also reads email for people: Gmail AI Overview summaries (free for US English users since 2026-01), Apple Intelligence summaries that replace preview text, and Gmail AI Inbox (Primary tab only, not Promotions). Engagement with the brand, not the open pixel, drives what surfaces.

---

## Open Rate Benchmarks by Industry

### Current benchmark reports (all-industry figures)

| Report (data period) | Open | Click | CTOR | Unsub | Notes |
|----------------------|------|-------|------|-------|-------|
| **Brevo 2026** (2025 data, 175k customers) | 20.73% excl. MPP / 33.87% incl. | 2.27% | — | 0.46% | Only report that splits out MPP |
| **MailerLite 2026** (Dec 2024–Nov 2025, medians) | 43.46% | 2.09% | 6.81% | 0.22% | |
| **Klaviyo 2026** ("good" level) | 31% campaigns / 32.2% flows | 1.69% campaigns / 5.58% flows | — | — | Top 10%: opens 45.1%/45.8%, clicks 3.38%/10.48% |
| **Omnisend 2026** (2025 data, 150k brands) | 30.7% | 0.74% campaigns / 4.66% automations | — | — | Ecommerce brands |
| **Constant Contact** (Q1 2026) | 30.8% average | — | — | — | Most industries 25–42% |
| **GetResponse "2024" edition** (2023 data; no newer edition) | 39.64% | 3.25% | 8.62% | 0.15% | Dated |
| **Mailchimp** (data as of Dec 2023; no newer edition) | 35.63% | 2.62% | — | 0.22% | Dated |

### By industry (sourced)

| Industry | Open | Click | Unsub | Source |
|----------|------|-------|-------|--------|
| E-commerce | 32.67% | 1.07% | 0.18% | MailerLite 2026 |
| E-commerce | 15.50% excl. MPP | 2.15% | — | Brevo 2026 |
| E-commerce | 29.81% | 1.74% | 0.19% | Mailchimp (Dec 2023) |
| Nonprofit | 52.38% | 2.90% | — | MailerLite 2026 |
| Nonprofit | 40.04% | 3.27% | 0.18% | Mailchimp (Dec 2023) |

### By industry (estimates)

No current named report supplies these rows. Treat them as planning **estimates**, anchored to Constant Contact Q1 2026 (most industries 25–42% open), and replace them with the client's own trailing 90-day data as soon as it exists.

| Industry | Open (est.) | Click (est.) | Unsub (est.) | Bounce (est.) |
|----------|-------------|--------------|--------------|---------------|
| Religion | 45-55% | 2.5-3.5% | ≤0.10% | ≤0.5% |
| Health & Wellness | 35-45% | 2.0-2.5% | ≤0.15% | ≤0.7% |
| Consulting / Professional services | 35-45% | 2.0-2.5% | ≤0.15% | ≤0.7% |
| Legal | 35-42% | 2.0-2.5% | ≤0.15% | ≤0.8% |
| Healthcare | 35-42% | 2.0% | ≤0.2% | ≤0.9% |
| Software/SaaS | 30-39% | 1.5-2.5% | ≤0.2% | ≤0.9% |
| Restaurants / Hospitality | 30-38% | 1.0-2.0% | ≤0.2% | ≤1.0% |
| Real Estate | 32-40% | 1.5-2.5% | ≤0.2% | ≤0.8% |
| Education | 35-42% | 2.0-3.0% | ≤0.15% | ≤0.7% |

CTOR = (Clicks / Opens) × 100. Report methodologies differ (mean vs median, account mix, MPP handling): compare a sender to one report consistently.

---

## KPI Threshold Tables (For Scoring)

### Open Rate Thresholds (reported, MPP-inflated; directional only)

| Rating | Open Rate | Score | Diagnosis |
|--------|-----------|-------|-----------|
| Excellent | >45% | 90-100 | Top-10% territory (Klaviyo 2026); check Apple share before celebrating |
| Good | 30-45% | 70-89 | In line with 2026 reports |
| Warning | 20-30% | 40-69 | Possible spam placement or disengaged list |
| Critical | <20% | 0-39 | Likely spam folder or blocked; check Postmaster Tools and bounces |

A sudden open-rate drop at one mailbox provider is a deliverability signal even though the absolute level is not.

### Click Rate Thresholds (campaigns)

| Rating | Click Rate | Score | Diagnosis |
|--------|------------|-------|-----------|
| Excellent | >3.5% | 90-100 | Highly relevant content, strong CTA |
| Good | 1.5-3.5% | 70-89 | In line with 2026 reports (Klaviyo 1.69%, MailerLite 2.09%, Brevo 2.27%) |
| Warning | 0.75-1.5% | 40-69 | Weak CTA, unclear value prop |
| Critical | <0.75% | 0-39 | Poor targeting, irrelevant content |

Automated flows run far higher: Klaviyo 2026 "good" flow click 5.58% (top 10%: 10.48%); Omnisend 2026 automations 4.66%. Score flows against those, not campaign bands.

### Click-to-Open Rate (CTOR) Thresholds

| Rating | CTOR | Score | Diagnosis |
|--------|------|-------|-----------|
| Excellent | >10% | 90-100 | Email content highly compelling |
| Good | 6-10% | 70-89 | Strong content, clear CTA (MailerLite 2026 median 6.81%) |
| Warning | 3-6% | 40-69 | Content misaligned with subject line |
| Critical | <3% | 0-39 | Bait-and-switch subject, weak body |

### Bounce Rate Thresholds

| Rating | Bounce Rate | Score | Diagnosis |
|--------|-------------|-------|-----------|
| Excellent | <0.5% | 90-100 | Healthy, clean list |
| Good | 0.5-1% | 70-89 | Minor cleanup needed |
| Warning | 1-2% | 40-69 | List hygiene required |
| Critical | >2% | 0-39 | Deliverability risk, clean list immediately |

### Unsubscribe Rate Thresholds

| Rating | Unsub Rate | Score | Diagnosis |
|--------|------------|-------|-----------|
| Excellent | <0.1% | 90-100 | Content matches expectations |
| Good | 0.1-0.3% | 70-89 | Normal attrition (MailerLite 2026 and Mailchimp medians 0.22%) |
| Warning | 0.3-0.5% | 40-69 | Content misalignment, frequency too high (Brevo 2026 average 0.46%) |
| Critical | >0.5% | 0-39 | Major content/frequency issue |

Gmail's Manage subscriptions view (since 2025-07) makes unsubscribing one tap from a sender list, so unsubscribes now partly replace silent disengagement; a clean one-click unsubscribe is better than a complaint.

### Spam Complaint Rate Thresholds

| Rating | Spam Complaint Rate | Score | Diagnosis |
|--------|---------------------|-------|-----------|
| Excellent | <0.01% | 90-100 | Clean sender reputation |
| Good | 0.01-0.05% | 70-89 | Minor complaints, monitor |
| Warning | 0.05-0.1% | 40-69 | Deliverability at risk |
| Critical | ≥0.1% | 0-39 | Above Gmail's target; stop and fix before the next send |

**Thresholds that matter:** Gmail asks senders to keep the Postmaster Tools spam rate **below 0.10%** and never reach **0.30%**. At or above 0.30%, Gmail withdraws mitigation support until the rate stays below 0.30% for 7 consecutive days. Yahoo's stated limit is 0.3%, measured on inbox-delivered mail. Treat 0.1% as the operating ceiling; 0.3% is never a target.

---

## Revenue Benchmarks

### Revenue and Conversion Metrics (sourced)

| Metric | Value | Source |
|--------|-------|--------|
| Placed-order rate, campaigns vs flows | 0.16% vs 2.11% | Klaviyo 2026 |
| Flow share of sends vs revenue | 5.3% of sends, ~41% of revenue | Klaviyo 2026 |
| Automation share of sends vs revenue | 2% of sends, 30% of revenue | Omnisend 2026 (2025 data) |
| Revenue per email, automation vs campaign | $3.41 vs $0.155 | Omnisend (updated 2026-09-10) |

The direction is consistent across reports: triggered flows (welcome, abandoned cart, browse, post-purchase, win-back) earn many times more per send than broadcast campaigns. Build flows before adding campaign volume.

### E-commerce Metrics (estimates)

| Metric | Average | Top 10% | Notes |
|--------|---------|---------|-------|
| Revenue per recipient (RPR), campaigns | $0.10-0.30 | ~$1.00 | Total revenue / total recipients |
| Abandoned cart recovery | 5-15% | 20-30% | % of carts recovered |
| Welcome series RPR | $0.50-1.00 | $2.50 | First 30 days |
| Win-back campaign RPR | $0.05-0.15 | $0.40 | Re-engagement |

---

## Sequence Benchmarks

Planning **estimates**; open figures are MPP-inflated. Judge sequences on click and conversion.

### Welcome Series

| Metric | Recommended | Top Performers | Notes |
|--------|-------------|----------------|-------|
| Number of emails | 4-6 | 5 | First 7-14 days |
| First email timing | Immediate | Within 5 min | Highest engagement moment |
| Open rate (Email 1) | 60-80% | 85%+ | Should be highest of all sends |
| Click rate (Email 1) | 15-25% | 30%+ | Set expectations, provide value |
| Unsubscribe rate | 0.1-0.3% | <0.1% | Early unsubs save costs |

**Welcome series structure:**
1. Immediate: Welcome, set expectations
2. Day 1: Quick win or first value delivery
3. Day 3: Education or use case
4. Day 7: Social proof or case study
5. Day 10: Feature highlight or upgrade path
6. Day 14: Final nudge or transition to regular cadence

### Nurture Campaigns

| Metric | Recommended | Notes |
|--------|-------------|-------|
| Email frequency | 1-2 per week | Balance engagement vs fatigue |
| Content mix | 80% value, 20% promotional | Educational content builds trust |
| Segment re-evaluation | Every 30 days | Move engaged to sales, disengaged to re-engagement |
| Re-engagement trigger | 90 days no click | Use clicks, not opens (MPP) |

### Abandoned Cart

| Metric | Recommended | Top Performers | Notes |
|--------|-------------|----------------|-------|
| Email 1 timing | 1 hour | 30-60 min | Strike while intent is hot |
| Email 2 timing | 24 hours | 12-24 hours | Reminder + incentive consideration |
| Email 3 timing | 72 hours | 48-72 hours | Final reminder + urgency/scarcity |
| Incentive timing | Email 2 or 3 | Email 2 | 10-15% discount or free shipping |
| Recovery rate | 5-15% | 20-30% | % of abandoned carts completed |

### Re-engagement

| Metric | Recommended | Notes |
|--------|-------------|-------|
| Trigger | 90 days no click | Opens are unreliable under MPP; use clicks, purchases, site activity |
| Series length | 2-3 emails | Over 7-14 days |
| Win-back rate | 5-15% | % of dormant subscribers who re-engage |
| Sunset policy | Suppress after 180 days no engagement | Improves deliverability; Apple requires pruning inactive subscribers and never reactivating suppressed addresses |

---

## Deliverability Benchmarks

### Sender Reputation Scores

Internal scoring scale (estimates), not a provider metric:

| Score Range | Rating | Diagnosis | Action |
|-------------|--------|-----------|--------|
| 90-100 | Excellent | Inbox placement >95% | Maintain practices |
| 70-89 | Good | Inbox placement 80-95% | Monitor engagement |
| 50-69 | Warning | Inbox placement 50-80% | Clean list, reduce frequency |
| <50 | Critical | Spam folder majority | Stop sending, rebuild reputation |

**Reputation data sources:**
- **Google Postmaster Tools:** spam rate and the compliance status dashboard (checks against Gmail sender guidelines; primary domains; about 24 h lag). API v2 is current (v1 turned down 2026-11-10). The Domain and IP Reputation dashboards are not in v2 and are being retired, so do not build scoring on them.
- **Microsoft SNDS** (new portal at substrate.office.com) and **JMRP** complaint feedback for Outlook.com.
- **Validity Sender Score** for IP reputation (third-party view).

### List Growth Benchmarks (estimates)

| Metric | Healthy Range | Warning Signs |
|--------|---------------|---------------|
| Monthly growth rate | 2-5% | <1% or >10% (buying lists) |
| List decay rate | 20-25% annually | >30% (poor engagement) |
| Organic signups | 80%+ of growth | <50% (purchased/scraped) |
| Double opt-in confirmation | 60-80% confirm | <50% (low-quality source) |

Purchased, rented, or appended lists violate Apple's iCloud bulk requirements outright and break consent rules under the Spam Act 2003 (Australia), GDPR/PECR and CASL.

---

## Mobile Benchmarks

### Device Usage (estimates)

| Device | % of Opens | % of Clicks | Notes |
|--------|------------|-------------|-------|
| Mobile (all) | 70-75% | 65-70% | Majority of engagement |
| Desktop | 20-25% | 25-30% | Higher conversion rate |
| Tablet | 5-8% | 5-8% | Declining usage |

Opens-by-client data over-counts Apple Mail because MPP pre-fetches; use click-by-device for layout decisions.

---

## Subject Line Benchmarks

| Metric | Recommended | Impact (estimate) |
|--------|-------------|-------------------|
| Character length | 30-50 characters | Optimal for mobile preview |
| Word count | 6-10 words | Balance clarity and intrigue |
| Emoji usage | 1 emoji (optional) | Small, industry-dependent |
| Personalization | First name or custom field | Positive when relevant |
| Urgency words | 1 per 10 emails | Overuse = spam |

---

## Preheader Text Benchmarks

| Metric | Recommended | Impact |
|--------|-------------|--------|
| Character length | 30-80 characters | Mobile displays 30-40, desktop 80-100 |
| Content strategy | Expand subject line, don't repeat | Adds context |
| First body sentence | State the point and the offer | AI summaries read the body |

Apple Intelligence summaries replace the preview text for unread mail when enabled, and Gmail AI Overviews summarize from the body. The preheader still shows elsewhere, but the first one or two body sentences now carry the message wherever a summary is shown.

---

## Testing Benchmarks

### A/B Test Minimums

| Metric | Minimum | Recommended | Notes |
|--------|---------|-------------|-------|
| Sample size per variant | 1,000 | 5,000+ | For statistical significance |
| Confidence level | 95% | 95-99% | Standard for marketing tests |
| Test duration | 24 hours | 3-7 days | Capture time-of-day variance |
| Winner improvement | +10% | +15%+ | Worthwhile to implement |
| Winner metric | Clicks | Conversions/revenue | Never pick winners on opens (MPP) |

**Common A/B tests by impact** (estimates):
1. Subject line: judge on click and conversion
2. CTA button: +5-20% click rate
3. Send time: small; judge on clicks
4. Personalization: +10-25% engagement
5. Copy framework: +15-40% conversion

---

## Frequency Benchmarks

| Audience Type | Recommended Frequency | Notes |
|---------------|----------------------|-------|
| B2C (promotional) | 2-4 per week | E-commerce, retail |
| B2C (newsletter) | 1 per week | Content, media |
| B2B (nurture) | 1-2 per week | Educational content |
| B2B (sales) | 2-3 per week | Active pipeline |
| Transactional | As needed | Order confirmations, etc. |

**Fatigue signals:**
- Unsubscribe rate >0.3% per email, or rising above the sender's own baseline
- Click rate declining week-over-week
- Spam complaints rising toward 0.1%

**Send times (estimates, test locally; adjust to the audience's time zone, e.g. AEST/AWST for Australia):**
- B2C: Tuesday-Thursday, 10am-2pm or 8pm-10pm
- B2B: Tuesday-Thursday, 8am-10am or 1pm-3pm
- E-commerce: Sunday evening (planning week), Thursday (pre-weekend)

---

## Scoring Methodology

When scoring campaign performance, use weighted averages. Open rate carries a small directional weight because of MPP.

**Critical Metrics (40%):**
- Deliverability (bounce <1%, spam complaints <0.1%): 20%
- Click rate vs benchmark: 20%

**High Priority (35%):**
- Conversion or revenue per email vs benchmark: 15%
- CTOR (content quality): 10%
- Open rate (directional, drops only): 10%

**Medium Priority (25%):**
- Unsubscribe rate: 10%
- Mobile optimization: 10%
- A/B testing evidence: 5%

If conversion data is unavailable, move its 15% to click rate.

**Score Calculation Example:**
```
Deliverability 80%      (20 * 0.80 = 16)
Click rate 70%          (20 * 0.70 = 14)
Conversion 75%          (15 * 0.75 = 11.25)
CTOR 85%                (10 * 0.85 = 8.5)
Open rate 90%           (10 * 0.90 = 9)
Unsub rate 95%          (10 * 0.95 = 9.5)
Mobile 100%             (10 * 1.00 = 10)
Testing 60%             (5 * 0.60 = 3)

Total Score: 16 + 14 + 11.25 + 8.5 + 9 + 9.5 + 10 + 3 = 81.25/100
```

**Score Bands:**
- 90-100: Excellent (top 10%)
- 75-89: Good (industry average)
- 60-74: Warning (needs optimization)
- <60: Critical (major issues)

---

## Anti-Patterns (Performance Killers)

Impacts are directional **estimates**.

| Anti-Pattern | Impact | Fix |
|--------------|--------|-----|
| All-caps subject | Lower engagement, spam signal | Sentence case |
| "Click here" CTA | Lower click rate, poor accessibility | Action-specific text |
| No mobile optimization | Large click-rate loss | Responsive design |
| Image-only email | Spam filtering risk; empty AI summary | Real HTML text, roughly 60/40 text-to-image |
| Purchased list | Complaints, traps, rejection (Apple rejects) | Organic opt-in only |
| No segmentation | Lower conversion | Segment by behavior |
| Point buried below the fold | AI summary misses it | Lead with the point |
| Picking winners on opens | Wrong decisions under MPP | Decide on clicks/conversions |

Use these benchmarks to set realistic goals, identify underperformers, and prioritize optimizations.

## Sources (checked 2026-12-02)

- https://www.brevo.com/blog/email-marketing-benchmarks/ (2026-05-27)
- https://www.mailerlite.com/blog/compare-your-email-performance-metrics-industry-benchmarks (2025-12-03)
- https://www.klaviyo.com/products/email-marketing/benchmarks
- https://www.klaviyo.com/uk/blog/email-marketing-benchmarks-open-click-and-conversion-rates (2026-10-15)
- https://www.omnisend.com/resources/reports/2026-ecommerce-marketing-report/
- https://www.omnisend.com/blog/email-marketing-benchmarks/ (updated 2026-09-10)
- https://www.constantcontact.com/blog/email-marketing-benchmarks/ (2026-11-23)
- https://www.getresponse.com/resources/reports/email-marketing-benchmarks
- https://mailchimp.com/resources/email-marketing-benchmarks/ (data as of Dec 2023)
- https://support.google.com/mail/answer/14229414
- https://support.google.com/mail/answer/16594218
- https://support.google.com/mail/answer/14668346
- https://senders.yahooinc.com/best-practices/
- https://support.apple.com/en-us/102322
- https://www.apple.com/legal/privacy/data/en/mail-privacy-protection/
- https://substrate.office.com/ip-domain-management-snds/SNDS
- https://blog.google/products-and-platforms/products/gmail/gmail-is-entering-the-gemini-era/ (2026-01-08)
- https://support.google.com/mail/answer/16845247
- https://blog.google/products-and-platforms/products/gmail/new-manage-subscriptions-unsubscribe/ (2025-07-08)

<!-- Updated: 2026-12-02 -->
