# Email Compliance Rules

This reference covers commercial email law in Australia (Spam Act 2003), the United States (CAN-SPAM, CCPA/CPRA), Canada (CASL), the UK (PECR, UK GDPR) and the EU (ePrivacy Directive, GDPR), plus RFC 8058 one-click unsubscribe. Apply the rules of the recipient's jurisdiction, and the sender's where the law reaches outbound mail. This is operational guidance, not legal advice.

---

## Spam Act 2003 (Australia)

**Jurisdiction**: Australia (messages with an Australian link: sent from Australia, by an Australian individual or organisation, or accessed in Australia)
**Applies To**: Commercial electronic messages (email, SMS, MMS, instant messages)
**Enforced By**: Australian Communications and Media Authority (ACMA)

### Core Requirements

1. **Consent**
   - Express consent (opt-in), or inferred consent from an existing relationship where the person would reasonably expect the message, or from a conspicuously published business address where the message relates to the person's role
   - The sender bears the burden of proving consent: keep records (who, when, how, what)
   - Address-harvesting software and harvested lists must not be used

2. **Identify the Sender**
   - Name of the individual or organisation that authorised the message
   - Contact details that stay accurate for at least 30 days after sending

3. **Functional Unsubscribe**
   - In every commercial message, clear and easy to use
   - Free; no login, password or extra personal information required
   - Works for at least 30 days after sending
   - Honoured within **5 working days**

### Exemptions (Designated Commercial Electronic Messages)
Purely factual messages, and certain messages from government bodies, registered charities, registered political parties and educational institutions (to current or former students), do not need consent or an unsubscribe. They still must identify the sender.

### Penalties and Enforcement
ACMA issues formal warnings, infringement notices and enforceable undertakings, and seeks civil penalties in the Federal Court. Recent penalties:
- Tabcorp $4,003,270 (June 2025)
- Betfair $871,660 (July 2025)
- Lululemon $702,900 (March 2026): more than 370k emails with no unsubscribe
- Latitude Finance $3.96M (April 2026)
- SpinTel $653,400 (November 2026): more than 32k emails without consent, some sent more than 5 business days after an unsubscribe

The Privacy Act's direct-marketing principle (APP 7) does not apply to commercial electronic messages covered by the Spam Act. No Spam Act amendment is in progress as far as checked.

### Validation Checklist
- ✅ Express or inferred consent, with records
- ✅ Sender name and contact details valid for 30 days
- ✅ Free unsubscribe, no login, works 30 days
- ✅ Unsubscribe honoured within 5 working days
- ❌ Purchased or harvested list
- ❌ No unsubscribe, or one that requires login or a fee
- ❌ Sending after an unsubscribe has had 5 working days to take effect

---

## CAN-SPAM Act (United States)

**Jurisdiction**: United States
**Applies To**: Commercial email messages
**Enforced By**: Federal Trade Commission (FTC)

### Core Requirements

1. **Accurate Header Information**
   - From/To/Reply-To must accurately identify sender
   - Routing information must be accurate
   - Domain name must belong to sender

2. **Non-Deceptive Subject Lines**
   - Subject must reflect email content
   - Examples of violations:
     - "Re: Your order" (when no prior order exists)
     - "Your account suspended" (when not true)
     - Subject completely unrelated to content

3. **Identify as Advertisement**
   - Must clearly identify commercial messages (subject or body)
   - Not required for transactional/relationship messages

4. **Physical Postal Address**
   - Valid physical postal address required
   - Can be street address, PO box, or private mailbox (PMB) registered with a commercial mail receiving agency (per USPS regulations)
   - Location: Typically in email footer

5. **Unsubscribe Mechanism**
   - Clear and conspicuous opt-out method
   - Must work for at least 30 days after email sent
   - Process opt-out within 10 business days
   - Cannot charge a fee, require information beyond email address and preferences, or require more than one page visit
   - Cannot require login to unsubscribe

6. **Third-Party Responsibility**
   - Sender responsible even if hired third party
   - Both advertiser and sender can be held liable

### Exemptions (Transactional/Relationship Emails)
- Order confirmations, account updates, warranty information
- Product recall notices, security alerts, transaction facilitation

### Penalties
- **Civil**: Up to $53,088 per violating email (penalties assessed after 2025-01-17; no 2026 inflation adjustment was made)
- **Criminal**: Aggravated violations (harvesting, spoofing) can result in imprisonment
- **No Cap**: Each separate email can be a separate violation

### Validation Checklist
- ✅ Accurate From/Reply-To headers
- ✅ Subject line matches content
- ✅ Physical postal address in footer
- ✅ Unsubscribe link present and functional
- ✅ Unsubscribe honored within 10 business days
- ❌ Deceptive subject line
- ❌ Missing physical address
- ❌ No unsubscribe mechanism
- ❌ Unsubscribe requires login/payment

---

## GDPR (European Union / UK)

**Jurisdiction**: EU/EEA member states (GDPR + ePrivacy Directive); UK (UK GDPR + PECR, as amended by the Data (Use and Access) Act 2025)
**Applies To**: Personal data of people in the EU/UK; electronic marketing to them
**Enforced By**: Data Protection Authorities; in the UK, the ICO

### Which Law Governs Marketing Email

- **Sending marketing email** is governed by the ePrivacy Directive (Article 13) as implemented in each member state, and in the UK by PECR. These set when consent is needed.
- **Handling the data** (lists, profiling, tracking) is governed by the GDPR / UK GDPR.
- The proposed EU ePrivacy Regulation was formally withdrawn (Official Journal, 2025-10-06). The Digital Omnibus proposal (2025-11-19) would change cookie and terminal-equipment consent rules; the Council agreed its position on 2026-10-21 and Parliament has not. **It is not law.**

### Legal Bases for Email Marketing

1. **Consent** (default for individuals)
   - Freely given, specific, informed, unambiguous; affirmative action (no pre-checked boxes)
   - As easy to withdraw as to give
   - Records kept: who, when, how, what they consented to

2. **Soft Opt-In** (existing customers)
   - Contact details obtained in a sale or negotiation of a sale
   - Marketing only the sender's own similar products or services
   - Opt-out offered at collection and in every message
   - UK only: registered charities may use a charity soft opt-in (PECR reg 22(3A)) for supporters who expressed interest or gave support, if the conditions are met

3. **B2B**
   - UK PECR: corporate subscribers (companies, LLPs, government bodies) can be emailed without consent, but the sender must be identified and an opt-out offered. Sole traders and some partnerships count as individuals.
   - EU: varies by member state; some (for example Germany) require prior consent for B2B email too
   - Processing still needs a GDPR basis (usually legitimate interest with a documented assessment)

4. **Contract** (Transactional Emails Only)
   - Order confirmations, shipping notifications, account-related messages

### UK Data (Use and Access) Act 2025
- Most data-protection and PECR changes commenced **2026-02-05**; all data-protection provisions were in force from 2026-06-19
- **PECR fines** now reach **£17.5m or 4% of global turnover** for breaches from 2026-02-05 (earlier breaches: old regime)
- Charity soft opt-in added (ICO email-marketing guidance updated 2026-04-28)
- Some analytics and functionality cookies no longer need consent; the ICO's storage-and-access guidance (finalised 2026-04-29) covers tracking technologies such as pixels

### Core Requirements

1. **Data Minimization**: collect only what is needed; delete when no longer needed
2. **Transparency**: privacy notice before/at collection, naming the controller and the purpose
3. **Individual Rights**: access, erasure, rectification, portability, restriction, and an absolute right to object to direct marketing (stop when asked)
4. **Data Security**: appropriate technical and organizational measures
5. **Breach Notification**: notify the DPA/ICO within 72 hours; notify individuals if high risk
6. **Data Processing Agreements**: required with email service providers (ESPs)

### Consent Requirements

**Valid Consent Must Be:** freely given (no bundling), specific (per purpose), informed, unambiguous (clear affirmative action), and withdrawable.

**Invalid Consent Examples:**
- Pre-checked boxes
- "By using our site, you consent to marketing emails"
- Bundled with terms and conditions
- Unclear language about data use

### Documentation Requirements
What data is collected, why, the legal basis, retention period, who it is shared with, and the date and method of consent.

### Penalties
- **GDPR Tier 1**: Up to €10M or 2% of global annual revenue (whichever is higher)
- **GDPR Tier 2**: Up to €20M or 4% of global annual revenue
- **UK GDPR**: Up to £17.5m or 4% of global turnover; PECR now the same ceiling
- **EU ePrivacy**: set by national law

### Validation Checklist
- ✅ Consent, soft opt-in, or (UK) corporate-subscriber B2B basis documented
- ✅ Privacy notice provided before data collection
- ✅ Consent records documented (who, when, what)
- ✅ Opt-out offered in every message
- ✅ Data processing agreement with ESP
- ❌ Pre-checked consent boxes
- ❌ No privacy notice
- ❌ Cannot provide consent records
- ❌ Difficult to withdraw consent

---

## CCPA/CPRA (California)

**Jurisdiction**: California, USA
**Applies To**: Businesses meeting thresholds (see below)
**Enforced By**: California Privacy Protection Agency (CPPA) and the Attorney General

### Applicability Thresholds (Any One)
- Annual gross revenues above $25 million (statutory figure; the CPPA adjusts it for inflation every two years)
- Buy, sell or share personal info of 100,000+ California consumers/households a year
- Derive 50%+ of annual revenue from selling/sharing personal info

### Core Consumer Rights
1. **Right to Know**: categories and specific pieces collected, sources, purposes, third parties
2. **Right to Delete**: with exceptions (complete transaction, detect fraud, legal obligations)
3. **Right to Opt-Out**: of sale/sharing; "Do Not Sell or Share My Personal Information" link; honor Global Privacy Control (GPC)
4. **Right to Correct** (CPRA)
5. **Right to Limit Sensitive Data Use** (CPRA)
6. **Right to Non-Discrimination**: no denial of service or different pricing for exercising rights (financial incentives allowed with notice)

### Regulations in Effect from 2026-01-01
The CPPA's regulations on risk assessments, cybersecurity audits and automated decision-making technology (ADMT) took effect 2026-01-01:
- Risk assessments apply from 2026-01-01; attestations due 2028-04-01
- ADMT significant-decision duties start 2027-01-01; advertising is excluded from "significant decision"
- Cybersecurity audit certifications due 2028-04-01 to 2030-04-01, by revenue

### Email Marketing Implications
1. **Notice at collection**: what is collected, why, retention, whether sold/shared
2. **Do Not Sell/Share link**: required if selling/sharing; honor within 15 business days, across browsers/devices for that consumer
3. **Data sale definition**: sharing with third parties for consideration, including some ESP and ad integrations; retargeting pixels may count as "sharing"

### Response Timeframes
- **Right to Know / Delete**: 45 days (extendable to 90)
- **Right to Opt-Out**: 15 business days

### Penalties
- **Civil**: $2,500 per violation; $7,500 intentional (statutory figures, CPI-adjusted every two years; confirm current amounts with the CPPA)
- **Data Breach**: statutory damages per consumer per incident (private right of action)

### Other US State Privacy Laws
Comprehensive state privacy laws (for example New Jersey from 2025-01-15 and Minnesota from 2025-07-31; Delaware, Maryland, Indiana, Kentucky and Rhode Island also in force) give opt-outs of sale and targeted advertising. They are not email-specific statutes, but they apply to list data and tracking.

### Validation Checklist
- ✅ Privacy notice provided before data collection
- ✅ "Do Not Sell or Share" link on website (if selling/sharing data); GPC honored
- ✅ Opt-out requests honored within 15 business days
- ✅ Verify consumer identity for know/delete requests
- ❌ No privacy notice
- ❌ Discriminate against consumers exercising rights

---

## CASL (Canada's Anti-Spam Legislation)

**Jurisdiction**: Canada
**Applies To**: Commercial electronic messages (CEMs) sent to or from Canada
**Enforced By**: Canadian Radio-television and Telecommunications Commission (CRTC)

### Core Requirements

1. **Express Consent Required (Opt-In)**
   - Explicit consent before sending; pre-checked boxes are not valid
   - Sender and purpose identified when consent is requested
   - Consent records kept (who, when, how)

2. **Implied Consent (Limited Duration)**
   - Existing business relationships: 2 years from last purchase/transaction
   - Existing non-business relationships: 2 years from membership/donation
   - Inquiries: 6 months from inquiry
   - Convert to express consent before implied consent expires

3. **Required Message Elements**
   - Sender identification (name, business name)
   - Contact information (mailing address, plus phone, email or web address)
   - Unsubscribe mechanism

4. **Unsubscribe Mechanism**
   - Functional for at least 60 days after the email is sent
   - Processed within 10 business days
   - No action required beyond a reply or a single webpage; no fee

### Penalties
- **Individuals**: Up to $1M CAD per violation (administrative monetary penalty)
- **Organizations**: Up to $10M CAD per violation
- **Private Right of Action**: never brought into force
- **Recent activity**: April-September 2025: 123 warning letters and one $50,000 penalty; October 2025-March 2026: 11 warning letters and 96 notices to produce

### Key Differences from CAN-SPAM
- CASL requires **opt-in** (CAN-SPAM is opt-out)
- CASL applies to messages sent **to** Canada (not just from)
- Implied consent has a **2-year expiry** (CAN-SPAM has none)

### Validation Checklist
- ✅ Express consent obtained and documented (or valid implied consent)
- ✅ Sender identification in message (name, address, contact info)
- ✅ Functional unsubscribe mechanism (works 60 days)
- ✅ Unsubscribe honored within 10 business days
- ❌ No consent obtained before sending
- ❌ Pre-checked consent boxes
- ❌ Implied consent expired (>2 years since last transaction)
- ❌ Unsubscribe mechanism non-functional

---

## RFC 8058: One-Click Unsubscribe

**Status**: IETF Proposed Standard (January 2017)
**Required By**: Gmail (bulk senders' marketing mail); Yahoo highly recommends the POST form and also accepts mailto; Outlook.com recommends unsubscribe but does not mandate RFC 8058
**Applies To**: Marketing/promotional emails from bulk senders; transactional mail is excluded

### Required Email Headers

```
List-Unsubscribe: <https://example.com/unsubscribe?id=UNIQUE_ID>
List-Unsubscribe-Post: List-Unsubscribe=One-Click
```

### Technical Requirements

1. **HTTPS URI Required**
   - `List-Unsubscribe` must contain an HTTPS URI (a mailto URI may be listed too, but cannot serve as the one-click target)
   - Use an opaque per-recipient identifier in the URI

2. **POST Request Support**
   - Endpoint must accept POST with body `List-Unsubscribe=One-Click`
   - Return 2xx on success

3. **DKIM Coverage**
   - DKIM signature must cover both `List-Unsubscribe` and `List-Unsubscribe-Post` (prevents header forgery)

4. **Processing Requirements**
   - Gmail: within 48 hours; Yahoo: within 2 days
   - No additional confirmation, login or authentication
   - Also keep a visible unsubscribe link in the body (Gmail and Yahoo require both)

Do not test a live one-click URL with POST: that unsubscribes the recipient. Check headers on a sent message instead.

### Gmail/Yahoo Enforcement
- Gmail: from November 2025, missing one-click unsubscribe or unsubscribes not honored within 48 hours cost the sender Gmail's delivery support and mitigation; authentication failures, not unsubscribe failures, draw the temporary and permanent rejections
- Gmail's "Manage subscriptions" sends the one-click request for the user; senders without one-click support get a redirect or a Block option instead
- Yahoo: unsubscribe enforcement since June 2024; honor within 2 days

### Validation Checklist
- ✅ Both headers present (List-Unsubscribe + List-Unsubscribe-Post)
- ✅ HTTPS URI (not HTTP or mailto only)
- ✅ Endpoint accepts POST requests and returns 2xx
- ✅ DKIM signature covers both headers
- ✅ Processes unsubscribe within 48 hours
- ❌ Missing List-Unsubscribe-Post header
- ❌ HTTP URI (must be HTTPS)
- ❌ DKIM doesn't cover headers
- ❌ Requires user login/confirmation

---

## Compliance Comparison Table

| Requirement | Spam Act (AU) | CAN-SPAM (US) | CASL (Canada) | UK PECR + UK GDPR | EU ePrivacy + GDPR | CCPA (California) | RFC 8058 |
|-------------|---------------|---------------|---------------|-------------------|--------------------|-------------------|----------|
| **Opt-in required** | Yes (express or inferred) | No (opt-out) | Yes (express or implied) | Yes for individuals; soft opt-in; not for corporate subscribers | Yes; soft opt-in; B2B varies by state | No (opt-out of sale) | N/A |
| **Sender ID / address** | Name + contact details valid 30 days | Valid postal address | Name, mailing address + phone/email/web | Identity + valid opt-out address | Identity + valid opt-out address | No | No |
| **Unsubscribe processing** | 5 working days | 10 business days | 10 business days | As soon as possible | As soon as possible | 15 business days (sale opt-out) | 48 h Gmail / 2 days Yahoo |
| **Unsubscribe must work for** | 30 days | 30 days | 60 days | Not fixed | Not fixed | N/A | N/A |
| **One-click unsub** | No | No | No | No | No | No | Yes (bulk senders) |
| **Data deletion** | No (Privacy Act separately) | No | No | Yes (erasure) | Yes (erasure) | Yes (delete) | No |
| **Consent records** | Yes (sender bears proof) | No | Yes | Yes | Yes | Recommended | No |
| **Penalties (max)** | Court civil penalties; recent up to $4.0M | $53,088 per email | $10M CAD per violation | £17.5m or 4% turnover | €20M or 4% revenue (GDPR) | $2,500 / $7,500 per violation (CPI-adjusted) | Delivery failure |

---

## Compliance by Email Type

### Transactional/Relationship Emails
- **Spam Act**: Purely factual messages are exempt from consent and unsubscribe; sender identification still required
- **CAN-SPAM**: Exempt from most requirements (headers must still be accurate)
- **CASL**: Quotes, transaction, warranty and account messages are exempt from consent but still need sender identification and an unsubscribe
- **UK/EU**: Contract basis; no marketing consent needed, but adding promotion makes it marketing
- **CCPA**: Allowed for transaction fulfillment
- **RFC 8058**: Not required

### Marketing/Promotional Emails
- **Spam Act**: Consent, identification, unsubscribe all apply
- **CAN-SPAM**: All requirements apply
- **CASL**: Express consent required (or valid implied consent within its window)
- **UK/EU**: Consent or soft opt-in (UK charities: charity soft opt-in)
- **CCPA**: Subject to all privacy rights
- **RFC 8058**: Required for Gmail bulk senders

### B2B Cold Outreach
- **Spam Act**: Inferred consent only from a conspicuously published address and a message relevant to the recipient's role; otherwise consent needed
- **CAN-SPAM**: Allowed (must have opt-out)
- **CASL**: Requires consent (implied consent from published addresses or existing relationships only)
- **UK PECR**: Allowed to corporate subscribers with identification and opt-out; not to sole traders without consent
- **EU**: Depends on member state; document a legitimate interest assessment for the data processing
- **RFC 8058**: Required if bulk volume

---

## Geographic Compliance Strategy

### Australian Audience
- Spam Act compliance required: consent records, sender identification, unsubscribe within 5 working days
- Do not use purchased or harvested lists
- Watch ACMA enforcement: recent penalties target missing unsubscribes and sending after opt-out

### US-Only Audience
- Comply with CAN-SPAM (minimum)
- Add RFC 8058 if bulk sender
- California and other state-law consumers: privacy notices, sale/sharing opt-outs, GPC

### Canadian Audience
- CASL compliance required (opt-in, not just opt-out)
- Track implied consent expiry dates (2 years from last transaction)
- Include sender identification and contact info in every email

### UK and EU Audience
- PECR (UK) or national ePrivacy law (EU) for when you may send; GDPR / UK GDPR for the data
- Consent or soft opt-in; keep records; DPA with the ESP
- UK: PECR fines up to £17.5m or 4% for breaches from 2026-02-05

### Global Audience
- Apply the strictest rules each segment needs: consent (AU, CA, UK, EU), the shortest unsubscribe window (5 working days in AU), sender identification and postal address
- Segment by region for consent rules
- Unified privacy policy covering all jurisdictions
- RFC 8058 for bulk senders

---

## Common Compliance Violations

### High-Risk Violations
1. **No unsubscribe link** - Violates every regime above
2. **Sending after unsubscribe** - Spam Act (5 working days), CASL and CAN-SPAM (10 business days)
3. **No consent** - Spam Act, CASL, PECR/ePrivacy violation
4. **Deceptive subject lines** - CAN-SPAM violation, FTC enforcement
5. **No physical address / sender identification** - CAN-SPAM, CASL, Spam Act
6. **Pre-checked consent boxes or purchased lists** - Spam Act, CASL, GDPR
7. **No privacy notice** - GDPR/CCPA violation

### Medium-Risk Violations
1. **Slow unsubscribe processing** - over 48 h for Gmail bulk senders
2. **Unsubscribe requires login** - Spam Act and CAN-SPAM violation
3. **No consent documentation** - Spam Act, CASL and GDPR enforcement risk
4. **Missing RFC 8058 headers** - Delivery issues with Gmail and Yahoo

### Low-Risk Issues
1. **Unsubscribe link hard to find** - Bad practice; may fail "clear and conspicuous"
2. **Vague privacy notice** - Legal but not best practice
3. **No data processing agreement** - GDPR risk if audited

---

## Compliance Monitoring Checklist

### Pre-Send Validation
- [ ] Sender identification and contact details (all regimes); postal address (CAN-SPAM, CASL)
- [ ] Unsubscribe link present and functional
- [ ] Subject line matches content
- [ ] List-Unsubscribe headers (bulk senders)
- [ ] DKIM covers RFC 8058 headers
- [ ] Consent records available (Spam Act, CASL, UK/EU)
- [ ] Privacy notice provided (GDPR/CCPA)

### Post-Send Monitoring
- [ ] Unsubscribes honored within the shortest applicable window (48 h Gmail; 5 working days AU)
- [ ] Consent withdrawal processed
- [ ] Data deletion requests fulfilled
- [ ] Complaint rate under 0.1%
- [ ] No spam trap hits

### Quarterly Audits
- [ ] Review consent documentation and CASL implied-consent expiries
- [ ] Update privacy notices if practices change
- [ ] Verify ESP data processing agreements
- [ ] Test all unsubscribe mechanisms (GET the page; never POST to a live one-click URL)
- [ ] Review list hygiene practices

---

## Sources (checked 2026-12-02)

- Australia: https://www.acma.gov.au/avoid-sending-spam ; https://www.acma.gov.au/articles/2025-06/tab-penalised-4-million-spamming-vip-customers ; https://www.acma.gov.au/articles/2025-07/betfair-pays-871k-vip-customer-spam-breaches ; https://www.acma.gov.au/articles/2026-03/lululemon-penalised-702k-spam-breaches ; https://www.acma.gov.au/articles/2026-04/latitude-finance-pays-396m-more-spam-breaches ; https://www.acma.gov.au/articles/2026-11/spintel-pays-653k-penalty-spamming-former-customers ; https://privacymatters.dlapiper.com/2026/09/australia-privacy-reform-consultation-draft-outlines-proposed-next-steps/ (secondary)
- US: https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business ; https://www.federalregister.gov/documents/2025/01/17/2025-01361/adjustments-to-civil-penalty-amounts ; https://www.federalregister.gov/documents/2026/09/15/2026-18853/civil-penalty-inflation-adjustments ; https://cppa.ca.gov/regulations/ccpa_updates ; https://cppa.ca.gov/announcements/2025/20250923.html ; https://www.njconsumeraffairs.gov/ocp/Pages/NJ-Data-Privacy-Law-FAQ.aspx ; https://www.revisor.mn.gov/statutes/2025/cite/325M.10 ; https://www.multistate.us/insider/2026/2/4/all-of-the-comprehensive-privacy-laws-that-take-effect-in-2026 (secondary)
- Canada: https://www.crtc.gc.ca/eng/internet/pub/20250930.htm ; https://crtc.gc.ca/eng/internet/pub/20260331.htm
- UK: https://www.legislation.gov.uk/ukpga/2025/18/introduction ; https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/02/statement-on-the-commencement-of-the-data-use-and-access-act-duaa ; https://ico.org.uk/about-the-ico/media-centre/news-and-blogs/2026/04/charities-given-new-flexibility-to-contact-supporters-under-data-law-change/ ; https://ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/guidance-on-the-use-of-storage-and-access-technologies/
- EU: https://eur-lex.europa.eu/eli/C/2025/5423/oj/eng ; https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=celex%3A52025PC0837 ; https://www.consilium.europa.eu/en/press/press-releases/2026/10/21/digital-rulebook-council-agrees-position-to-simplify-data-protection-privacy-and-cyber-reporting-rules/
- Mailbox providers: https://support.google.com/a/answer/81126 ; https://support.google.com/mail/answer/14229414 ; https://support.google.com/mail/answer/15621070 ; https://senders.yahooinc.com/best-practices/ ; https://techcommunity.microsoft.com/blog/microsoftthreatprotectionblog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730
