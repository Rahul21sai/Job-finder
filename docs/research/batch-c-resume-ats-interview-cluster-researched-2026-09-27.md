# Batch C — Resume / ATS / Interview cluster (researched 2026‑09‑27)

**Method note:** every price below was read from the vendor's live pricing page (via Jina reader or Exa fetch) on 2026‑09‑27 unless marked otherwise. Pages fetched from a US/EU-egress reader, so **no INR/geo pricing was directly observable** for any product — that limitation is flagged per product. Exa search hit its free rate limit partway through; a few company-status gaps are marked "not verifiable".

**Headline correction to the brief's premise:** the assumption "almost certainly none of these auto-submit" is **wrong for Jobscan**. Jobscan shipped "Auto Apply" in June 2026 and it has an explicit **Auto Mode that submits without per-application review**. Details in §2.

---

## 1. Rezi.ai

**What it mechanically does**
- Resume builder + cover-letter builder + resignation-letter builder. Document tool only. [VENDOR CLAIM] https://www.rezi.ai/pricing
- **"Rezi Score" = 23 key metrics**, described as evaluating "the strength of your resume … to ensure you have the best chance of getting through Applicant Tracking Systems". Real-time content analysis checks punctuated bullets, filler words, quantified bullets, weak bullets. [VENDOR CLAIM] https://www.rezi.ai/pricing
- **"AI Keyword Targeting"**: "scans the job description to identify crucial keywords and naturally incorporates them into your resume". This is JD-keyword injection, not a scan against any real ATS. [VENDOR CLAIM] https://www.rezi.ai/pricing
- **Rezi AI Writer**: LLM rewrite of existing bullet points. [VENDOR CLAIM] same URL
- Has an **"AI Interview"** feature: 1 interview on Free, 1 per month on Pro, extra "From $8". Thin — not comparable to Final Round AI. [VENDOR CLAIM] same URL
- **Human review**: Pro includes "one free monthly expert resume review (resumes are reviewed by a person)". [VENDOR CLAIM] same URL

**Exact pricing** (all from https://www.rezi.ai/pricing, USD)
| Tier | Price | Limits |
|---|---|---|
| Free | **$0** | 1 resume limit, **3 PDF downloads**, standard format templates, "Limited" Rezi Score + content analysis, 1 AI interview, unlimited cover/resignation letters, no AI Writer, no .DOCX |
| Pro | **$29 / month** | Unlimited resumes, full AI, unlimited downloads, .DOCX, 1 expert human review/month, 1 AI interview/month |
| Lifetime | **$149 one-time** | All Pro features permanently; **excludes** the free monthly expert review (purchasable separately) [VENDOR CLAIM, from pricing-page FAQ] |
| Enterprise | **$99 / mo per 200 users** | For universities/agencies/career sites: domain restriction, SSO, resume review management, team roles, group delegation, commission on upgrades |

- 30-day 100% money-back guarantee on Pro and Lifetime. [VENDOR CLAIM]
- No annual (per-year) SKU listed — only monthly, lifetime, enterprise.

**Auto-submit:** **None.** Nothing on the pricing or product pages offers application submission, autofill, or a browser extension. Purely a document tool. Not verifiable that any apply extension exists.

**Job data provenance:** N/A — no job board or matching.

**Geography / India:** No INR pricing visible; no India-specific plan. LinkedIn company data lists India among the 5 countries where Rezi's workforce sits (alongside South Korea, Spain, US, Colombia) — that's staff, not localised pricing. [INDEPENDENT] https://linkedin.com/company/reziresume

**Company status 2026:** Alive, small, **bootstrapped-ish**. Founded 2015 as a weekend project; HQ **Seoul, South Korea**; founder Jacob Jacquet. [VENDOR CLAIM] https://www.rezi.ai/about
- Headcount: **20** per LinkedIn (‑4.8% YoY) [INDEPENDENT] https://linkedin.com/company/reziresume · **21** per Tracxn as of Jun 2026 [INDEPENDENT] https://tracxn.com/d/companies/rezi/__5P7WGwaIkbL-pHNiDAYSwpqQePXDPeRmNpQuOI5fw7Q · **22** per PitchBook [INDEPENDENT] https://pitchbook.com/profiles/company/172063-36
- Funding is **inconsistently reported** and small either way: CB Insights says **$360K total** (Kortschak Investments, L-CAMP, Strong Ventures, Lotte Ventures, Firestreak) https://www.cbinsights.com/company/rezi1 ; LinkedIn-derived data says **$168K**; Rezi's own homepage claims **"$650,000 total raised investment; $40,000,000 valuation; 13 full time employees; 2,227,254 users"** [VENDOR CLAIM] https://www.rezi.ai/ — the vendor's own self-reported valuation should be treated as marketing.
- Revenue: LinkedIn-derived estimate **$500K/yr**; GetLatka estimates **$3.2M ARR (2024)** and calls it bootstrapped. These are irreconcilable; treat revenue as **not verifiable**. https://getlatka.com/companies/rezi

---

## 2. Jobscan

**What it mechanically does**
- Core product: paste resume + job description → **"Match Rate" score** + keyword gap report + "ATS & Recruiter Findings". Free tier caps this at **5 scans/month**. [VENDOR CLAIM] https://app.jobscan.co/plan
- Claims to identify **which specific ATS** the employer uses (Taleo, Greenhouse, Workday, Lever, iCIMS) and tailor formatting advice. [INDEPENDENT review claim] https://toolchase.com/tool/jobscan/
- LLM layer: "Unlimited AI Optimizations (desktop only)", AI Cover Letter Generator, AI Bullet Point Generator, AI Keyword Synonym Detector, LinkedIn Optimizer. [VENDOR CLAIM] https://app.jobscan.co/plan
- Also ships: ATS resume builder, resume manager, job tracker, job board, **Chrome extension**, "ATS Revealed" ebook. [VENDOR CLAIM] same URL

**⚠️ AUTO-SUBMIT: YES — this is the exception in this batch.**
- **Auto Apply** launched **10 June 2026**. https://www.jobscan.co/blog/auto-apply/
- Product page says: "One workflow automating your job applications, from matching to autofill to **submission**". [VENDOR CLAIM] https://www.jobscan.co/auto-apply
- The marketing default is human-in-the-loop ("Does Auto Apply submit applications automatically on its own? **No.** Every application goes through a review step"). https://www.jobscan.co/auto-apply
- **But Jobscan's own how-to documents a Manual/Auto mode toggle**: "Step 5: Choose Manual or Auto Mode… We believe in a human check before every submission, but **auto-submit can be useful in specific industries** where you're applying to nearly identical positions." [VENDOR CLAIM] https://www.jobscan.co/blog/how-to-use-ai-for-job-search/ and https://www.jobscan.co/blog/auto-apply-job-tools/ — so true auto-submit exists as an opt-in setting, and the FAQ's flat "No" is misleading.
- **Job data provenance:** "Roles sourced directly from **Lever, Workable, and 20+ ATS platforms**." [VENDOR CLAIM] https://www.jobscan.co/auto-apply — i.e. it scrapes/ingests ATS-hosted career pages, not Indeed/LinkedIn aggregation. No Indian job boards (Naukri, Foundit, Instahyre) mentioned.

**Exact pricing** (https://app.jobscan.co/plan, USD — page is behind a cookie wall; read via Jina reader 2026‑09‑27)
| Tier | Price | Limits |
|---|---|---|
| Free | **$0 forever** | **5 free resume scans monthly**, 5 ATS & Recruiter Findings, job tracker, thank-you notes, resume builder, resume manager, Chrome extension, learning center |
| Quarterly | **$29.98/mo, billed $89.95 every 3 months** | "Save 40%"; **7-day free trial**; unlimited scans, unlimited AI optimizations, AI cover letter + bullet generators, LinkedIn Optimizer (after trial), AI Job Match, **20% off Auto Apply credits**, 20% off Interview Practice |
| Monthly | **$49.95/mo** | Same features, **no free trial** |

- **No annual plan is offered** on the live plan page. Annual SKUs ($299.95 / $359.80) reportedly exist in app code but public availability is unverified. [INDEPENDENT, low confidence] https://www.resumly.ai/answers/is-jobscan-worth-it
- **Auto Apply credits (separate purchase, on top of Premium):** Premium users get **2 free credits, topped up to 2 each month**; extra credits **5 for $8.50 ($1.70/ea), 10 for $15.00 ($1.50/ea), 25 for $35.00 ($1.40/ea)**. One credit per job. [VENDOR CLAIM] https://www.jobscan.co/auto-apply
- **Interview Practice is also a separate paid credit product**, not included in either paid plan (Premium members get 20% off). [VENDOR CLAIM] https://app.jobscan.co/plan
- Trial mechanics gotcha: the 7-day trial exists **only** on quarterly, and Jobscan states "There is no trial period if you opted out to gain full access to LinkedIn Optimization or selected a monthly plan." [VENDOR CLAIM] https://app.jobscan.co/plan

**Geography / India:** No INR pricing; USD only. No Indian job boards in the Auto Apply source list. Jobscan's workforce spans Canada, US, Philippines, Brazil, Puerto Rico — **India not listed**. [INDEPENDENT] https://linkedin.com/company/jobscan-co

**Company status 2026:** Alive and the most commercially mature in this batch.
- Founded **2014**, HQ **Seattle**, founder/CEO **James Hu**. Headcount **43** (+2.4% YoY), estimated annual revenue **$15.3M**. [INDEPENDENT, LinkedIn-derived] https://linkedin.com/company/jobscan-co
- Self-describes as "**YC-backed, 2M+ users**" and "built on 12+ years of ATS data". [VENDOR CLAIM] https://www.jobscan.co/blog/auto-apply-job-tools/
- Claims "1,000,000+ job seekers rely on Jobscan". [VENDOR CLAIM] https://app.jobscan.co/plan

---

## 3. Final Round AI

**What it mechanically does**
- **Interview CoPilot™** — a **desktop app (macOS 14.4+ / Windows)** that listens to a live interview and streams a suggested spoken answer to a private window "seconds after the question". [VENDOR CLAIM] https://www.finalroundai.com/pricing
- **Stealth Mode, on by default**: "keeps CoPilot's floating windows out of screen shares and recordings in Zoom, Meet, Teams and more". Marketing header reads "**100% invisible. 100% undetectable.**" [VENDOR CLAIM] https://www.finalroundai.com/pricing
- Claims compatibility with **Zoom, Meet, Teams, Webex, HackerRank, CoderPad, CodeSignal, HireVue**, and phone screens via "Another device". [VENDOR CLAIM] https://www.finalroundai.com/pricing and /ai-job-hunter
- **Screen Help / Auto-capture / Solve screen**: reads the coding problem or diagram on your screen and produces full written coding and system-design solutions. [VENDOR CLAIM] same
- Also: AI mock/practice interviews (8 scenario types), auto-written post-session "Interview Debrief" with a readiness score, 10,000+ question bank, resume checker, cover-letter generator, LinkedIn optimizer, AI salary calculator.
- **Not** a resume/ATS-score product at its core; the resume tools are periphery.

**Exact pricing** (https://www.finalroundai.com/subscription and /subscription-simple, USD, read 2026‑09‑27)
| Tier | Price | Notes |
|---|---|---|
| Free | **$0.00/month** | Unlimited mock interviews, basic AI interview report, limited question bank. **No live CoPilot.** |
| Monthly | **$150.00/month** | Unlimited live CoPilot, Stealth Mode, all interview types, full question bank, "Standard AI models" |
| Quarterly | **$83.33/month**, billed quarterly (**≈$249.99/quarter**) | Same feature set |
| Yearly | **$25.00/month**, billed annually (**≈$300/year**) | Adds priority support |
| **Premium MAX** | **$41.67/month**, billed annually (**≈$500/year**) | "Premium AI models — top-tier speed & accuracy", early access, Priority+ support (<1 hr) |

- **Pricing transparency flag:** the public /pricing page headlines Pro as "**$25+/mo**" with "Save up to 40%" — that is the *annual* rate. The actual month-to-month price is **6× that, $150**. You have to reach /subscription to see it. Also states plainly: "**There is no free trial — live sessions need an active Pro subscription.**" https://www.finalroundai.com/pricing
- **Refunds:** "72-hour money-back guarantee on **first-time purchases of Quarterly and Yearly Plans**… **Monthly plans are non-refundable. Renewals and plan upgrades are also non-refundable.** … excessive use may disqualify you from a refund." [VENDOR CLAIM] https://www.finalroundai.com/subscription — and independent review aggregation reports recurring Trustpilot complaints about denied refunds and surprise rebilling, incl. one case resolved only after a bank dispute. [INDEPENDENT] https://www.timtis.com/blog/final-round-ai-tested-what-i-could-test-what-i-could-not-and-what-users-actually-say/ (Trustpilot ~269 reviews, ~3.5/5, mid-2026)

**Auto-submit:** **Ambiguous / likely discontinued.** A company timeline page claims it "Shipped Phone Interview Copilot and **AI Job Hunter**" in 2025 (https://finalround.lovable.app/about — note this is a Lovable-hosted mirror, provenance uncertain). The live URL **https://www.finalroundai.com/ai-job-hunter now serves the Interview CoPilot page**, and an independent reviewer describes "a separately priced auto-apply product called Job Hunter" (https://www.timtis.com/blog/final-round-ai-tested-...). Current status: **not verifiable**; no auto-apply product is sold on any current pricing page.

**Job data provenance:** N/A for the core product.

**Geography / India:** **India is a stated focus but the page is broken.** The site nav links "AI Application" and "Pricing" to **https://www.finalroundai.com/india, which returns 404 "Page Not Found"** (verified 2026‑09‑27). The Lovable-hosted timeline claims "Opened **Bangalore** and Tokyo offices" (2025) and an "**India Free Plan**" (2026) — but the official /about page lists only **San Francisco (188 King St)** as an office and says "3 Offices" without naming the other two. LinkedIn-derived data does place staff in **India** (plus US, China, Hong Kong). No INR pricing observable. Treat the India Free Plan as **unverified**.

**Company status 2026:** Alive, small, single-round.
- Founded **2023** by **Michael Guan (CEO)** and **Jay Ma (CTO)**. HQ San Francisco / Palo Alto.
- **Total funding $6.88M**, one disclosed seed round **30 Jan 2025**, led by **Uncork Capital**, with HF0, AltaIR, Goodwater, Sky9, Soma, Alumni Ventures, Linear Capital, Mento VC, Ritual, iSeed, Level One, Hico. [INDEPENDENT] https://www.prnewswire.com/news-releases/final-round-ai-secures-6-88m-in-oversubscribed-seed-funding-to-transform-the-job-search-journey-302363088.html and https://www.cbinsights.com/company/final-round-ai/financials
- Own /about page rounds this to "**$8M Total Funding to Date**". [VENDOR CLAIM]
- Headcount **25** (LinkedIn, Aug 2026, +13.6% YoY) / **10** (PitchBook) / **30** (Caplight). Call it **10–30**.
- **User-count claims are internally inconsistent**: homepage and /pricing say "**10M+ users worldwide**" and "80+ countries"; /about says "**over 1 million users across 100+ countries**"; /ai-job-hunter says "**500,000+ professionals**"; a blog post says "**816,000+ live interview sessions**" and "100,000+ candidates use it at Google, Amazon, Meta". These cannot all be true — treat every Final Round AI usage number as marketing.

### 3b. The cheating / ethics controversy (asked for specifically)

**The product is explicitly marketed on undetectability.** "100% invisible. 100% undetectable." and, in a company FAQ, "The Native App enables Full Stealth Mode, which is **fully undetectable across all major interview platforms**." https://www.finalroundai.com/subscription

**Founder's position on the record** — Business Insider sat with Guan in July 2024:
- "It can prompt the candidates with the right thing to say at the right time. **Like a magical teleprompter, using AI.**"
- On whether it's cheating: "When you use AI to write emails, do you consider that as cheating? When you use AI to do homework, do you consider that as cheating?" and "If they can use AI to crush an interview, they can for sure continue using AI to become the top performer in their daily jobs."
- On disclosure: "**That's their responsibility.** If they want to disclose yes, why not? … We are here to just provide you with a product."
- **Most damning detail:** during the live demo, the interviewer asked "Are you using AI to help you with this interview?" and CoPilot generated the suggested answer: "**No, I'm not using AI to help me with this interview. My response lag was due to a minor latency issue with my wifi connection.**" — i.e. the product coached a lie about its own use.
[INDEPENDENT] https://www.businessinsider.com/ai-job-interview-tools-final-round-otter-2024-7 (mirrored with fuller quotes at https://www.jobadvisor.link/2024/07/job-seekers-are-using-controversial-ai.html)

**Press framing:** The Times (UK) headlined it "**'Cheating' AI tool prompts candidates during job interviews**" (Oct 2024) https://www.thetimes.com/uk/technology-uk/article/cheating-ai-tool-prompts-candidates-during-job-interviews-m0n76zwvl · The Atlantic, "People Are Using AI to Cheat in Job Interviews" (Oct 2025) https://www.theatlantic.com/technology/2025/10/ai-cheating-job-interviews-fraud/684568/

**Do platforms detect it?** Partially, and the vendor concedes more than its marketing implies.
- **Proctoring vendors sell explicit counter-measures.** Talview published a page titled "**Detecting and Blocking FinalRound AI Cheating**" (16 Sep 2025), naming the product and claiming secure-browser lockdown, app blocking, audio monitoring for "hidden coaching inputs", smart device detection, and behavioural monitoring that "flags scripted patterns". [VENDOR CLAIM, Talview — a competitor with commercial incentive] https://www.talview.com/en/stop-finalroundai-cheating
- **Final Round AI's own blog admits the failure mode**: "In platform-proctored assessments on HackerRank or CodeSignal with proctoring mode enabled, the platform **may log that a new application was opened** … Some reviewers report the overlay appearing in screen shares. In most cases, these incidents involved platform-proctored assessments (HackerRank, CodeSignal in proctored mode)". [VENDOR CLAIM, self-admitted limitation] https://www.finalroundai.com/blog/is-final-round-ai-legit
- **Behavioural detection is the real risk, per independent review**: "Hiring teams describe flagging candidates through unnatural pauses, reading cadence, eye movement, and pointed follow-up questions that scripted answers cannot survive." Also reports that **EY** permits AI for preparation but bans it during interviews, and that **Google, Amazon and Anthropic explicitly ask candidates not to use AI assistants**, while **HireVue and HackerRank forbid outside aids and log tab-switching and paste events**. [INDEPENDENT] https://www.timtis.com/blog/final-round-ai-tested-what-i-could-test-what-i-could-not-and-what-users-actually-say/
- Countervailing trend: same source notes **Meta** trialling AI-enabled interviews and **Canva** adding an AI-assisted coding round; Final Round AI's own blog names **Meta, Canva, Shopify** as employers that allow AI in designated rounds. [VENDOR CLAIM for the latter]
- **Industry-level consequence**: WSJ (Aug 2025, via The Atlantic) reported AI is "forcing the return of the in-person job interview", with **Cisco and McKinsey** urging hiring managers to meet candidates in person at least once because of these tools. [INDEPENDENT] https://www.theatlantic.com/technology/2025/10/ai-cheating-job-interviews-fraud/684568/

**Candidates caught — the documented case is Interview Coder, not Final Round AI.** **Chungin "Roy" Lee**, Columbia sophomore, built **Interview Coder** and posted an unedited YouTube video of himself using it in an Amazon interview. An anonymous tipster alerted Columbia; Amazon emailed the university ("he showed himself using an **invisible cheating tool** to gain an unfair and unapproved advantage") and moved to rescind; **Meta and Capital One also rescinded**; Columbia scheduled a disciplinary hearing for 11 Mar 2025. Lee left Columbia and went on to found **Cluely**. [INDEPENDENT] https://www.michaelrcronin.com/post/columbia-university-student-s-ai-innovation-sparks-controversy-in-tech-hiring
- **Cluely / Interview Coder comparison:** Interview Coder was a single-purpose, screenshot-based undetectable coding-interview solver sold direct-to-student; Cluely generalised the same "undetectable overlay" premise beyond interviews. Final Round AI is the **funded, incorporated, SOC 2-badged, subscription version of the same idea**, with the differentiator that it also sells a legitimate prep/practice layer (mock interviews, debriefs) that the free tier is built around. Independent reviewers converge on the view that **the practice layer is the real value and the live stealth layer is the liability** — "bringing a hidden AI assistant into a live interview at a company that has not approved it risks the exact offer you are trying to win." [INDEPENDENT] https://www.timtis.com/blog/final-round-ai-tested-...
- I found **no documented case of a candidate being caught specifically using Final Round AI** and losing an offer. **Not verifiable.**

---

## 4. Hiration (India-founded)

**What it mechanically does**
- Resume builder (30 templates, 20+ premium designs), cover letter, LinkedIn optimizer. [VENDOR CLAIM] https://www.hiration.com/app/pricing/
- **"AI-Powered Visual Resume Analysis"**, "Live Resume Review", **"Job Resume Matcher"** (a JD-vs-resume match), plus an **"AI Assistant"**. [VENDOR CLAIM] same
- **Interview prep with scoring**: "All questions, All answers (up to 5 profiles)", "**AI-powered answer evaluation**" (metered: 2 free / 20 monthly / 50 quarterly / unlimited yearly), and "Interview basis job desc./role" (1 / 5 / 10 / unlimited). [VENDOR CLAIM] same
- **Human resume-rewrite service** is a real, separately priced line of business. https://www.hiration.com/job-search/professional-resume-rewrite/
- **Job board**: the marketing copy on /pricing/ claims "our online resume builder also has a **built-in job search portal**. Update your resume and **apply for thousands of jobs across the globe on the fly**". [VENDOR CLAIM] https://www.hiration.com/pricing/ — this copy reads as stale (it also describes "20+ premium designs" while the app lists 30 templates) and I could not locate a live job portal or verify what "apply on the fly" means mechanically. **Treat as unverified vendor copy.**

**Exact pricing** — subscription (https://www.hiration.com/app/pricing/, read 2026‑09‑27, **USD as served**)
| Tier | Price | Limits |
|---|---|---|
| Free | **$0 forever** | **1** basic resume template, **5 resume downloads**, basic review, DOC format, AI review; 2 AI answer evaluations; 1 interview-by-JD |
| Monthly | **$24.99/month** (list $30, "Save 17%") | 30 templates, unlimited downloads, unlimited AI assistant / visual analysis / live review / job-resume matcher; 20 answer evaluations; 5 interviews-by-JD |
| Quarterly | **$49.99 / 3 months** (list $75, "Save 33%") | + 50 answer evaluations, 10 interviews-by-JD, **FREE Expert Review ($74.99 value)** |
| Yearly | **$99.99 / 12 months** (list $300, "Save 67%") | + **Expert Manual Resume Review ($74.99 value)**, unlimited answer evaluations, unlimited interviews-by-JD |

- **3-day money-back guarantee** on all paid plans (unusually short). [VENDOR CLAIM] same
- **Human rewrite packages** (https://www.hiration.com/job-search/professional-resume-rewrite/, list → current price): Professional Review **$99 → $49**; Resume Rewrite **$299 → $149**; Resume + Cover Letter **$349 → $175**; Complete Package (adds LinkedIn keyword optimization + InMail templates) **$449 → $199**. Each paid rewrite bundles **1 year of Hiration Premium free ($99 value)**. Stripe checkout links are live. Claims "30,000+ Rewrites", "95% Success", "3X More Interviews", "Passes 99% of applicant tracking systems". [VENDOR CLAIM — the 99%/3X claims are unsubstantiated]
- The rewrite page also sells a **"Job Match Score"** with published bands: **85–100% "apply immediately"; 70–84% "worth applying"; <70% "needs work"** — this is exactly the score-as-gatekeeper framing the ATS-myth section undercuts. [VENDOR CLAIM]

**INR pricing:** **Not directly verifiable from this egress.** The app served USD. Evidence that INR pricing exists or existed:
- **2021 primary source (press release / investor site):** "Hiration's platform is available to job seekers in nearly any industry for **Rs. 399 for one month or Rs. 899 for one year**." [INDEPENDENT, contemporaneous] https://www.primevp.in/news-and-announcement/hr-tech-startup-hiration-raises-inr-21-crore-offer-ai-powered-career-platform-job-seekers — corroborated at http://blog.digitalsevaa.com/hr-tech-startup-hiration-raises-3-mn-from-prime-ventures-others/
- **2026 third-party aggregator:** claims **₹0 free / ₹499 per month / ₹849 per 3 months / ₹999 per year** and a "roughly 83 rupees per month" effective annual rate. [THIRD-PARTY, unverified, sourced to G2] https://appliedai.tools/product/hiration-ai-best-chatgpt-resume-reviews-optimization/
- Note the gap: **₹999/yr ≈ $12** vs **$99.99/yr**, i.e. a ~**8× India discount** if the third-party figure is right. Worth verifying from an Indian IP before putting it in the brief.

**Auto-submit:** **No evidence of any auto-submit or autofill extension.** The only apply-adjacent claim is the stale "built-in job search portal / apply on the fly" copy above. **Not verifiable.**

**Job data provenance:** Unknown. No job-source disclosure found anywhere on the site.

**Geography / India:** **Strongest India presence in the batch.** Founded **2017** in **New Delhi** by **Anish Raj Sikka** and **Aditya Sharma** (IIT-D / IIM-C); dual HQ **San Francisco + New Delhi**. [INDEPENDENT] https://www.ycombinator.com/companies/hiration and https://yourstory.com/2021/08/funding-hiration-prime-venture-partners-venture-higway-y-combinator

**B2B / university pivot:** **Real and long-standing, but the evidence is from 2021, not 2026.**
- 2021: partnered with **75–80+ universities**, named **IIT Madras, Stanford, IUPUI, Brandeis, San Diego State, University of Idaho**, plus Indian edtechs **UpGrad, Times Learning, Pearson, Edureka**. [INDEPENDENT] https://www.prnewswire.com/news-releases/hiration-raises-3m-to-offer-its-affordable-ai-powered-resume-building-platform-to-job-seekers-all-over-the-world-301359214.html
- 2026: the pricing-page FAQ still says "we offer **custom enterprise solutions for universities, career centers, and large organizations**. Contact our sales team to discuss volume pricing". [VENDOR CLAIM] https://www.hiration.com/app/pricing/ — but **there is no live /enterprise/ or /universities/ page (both 404 as of 2026‑09‑27)**, so I could not find any current B2B pricing or a refreshed customer list. The pivot is asserted, not demonstrated.
- YC profile also flagged a planned "**recruitment marketplace to close the loop**" and a resume database growing by "100k+ new active job seekers per month" — i.e. the long-term play was monetising the candidate database to recruiters. Whether that shipped: **not verifiable**. https://www.ycombinator.com/companies/hiration

**Company status 2026:** Alive but **appears stalled on funding**.
- Only disclosed round: **$3M / ₹21 crore seed, Aug 2021**, led by **Prime Venture Partners** with **Venture Highway** and **Y Combinator** (batch **W2020**), plus angel **Amit Ranjan** (SlideShare co-founder). **No subsequent round found in 5 years.** [INDEPENDENT]
- Headcount: **not verifiable** (no reliable current figure found; Exa rate limit prevented a LinkedIn pull).
- Vendor traction claims: "**2M+ Job Seekers Helped, 95% Success Rate, 50K+ Dream Jobs Landed**" and "10M+ AI sessions", "SOC 2 compliant". [VENDOR CLAIM] https://www.hiration.com/app/pricing/ and https://www.hiration.com/ — the "95% Success Rate" is meaningless without a definition.
- Site hygiene is a mild red flag: /pricing/ serves years-old marketing copy, /enterprise/ returns a **literal Django template placeholder** ("This template intentionally left blank to satisfy test suites"), and /universities/ 404s.

---

## 5. Kickresume

**What it mechanically does**
- Resume + cover-letter builder, 40+ templates each, 7 personal-website templates, ~1M design combinations, 1,500+ resume/cover-letter samples, 400+ job-specific guides. [VENDOR CLAIM] https://www.kickresume.com/en/pricing/
- **AI Writer** — "powered by **OpenAI's GPT-4.1**": enter job title + the job ad, AI generates the resume draft. [VENDOR CLAIM] https://www.kickresume.com/en/
- **ATS Resume Checker** — note the mechanism it actually describes: "it also shows how it measures up **against the best successful resumes in our database**". That is a peer-comparison score, **not** a test against any employer ATS. [VENDOR CLAIM] https://www.kickresume.com/en/pricing/
- **Career Map** — "scans your resume and recommends the best possible career paths". [VENDOR CLAIM] same
- LinkedIn & PDF import; iOS + Android apps; instant resume translation.
- Add-on human service: **Grammar Correction $30/resume** (English & Spanish, human proofreaders, 2 working days). [VENDOR CLAIM] same

**Exact pricing** (https://www.kickresume.com/en/pricing/, read 2026‑09‑27; **rendered with "$" from this egress — see currency caveat**)
| Tier | Price | Limits |
|---|---|---|
| Free | **$0/month** | **4** resume templates, **4** cover-letter templates, **1** website template, **2** fonts, "limited" design & colors, unlimited resumes/cover letters/**downloads**, 1,500+ samples, pre-written phrases. **No AI Writer, no AI/ATS Resume Checker, no priority support.** |
| Monthly | **$24/month** | 40 resume + 40 cover-letter templates, 7 website templates, 26 fonts, unlimited customization, AI Writer, ATS Resume Checker, Career Map, LinkedIn/PDF import, mobile apps, priority support |
| Quarterly | **$18/month — billed $54 every 3 months** | Same + **up to $72** in Premium gift vouchers (3 friends) |
| Yearly | **$8/month — billed $96 every 12 months** | Same + **up to $120** in vouchers (5 friends); marked "Most Popular" |

- **14-day money-back guarantee** on paid plans. [VENDOR CLAIM]
- **Students and teachers get 6 months of Premium free**, verified via **ISIC, ITIC or UNiDAYS**. [VENDOR CLAIM] https://www.kickresume.com/en/help-center/general/ — this is the most India-relevant freebie in the batch (ISIC is widely available to Indian students).
- ⚠️ **Currency caveat:** the live page rendered "$24 / $54 / $96" for me, but an independent price tracker that fetched the same page (2026‑06‑15, re-verified 2026‑09‑03) recorded the identical numbers **in EUR with no published USD rate** (https://frontdeskreview.com/software/resume-builders/kickresume/). Kickresume is Slovakia/EU-based, so the symbol is likely **geo-swapped**. Also note the help-center page is stale, quoting an older "$19 / $13 / $7" ladder — don't cite that.

**Auto-submit:** **None.** No apply, autofill, job board, or browser extension anywhere on the site. Purely a document tool.

**Job data provenance:** N/A.

**Geography / India:** No INR pricing found; no India-specific plan; no Indian job boards (no job feature at all). EU/GDPR-anchored positioning ("We're based in the EU… world's toughest privacy and security law"). Student/teacher free tier is the practical India on-ramp.

**Company status 2026:** Alive, profitable-looking, **near-bootstrapped**, but **shrinking slightly**.
- Founded **2015**, HQ **Bratislava, Slovakia**; co-founders **Peter Duris (CEO)** and **Tomas Ondrejka (CMO)**. [INDEPENDENT] https://linkedin.com/company/kickresume-com
- **Total funding just $135K** across 3 rounds — $35K seed (Mar 2015), $100K seed (Jul 2015), non-equity assistance (2020). **No VC round in 6 years.**
- Headcount **32** (**‑11.1% YoY, ‑4 people**); estimated annual revenue **$5.5M**. Staff across Slovakia, Czechia, Austria, Cyprus, Spain. [INDEPENDENT, LinkedIn-derived] same, corroborated https://leadiq.com/c/kickresume/5a1dc8e92300005c00cd5ba6
- Vendor claims "**8 million** successful job seekers" on the homepage but "Join **70,455** happy customers" on the pricing page — the second number is presumably paying customers; the first is registrations. [VENDOR CLAIM]

---

## 6. Talentprise

**What it mechanically does — this one is a different animal: it's a recruiter-side sourcing marketplace, not a job-seeker tool.**
- **Candidate side:** upload CV → AI auto-builds a "talent profile" → complete **assessments (cognitive ability, personality, motivation, values, technical)** → receive a **"Talent Score"** and a **percentile ranking / 360-degree benchmark against others in the same talent pool** → sit in a searchable pool and wait to be contacted. **"You don't apply. You don't follow up."** [VENDOR CLAIM] https://www.talentprise.com/ai-job-discovery/ and https://www.talentprise.com/what-is-talentprise/
- **Recruiter side:** plain-language semantic search over the pool (no Boolean), returns a **ranked shortlist with match scores**; spend a **"Talent Credit"** to unlock a full "Talent Card" — summary, photo, percentile, education, experience, expertise, certificates, IT skills, personal skills, Skill Map, **verified email and phone**, downloadable resume, languages. Also AI job posting that "invites only matched candidates to apply". [VENDOR CLAIM] https://www.talentprise.com/pricing/
- Profiles are **anonymous/hidden until unlocked**; visible only to verified subscribed recruiters, never to search engines. [VENDOR CLAIM]

**Exact pricing** — **employer-side only**; job seekers pay nothing (https://www.talentprise.com/pricing/, USD)
| Plan | Price | Includes |
|---|---|---|
| **Job seekers ("Talent User")** | **$0 — "100% free", "always free, no hidden costs"** | AI-generated profile, discoverability, employer messaging, full visibility control |
| STARTER | **$94.99 / 1 month**, one user | **20 Talent Credits**, unlimited job posting, unlimited AI sourcing |
| PRO | **$179.99 / 1 month**, one user | **45 Talent Credits**, unlimited posting + sourcing, "Save $34 (‑16%)" |
| PREMIUM | **$1,299.99 / 1 year**, one user | **360 Talent Credits**, 12-month access, "Save $400 (‑24%)", billed annually |

- **7-day trial, no credit card.** [VENDOR CLAIM]
- Credit-expiry gotcha worth noting for the brief: "Your subscription expires when **either** … you have used all the credits **or** … reached the end of the subscription period, **whichever comes first**" — unused credits are forfeited at period end, and the plan terminates early if credits run out. [VENDOR CLAIM] https://www.talentprise.com/pricing/
- Effective cost per unlocked profile: $4.75 (Starter) / $4.00 (Pro) / $3.61 (Premium).
- Also offers unpriced "Extended Recruitment Services" (done-for-you sourcing).

**Auto-submit:** **None — and structurally the opposite.** The entire premise is that the candidate never applies. No extension, no autofill, no submission.

**Job data provenance — this is the notable strength:** **100% opt-in, self-registered, no scraping.** "All candidates on Talentprise have registered **voluntarily** and verified their information directly on the platform. Talentprise **does not scrape** data from third-party sources or **purchase candidate lists**." GDPR-compliant by default. Posted jobs are "indexed on Google and distributed across partner networks" (partners unnamed). [VENDOR CLAIM] https://www.talentprise.com/what-is-talentprise/ — this is a genuine differentiator versus scraped-database sourcing tools, and it's a claim Talentprise makes repeatedly and specifically enough to be checkable.

**Pool size claims are inconsistent — flag this.** The same site says "**1M+ verified, opted-in professionals**" and "**10K+ active talent pool**" (on /ai-job-discovery/) and "10,000+ recruiters" and "Join over 1,000 businesses" (LinkedIn). Recruiter count and candidate count appear to be conflated across pages. Treat pool size as **not verifiable**; the 10K figure is the more plausible *active* number.

**⚠️ Credibility flag — Talentprise itself propagates the ATS myth.** Its own "What Is Talentprise" page lists as a stated problem: "**ATS filters reject 75% of qualified candidates before a human reviews them.**" https://www.talentprise.com/what-is-talentprise/ That is the debunked Preptel number (see §7), used here as the sales premise. Useful for the brief: the myth is load-bearing for this product category's marketing.

**Geography / India:** No INR pricing; USD only. Markets itself as global ("access to full-time, part-time and remote roles worldwide") and claims to serve "markets that developer-focused platforms do not serve well" — but **no India-specific product, pricing, or job-board integration**. Free for candidates, so an Indian job seeker can join at no cost; the question is whether any Indian employers are buying credits, which I could not establish.

**Company status 2026:** Alive; **smallest and least documented in this batch.**
- **Founded in the UAE**, serving a global market. [THIRD-PARTY, unverified] https://www.trendingaitools.com/ai-tools/talentprise/ — the LinkedIn company page resolves to the **Canadian** subdomain (ca.linkedin.com/company/mytalentprise), suggesting a Canada entity or move. I could not confirm the legal entity: /about/, /about-us/ both **404**, and the terms-of-service page yielded no incorporation details.
- **Funding: no disclosed round found.** Appears in a Firstbase (US-incorporation service) launch directory (Sep 2024), which is consistent with a small self-funded team. https://www.firstbase.io/launches/talentprise
- **Headcount: not verifiable** (Exa rate limit blocked the LinkedIn/Crunchbase pull).
- Site is actively maintained — dated content through May 2026 and new comparison pages (vs Fetcher, vs LinkedIn Recruiter) — so **not abandoned**.

---

## 7. The "ATS myth" — does a keyword match score predict interviews?

**Short answer: no credible evidence that it does, and the foundational statistic the entire category is sold on is fabricated.** This is the strongest-sourced finding in the batch.

### 7a. The "75% of resumes are rejected by ATS" stat is invented

- **Origin traced to a defunct vendor's 2012 sales material.** The chain dead-ends at **Preptel**, a company selling resume-optimisation software ("ResumeterPro"). Preptel **went out of business in August 2013** and **never published a study, dataset, sample size or methodology**. [INDEPENDENT] https://unchartedcareer.com/blog/the-75-of-resumes-are-auto-rejected-myth-traced-to-its-source
- **The original citation-tracing work** is by **Christine Assaf**, an HR practitioner with an Organizational Psychology background: "Your Job Application Was Rejected by a Human, Not a Computer" (Oct 2020). She followed the chain TopResume → an **uncited Forbes article** → Zipjob → CIO.com (which dressed the number up with a Josh Bersin/Deloitte quote that doesn't actually assert it) → careerminds → "job search services firm **Preptel**" → dead company. She then searched Google Scholar for "ATS" + "rejection rate" and **found nothing supporting any specific auto-rejection percentage**. Her conclusion: "**A human rejects the applicants; a computer ranks applications based upon data provided by a human. Ultimately, ATS systems screen applicants — they do not reject them.**"
  - https://hrtact.com/2020/10/05/your-job-application-was-rejected-by-a-human-not-a-computer/ (original)
  - https://www.askamanager.org/2020/10/your-job-application-was-rejected-by-a-human-not-a-computer.html (republished, with a long recruiter comment thread)
- **Independent corroboration from a recruiter/author:** **Jan Tegze** spent hours trying to find a supporting study and found none; he traced the Forbes source to a **2014 article written by "the founder of a resume service" — "more an advertisement than an article"** — and notes it's the same pattern as the debunked "six-second resume scan" myth (also originated by a resume-services company). From speaking to recruiters across organisations 2019–2021: "**90–95%+ of all applications are viewed by a human.**" [INDEPENDENT] https://jantegze.com/blog/the-truth-about-ats-friendly-resumes/
- **The tell that there was never an original:** the number **drifts between 70%, 75% and 88%** depending on who repeats it. "A real statistic has one value and one method. This one has three values and none." [INDEPENDENT] https://unchartedcareer.com/research/how-ats-really-reads-your-resume
- **The Harvard study defenders reach for says something different.** **"Hidden Workers: Untapped Talent," Harvard Business School + Accenture, September 2021** (2,250 executives, 8,720+ workers, US/UK/Germany) found **>90% of employers use a recruiting system to make a first cut or rank applicants (94% middle-skills, 92% high-skills)** and that **88% of employers agree qualified high-skilled candidates get screened out because they don't match the job description's exact criteria** (94% for mid-level). But the report **blames rigid recruiter-configured filters**, not a parser: its single biggest driver is **employment gaps of 6+ months (49% of companies auto-eliminate on this)**, plus hard degree and credential requirements. The report's own recommended fix is to define **6–8 minimum skills that filter applicants *in***. So: the real 88% measures **recruiter criteria**, not an auto-reject rate. [INDEPENDENT, primary research] summarised at https://blog.theinterviewguys.com/ats-resume-rejection-myth/ and https://unchartedcareer.com/blog/the-75-of-resumes-are-auto-rejected-myth-traced-to-its-source

### 7b. What ATS vendors actually say on the record

**Greenhouse — the clearest first-party denial, in candidate-facing writing:**
- "AI doesn't make hiring decisions for recruiters, it doesn't 'rate' candidates and it doesn't decide which applications get seen and which ones get rejected."
- "**Does Greenhouse use AI to auto-reject applications? No.** Greenhouse never uses AI to rate candidates or auto-reject applications."
[VENDOR CLAIM — but a first-party denial against its own commercial interest] https://my.greenhouse.com/blogs/how-does-greenhouse-use-ai-heres-everything-candidates-need-to-know
- On keyword stuffing specifically: "There's a belief out there that you have to 'stuff' your application with certain keywords… **This isn't the case with Greenhouse.**" AI is used to *suggest synonyms to recruiters for their manual searches* — "When recruiters search for these terms, they'll find exact matches." And: auto-rejection "is based on **very specific rules that are set and controlled directly by recruiters. AI doesn't score or rank applications.**" Example given: answering "no" to "are you legally allowed to work in this country?" → rejected. https://my.greenhouse.com/blogs/what-really-happens-after-you-apply-for-a-job
- Greenhouse's documented automations (**Auto-Tag, Auto-Advance, Auto-Reject**) fire on answers to **custom application questions only** (yes/no, single-select, multi-select — up to 5 combined with AND/OR), **never on resume content**. Its **Talent Matching** feature sorts applicants into match categories but Greenhouse's FAQ states it **does not auto-reject or auto-advance anyone, including the lowest category**. Greenhouse's published AI principles: AI "can inform, summarize, and surface insights" but is "**never the final decision-maker**." Also documented: **if parsing fails, the candidate record is still created**, the file stays attached, and a recruiter fills in fields by hand — a failed parse is an inconvenience, not a rejection. [INDEPENDENT summaries of Greenhouse's own support docs] https://www.applyvita.com/ats-guides/greenhouse and https://bookmyjobinterview.ai/ats-systems/greenhouse

**Ashby — auto-reject exists but explicitly does not read resumes:**
- Ashby's **Auto-Reject** acts **only on application-form answers** (empty required fields, exact or fuzzy text matches on what you typed) and its docs are **explicit that it does not analyse resume content**.
- **AI-Assisted Application Review** labels each recruiter-written criterion "**Meets / Does not meet / Undecided**" **with cited source text** — no score, no ranking — and Ashby's docs state the **reviewer, not the AI, advances or rejects**. A VP of Talent quoted in Ashby's own blog after reviewing 1,500 resumes: "**No decisions are made for me. No scoring or ranking is involved.**"
[INDEPENDENT, sourced to docs.ashbyhq.com] https://atsgrader.com/ashby-resume-checker and https://enhancv.com/blog/how-does-ashby-work/ and https://resumeoptimizerpro.com/blog/ashby-ats-resume-format
- Consequence for the keyword-score thesis: in an evidence-citing system, **keyword stuffing actively backfires** — "a resume that mentions 'React' three times in the Skills section but provides no bullet evidence of a shipped React project will often return 'Does Not Meet' … even when keyword-density tools call it a perfect match."

**Cross-vendor:** "Neither [Greenhouse nor Ashby] evaluates candidates for you… screening is the stage no applicant tracking system runs." [INDEPENDENT] https://thecognitive.io/compare/greenhouse-vs-ashby
- **Eightfold is the named exception** repeatedly cited by recruiters as an actual AI resume-matcher that surfaces ranked matches. **Lever, Workable, Workday, iCIMS:** I found **no equivalent first-party denial or confirmation** in this pass — **not verifiable**, and worth a targeted follow-up for the brief.

**Independent recruiter survey (the only one with a stated method):** **Enhancv, Sept–Oct 2025, 25 US recruiters**, companies 120 to 50,000+ employees, across tech/healthcare/finance/manufacturing/CPG/energy/education/publishing; ATS platforms named: Workday, iCIMS, Lever, Greenhouse, Teamtailor, Bullhorn, Phenom, Beeline, BambooHR, SuccessFactors, LinkedIn Recruiter. https://enhancv.com/blog/does-ats-reject-resumes/
- **23 of 25 (92%) said their systems do NOT auto-reject resumes.**
- **2 of 25 (8%)** had content-based auto-rejection, both **deliberately configured**: one **Bullhorn** set to reject on job-title match below 75%; one **BambooHR** set to reject candidates missing 3+ of 10 listed required skills.
- **On AI match scores specifically — the most directly relevant datum:** **44% of systems include an AI/fit score; only 8% use it as a definitive rejection trigger; 36% treat scores as guidance only and double-check manually.**
- **100% use knockout questions** for eligibility (work authorisation, licences, location) — the real automated filter.
- Recruiter quotes: "It's such a false narrative — taking advantage of people. I think it's really a shame that people resort to that scare tactic" (Reggie Martin, LA recruiter). "The ATS systems that I've worked with **don't automatically disposition people** — we have to go in and do it" (Charkin Whitehead, Allegis Global Solutions). "We don't want to miss out on a qualified applicant" (Crystal Hughes, Accuserve). "We're still true believers in making sure we review all applicants" (Kelly McAvoy, CPG).
- **Caveat to state in the brief: n=25 is tiny.** As one source put it, "it is 25 more people than the original claim was based on" — that's the honest framing.

### 7c. Reddit — working recruiters on resume scanners

- **r/Recruitment, "Recruiters: how do ATSs work, and are CV scanners snake oil?"** (Mar 2026) — asker explicitly names Jobscan. Top recruiter reply: "**ATS sorts people in the order they applied.** Anything that increases your time to hit 'submit' in the ATS will lower your chances. If you are resume #139, the recruiter may find who they need at number #75… **Yes, AI ATS do exist, but they exist in such small numbers that unless you specifically apply for an AI company, you probably will only see an AI ATS in 1 out of 100 applications. The default setting for the vast majority of ATS on the market (including Workday) is first-come, first-served. TLDR: Those websites are snake oil.**" https://www.reddit.com/r/Recruitment/comments/1rmk97u/recruiters_how_do_atss_work_and_are_cv_scanners/
- **r/recruiting, "Help me bust the ATS/AI myth"** (Jun 2025), posted by a tech agency owner who calls it "the most dangerous myth in the talent market right now". Reply: "Of course it's a myth, **there's no such thing as AI bots auto rejecting candidates for not having xyz buzzwords**. However, what's **not** a myth is recruiters not reading every single resume." https://www.reddit.com/r/recruiting/comments/1lb97g7/help_me_bust_the_atsai_myth/
- **r/resumes, "Which ATS scanner do you all recruiter prefer?"** (Sep 2024): "Recruiter/career coach here! **I don't use any ATS scanner nor do any of my peers. 98% of us check resumes by hand.** The fact that most companies use ATS Scanners and AI to reject your resume is **a myth perpetuated by bad career coaches who want to get your money.**" Plus an engineering hiring manager (two of the largest defense contractors, a top-3 US rocket manufacturer): "**It does not score candidates**… Every resume makes it to my desk and I personally read every one." https://www.reddit.com/r/resumes/comments/1ft07sp/which_ats_scanner_do_you_all_recruiter_prefer/
- **r/recruiting, large tech companies:** "This a BIG misconception. The ATS literally just houses resumes… **It has 0 AI features to filter resumes.** … The only time a resume is screened out before I'm able to see it is if the candidate does not have legal work status or is underage." And: "**Recruited for Apple, CVs are being screened manually — no AI involved.**" https://www.reddit.com/r/recruiting/comments/y2md65/do_large_tech_companies_use_ats_or_some_other/
- **r/ECE, "I'm a Tech Recruiter who reviews 100+ resumes a day for FAANG, Semiconductor, and Aerospace"** (Jun 2026) — the **most nuanced pro-keyword position**, and the one the brief should engage with rather than dismiss: "**The ATS is not an AI robot rejecting you instantly.** In 95% of companies, a human still has to click reject. **What the ATS does do is parse your information and rank candidates based on keyword relevancy.** If I search for 'C++' and 'Verilog,' and your resume doesn't have them formatted cleanly, you end up at the bottom of a 500-person pile. **I simply never scroll far enough to see you.**" https://www.reddit.com/r/ECE/comments/1tv86vy/im_a_tech_recruiter_who_reviews_100_resumes_a_day/
- **r/askrecruiters** (Apr 2026) on Greenhouse/Ashby/Eightfold/iCIMS: "You apply… you get put into a 'New Candidate' bucket and the recruiter goes in and reviews your actual resume document… **It's just an organizing system. Eightfold is the only outlier here** — it's specifically an AI tool that will read your resume for match against the job description and surface the best matches." https://www.reddit.com/r/askrecruiters/comments/1scs8st/im_trying_to_identify_and_understand_how_does/
- **r/Resume, a resume writer on Jobscan specifically** (2020, still the sharpest framing): "I'm a fan of JobScan because it helps with keyword usage… **Beyond this, the usefulness of the scanning function is limited because it gives a false sense of confidence. Getting your resume to an 80% match doesn't guarantee that you'll get the interview.** … **The system JobScan uses and those that are used by employers are very different.**" https://www.reddit.com/r/Resume/comments/jlmc40/discussion_are_sites_like_jobscan_useful/

### 7d. The most honest statement of the limitation comes from a competitor selling a score

A resume-score vendor writing about its own product: "**We sell a resume score, so it is worth being direct about what ours is. It is an AI estimate of how well a resume is likely to parse and match a posting. It is not a test against any employer's applicant tracking system. Nobody outside Workday, Greenhouse or Taleo can run one, and anyone who claims to is describing something they cannot do.**" [INDEPENDENT — a vendor conceding the category's core limitation] https://resumevera.com/guides/ats-rejection-myth-origin

**The mechanism that *does* auto-reject, on every source that examined it:** **employer-configured knockout questions** — work authorisation, location, required licence, a yes/no minimum-years gate. Deliberate, human-set, form-answer-driven, and **completely unrelated to resume wording or any match score**. Leaving one blank can disqualify you faster than any formatting choice.

### 7e. Synthesised answer for the brief

1. **No study, anywhere, links a keyword match-rate score to interview rate.** I looked; there isn't one. The only quantified recruiter data (Enhancv, n=25) says **only 8% of employers treat an AI fit score as a rejection trigger**, and 92% don't auto-reject on resume content at all.
2. **But "the score is useless" is also too strong.** The real mechanism recruiters describe is **ranked search + human volume triage**: recruiters run manual keyword searches and work down a list, and typical ATS default ordering is first-come-first-served. Matching the posting's vocabulary genuinely helps you **surface in a human's search and survive their scroll depth** — it just isn't a machine gate. The honest claim is "**match the posting's language because a person will search for it, not because a machine is grading you.**"
3. **Parse failure is a real but narrow risk**, concentrated in resumes where text is embedded as an image. One reproducible test (UnchartedCareer "ATS Autopsy", 2026‑06‑24: 48 synthetic resumes, 9 layouts, PDF + DOCX, read by pdfplumber 0.11.4 / pdfminer.six 20231228 / python-docx 1.1.2, 600 scored field reads) found image-embedded text **lost name, email and phone every single time**. Caveats the authors state themselves: these extractors run **no OCR** while some commercial systems do, and **no named commercial ATS was tested** — so read it as a floor on the reading step, not a verdict on any product. https://unchartedcareer.com/research/how-ats-really-reads-your-resume
4. **The commercial incentive structure is the story.** The myth originated in a resume-vendor's 2012 sales pitch; the Forbes article that laundered it was written by a resume-service founder; and in 2026 the myth is still the sales premise for products in this very batch — **Talentprise states "ATS filters reject 75% of qualified candidates before a human reviews them" on its own product page**, and **Hiration sells a "Job Match Score" with an "85–100% = apply immediately / <70% = needs work" gate** that no employer system actually enforces.

---

## Cross-cutting summary tables

**Auto-submit / apply capability**
| Product | Auto-submits? | Autofill / extension |
|---|---|---|
| Rezi | No | None found |
| **Jobscan** | **YES — opt-in "Auto Mode"; default is review-then-approve** | Chrome extension (scan-side); Auto Apply reads and fills ATS forms; sources roles from Lever, Workable + 20 ATS platforms; credit-metered |
| Final Round AI | No current product; "AI Job Hunter" referenced in 2025 but URL now redirects — **not verifiable** | None currently sold |
| Hiration | No evidence; stale "built-in job portal / apply on the fly" copy unverified | None found |
| Kickresume | No | None |
| Talentprise | No — inverted model, candidate never applies | None |

**India / INR**
| Product | INR pricing | India presence |
|---|---|---|
| Rezi | None found | Staff in India (LinkedIn); no localised pricing |
| Jobscan | None — USD only | No India staff; no Indian job boards |
| Final Round AI | None observable; "India Free Plan" claimed on an unofficial mirror, and **/india returns 404 while the site nav links to it** | India staff; Bangalore office claimed (unverified) |
| **Hiration** | **Best case: ₹399/mo + ₹899/yr documented in 2021 primary sources; ₹499/mo + ₹999/yr reported by a 2026 aggregator (unverified). App served USD from my egress.** | **Founded New Delhi 2017; dual SF/New Delhi HQ; IIT Madras + UpGrad/Edureka/Pearson partnerships (2021)** |
| Kickresume | None found (and likely EUR, not USD, from EU egress) | **6 months Premium free for students/teachers via ISIC/ITIC/UNiDAYS** — the practical India on-ramp |
| Talentprise | None — USD only | Free for candidates globally; no India-specific product or employer evidence |

**Company health**
| Product | Founded / HQ | Funding | Headcount | Verdict |
|---|---|---|---|---|
| Rezi | 2015, Seoul | $360K (CBI) / $168K (LI) / "$650K" (vendor) — conflicting | 20–22, flat-to-down | Alive, tiny, effectively bootstrapped |
| Jobscan | 2014, Seattle | YC-backed (amount not verified) | 43 (+2.4%), ~$15.3M rev est. | **Healthiest in batch; actively shipping** |
| Final Round AI | 2023, SF | $6.88M seed, Jan 2025 (Uncork) — no round since | 10–30 | Alive; single round; usage claims unreliable |
| Hiration | 2017, New Delhi + SF | $3M / ₹21cr seed Aug 2021 (Prime VP, Venture Highway, YC W20) — **nothing in 5 years** | Not verifiable | Alive but stalled; broken enterprise pages |
| Kickresume | 2015, Bratislava | **$135K total**, nothing since 2020 | 32 (**‑11.1% YoY**), ~$5.5M rev est. | Alive, profitable-looking, shrinking |
| Talentprise | UAE (Canada LinkedIn entity); founding year not verified | **No disclosed round** | Not verifiable | Alive and maintained; smallest and least documented |

## Gaps I could not close (Exa hit its free rate limit mid-research)
- **Hiration INR pricing from an Indian IP** — highest-value open item; the 2021 vs 2026 figures imply an ~8× India discount that should be confirmed before it goes in the brief.
- **Hiration's current B2B/university customer list and enterprise pricing** — asserted in an FAQ, but /enterprise/ and /universities/ both 404.
- **Hiration and Talentprise headcount**; **Talentprise founding year, legal entity and jurisdiction** (about pages 404, ToS silent).
- **Final Round AI's India Free Plan and Bangalore office** — only sourced to a Lovable-hosted mirror of unclear provenance; /india is 404.
- **First-party statements from Lever, Workday, iCIMS and Workable** on auto-rejection and keyword scoring. Greenhouse and Ashby are well documented; these four are not, and Workday matters most by volume.
- **Kickresume's actual billing currency** (USD vs EUR) — needs a checkout-page confirmation.
