# Competitive Landscape Brief — Batch A (as of 27 Sep 2026)

## ⚠️ Read this caveat first: the "independent review" layer in this category is mostly competitor-owned

Before the product sections, a provenance warning that materially affects how you should weight everything below.

Searching for reviews of these products returns a wall of content-marketing published by **direct competitors** in the same category. Confirmed competitor-operated review/comparison domains encountered in this research: `applyall.com`, `pitchhired.com`, `noxjobs.com`, `resumly.ai`, `roboapply.jobs`, `aiapplyd.com`, `myjobb.ai`, `wobo.ai`, `loopcv.pro`, `remotejobassistant.com`, `nexthireconsulting.com`, `autoapplymax.com`, `agentco.in`, `applycove.com`, `resumevera.com`, `trackjobs.co`, `useautoapply.com`, `jobscan.co`.

Every one of these ends its "review" recommending its own product. I have labelled these **[COMPETITOR-INDEPENDENT]** rather than plain [INDEPENDENT] — they often contain real, dated, verifiable observations (screenshots, test logs, Chrome Web Store captures), but the selection and framing is adversarial.

Genuinely neutral sources used: Chrome Web Store listings + `chrome-stats.com`, PitchBook, Crunchbase, CB Insights, Tracxn, TechCrunch, PR Newswire/FinSMEs/Yahoo Finance, Trustpilot raw review text, and the vendors' own help centers. Those are labelled **[INDEPENDENT]** or **[VENDOR CLAIM]** accordingly.

**One important structural finding across the batch:** four of the six products (Simplify, Teal, Huntr, Careerflow) do **not** auto-submit at all — they are autofill extensions plus trackers. Only LazyApply genuinely submits without a human clicking. Jobright sits in between and its own public statements contradict its marketing. Details below.

---

## 1. Jobright.ai

### What it actually does mechanically
- **Job aggregation + match scoring is the real product.** Uploads resume, scores every listing 0–100 with a fit rationale, surfaces "Insider Connections" (alumni/employee contacts for referrals), and runs "Orion," a chat career copilot. [VENDOR CLAIM] https://jobright.ai/ and https://jobright.ai/ai-agent
- **Resume tailoring:** "Resume AI" generates a per-JD tailored resume. [VENDOR CLAIM] https://jobright.ai/blog/is-jobright-legit/
- **Two separate automation layers**, and the distinction matters: (a) a 1-click **autofill** Chrome extension, and (b) "Jobright Agent," launched June 2025, marketed as "the first AI career agent that finds, customizes, and **submits** applications on behalf of job seekers." [VENDOR CLAIM] PR Newswire, 24 Jun 2025 — https://finance.yahoo.com/news/jobright-launches-first-ai-agent-120000547.html
- **Interview prep is a separate paid SKU**, not bundled into the subscription (see pricing). [COMPETITOR-INDEPENDENT] https://favtutor.com/jobright-ai-review/

### Exact pricing — note there is NO public pricing page
- **I verified this myself:** `https://jobright.ai/pricing` returns **HTTP 404** (checked 27 Sep 2026, via both WebFetch and curl). Prices are only visible in-app after account creation. This is a first-hand finding, not a report.
- **Free plan** — $0, described as a real free plan and not a trial: matching, filtering, tracking, company insights, unlimited Orion, plus daily credits. [COMPETITOR-INDEPENDENT] FavTutor, 21 Aug 2026 — https://favtutor.com/jobright-ai-review/
- **Turbo weekly — $17.99/week** (shown in-app as $71.96/month equivalent)
- **Turbo monthly — $39.99/month** (raised from $29.99 earlier in 2026)
- **Turbo quarterly — $89.99 per 3 months**, labelled "Save 40%" against a $149.97 anchor
- **Company Pass — $19.99 one-time**, 7 days, interview questions for one company, no auto-renew
- **All-Access Pass — $39.99 one-time**, 30 days, all "10,033+" interview questions, no auto-renew
  - All six figures from [COMPETITOR-INDEPENDENT] FavTutor (states they paid for the monthly plan), corroborated independently by Jobscan https://www.jobscan.co/blog/jobscan-vs-jobright/ (30 Jul 2026), HiredRadar https://hiredradar.com/jobright-ai-review/, and ResumeHog https://resumehog.com/blog/posts/jobright-ai-review-2026-is-this-job-search-copilot-worth-it.html. Four sources converge on the same numbers.
- **Contradicting vendor number:** Jobright's own blog says "many members upgrade to our Premium plans **($30/month)**." [VENDOR CLAIM, June 2025 — likely stale] https://jobright.ai/blog/is-jobright-legit/
- **No annual plan exists.** [COMPETITOR-INDEPENDENT] Careerflow's own comparison confirms: https://www.careerflow.ai/blog/careerflow-vs-jobright
- **No free trial and a no-refund policy** on Turbo, per multiple reviewer reports. [COMPETITOR-INDEPENDENT] HiredRadar. Not verifiable first-party since the ToS/pricing is gated.

### Auto-submit: the company itself has walked the claim back — this is the single most quotable finding in the batch
- **Marketing:** "job hunting on autopilot," "apply to hundreds of jobs daily." [VENDOR CLAIM] https://jobright.ai/
- **The company's own public reply (April 2026, on Trustpilot):** Jobright stated that while the Agent automates many steps, **"some job boards and company websites have strict anti-bot measures that require manual applications,"** that it is "continuously working to expand full automation," and that it agrees the process should be clearer. [VENDOR CLAIM, quoted by] FavTutor — https://favtutor.com/jobright-ai-review/
- The Agent is **not a toggle** — it's a five-step wizard (Confirm Profile → Refine Target Role → Assess Job Market Fit → Activate Autofill → Agent Settings). Job cards show **either** "Apply with Autofill" **or** "Apply Now" (which kicks you to the employer's site). Whether the agent can act depends on the employer's ATS, not your subscription tier. [COMPETITOR-INDEPENDENT] FavTutor
- A named reviewer (Farah) reported it does not auto-apply on criteria — you add jobs to the Agent manually and press start, most then say they cannot be sent and redirect to the company site; autofill also lost her saved data. [INDEPENDENT — Trustpilot user report, via FavTutor]
- Jobscan's hands-on test: autofill populated resume-mappable fields quickly but **left open-ended questions blank** ("describe a time you…"). Their verdict: "closer to auto-assist than auto-apply: it speeds the application up, it does not complete it." [COMPETITOR-INDEPENDENT but a direct hands-on test] https://www.jobscan.co/blog/jobscan-vs-jobright/
- Jobscan also notes Jobright's marketing claims "**90 percent automation**" with supervised and fully-automated modes, and that independent reviews through early 2026 still describe agent access as **limited** and coverage as **narrow**. [VENDOR CLAIM + COMPETITOR-INDEPENDENT]
- **ATS coverage:** autofill is claimed across "major ATS platforms" / "thousands of ATS platforms" generically [VENDOR CLAIM]; Jobright does **not** name Oracle Recruiting, SAP SuccessFactors or iCIMS on its site. Greenhouse/Lever/Workday/Ashby are described as "autofill assisted" for US listings only. Neither Jobright nor any tool in this batch auto-applies on LinkedIn. [COMPETITOR-INDEPENDENT] https://myjobb.ai/blog/jobright-review-india
- **Net assessment:** treat as assisted applying. "Autopilot" is not supported by the mechanism or by the company's own admission.

### Job data provenance
- **Aggregated scrape/crawl, self-described.** "Aggregates listings from hundreds of thousands of company career sites and major job boards like **LinkedIn, Indeed, and ZipRecruiter**." [VENDOR CLAIM] https://jobright.ai/blog/launching-jobright-1-0-revolutionizing-the-job-search-experience-with-ai/
- **Claimed size: 8,000,000+ total jobs; 400,000+ "Today's new jobs."** [VENDOR CLAIM] https://jobright.ai/ and https://jobright.ai/ai-agent
- **Freshness claim:** "refreshing the feed every few minutes." [VENDOR CLAIM] App Store listing — https://apps.apple.com/us/app/jobright-ai-job-search/id6738236788
- **Freshness claim challenged:** FavTutor observed the homepage's "Today's new jobs" number **has not changed since September 2024**. [COMPETITOR-INDEPENDENT] — this is a credible, checkable criticism given both the 2024 blog post and the 2026 homepage state the identical 8M/400K figures.
- **Ghost/fake listings:** multiple reviewers report expired or fake listings in the database, attributed to multi-source scraping. [COMPETITOR-INDEPENDENT] https://zeroskillai.com/jobright-ai-review/ and https://www.vervecopilot.com/hot-blogs/jobright-ai-legit-interview-invites

### Geography — hard US-only, worst fit in the batch for Bengaluru
- **Vendor's own words:** "Right now, Jobright focuses on the U.S. market—complete with an H-1B visa job filter…but we're gearing up to expand globally soon." [VENDOR CLAIM] https://jobright.ai/blog/is-jobright-legit/
- **App Store listing states flatly:** "Note: Jobright currently lists **U.S.-based roles only**." [VENDOR CLAIM] https://apps.apple.com/us/app/jobright-ai-job-search/id6738236788
- You can create an account from India, but the inventory, H-1B filter, alumni referral finder and salary data are all US-built. [COMPETITOR-INDEPENDENT] FavTutor
- **No INR pricing. Zero coverage of Naukri, Foundit, Hirist, Instahyre.** No modelling of current CTC / expected CTC in LPA / notice-period fields — the screening fields Indian portals gate on. [COMPETITOR-INDEPENDENT] https://myjobb.ai/blog/jobright-review-india (3 Sep 2026)
- $39.99/mo ≈ ₹3,300/month at Sept 2026 rates, before forex markup. [COMPETITOR-INDEPENDENT] myjobb
- US-only limitation independently flagged by at least six separate reviewers. Treat as settled fact.

### Company status — alive, funded, extremely small team
- **Jobright Inc., 3120 Scott Boulevard, Santa Clara, CA 95054.** Founded 2023, public beta April 2024. [INDEPENDENT] PitchBook https://pitchbook.com/profiles/company/533317-60
- **Founders:** Eric Cheng (CEO, ex-Box), Ethan Zheng (CTO, ex-NewsBreak/Twitter). [COMPETITOR-INDEPENDENT] FavTutor; corroborated by PR Newswire's "AI veterans from Google, Twitter, Box, and TikTok."
- **Total raised: $7.7M.** Breakdown per the company: **$4.5M seed** mid-2023 led by Lanchi Ventures with UpHonest Ventures, plus **$3.2M** in June 2025 led by **Translink Capital** with participation from **HR Tech Investments, the venture arm affiliate of Indeed**. [VENDOR CLAIM] https://jobright.ai/blog/is-jobright-legit/ — **independently corroborated** by PitchBook ($7.7M, 6 investors incl. Creator Ventures, HR Tech Investments, TransLink, Lanchi, Source Code Capital), CB Insights ($7.7M/4 rounds) https://www.cbinsights.com/company/jobright/financials, Tracxn, FinSMEs https://www.finsmes.com/2025/06/jobright-raises-3-2m-in-funding.html, and HRTechFeed https://hrtechfeed.com/indeed-venture-arm-invests-in-ai-career-agent-technology/. The Indeed-affiliate investment is well-documented and strategically notable.
- **Headcount: 6 employees** per PitchBook [INDEPENDENT]; "under 10" per Crunchbase and the company's own copy [COMPETITOR-INDEPENDENT] FavTutor. A sub-10-person team.
- **Claimed users: 2,000,000** (homepage, Aug 2026), up from 520,000 at the June 2025 funding announcement and 50,000 in June 2024. "Growing 30× year-over-year." [VENDOR CLAIM]
- **Alive and shipping.** Chrome extension last updated recently; blog and Trustpilot replies active into April 2026.

### Chrome extension + reputation
- **"Jobright Autofill – Instant Job Applications, Job Match, AI Tailor Resume": 4.9 stars (4.85 precise), 343–347 ratings, 200,000 users.** [INDEPENDENT] https://chromewebstore.google.com/detail/jobright-autofill-%E2%80%93-insta/odcnpipkhjegpefkfplmedhmkmmhmoko and https://chrome-stats.com/d/pbanhockgagggenencehbnadejlgchfc (cross-listing data, as of 2 Sep 2026). Note: a mid-2026 review cited "100,000 users / 4.6" — the listing has since grown.
- **Trustpilot ~4.6/5**, but **~72% of one-star reviews cite auto-renewal and cancellation friction**: no warning email, hard-to-find cancel button, charges continuing after cancellation attempts, email-only slow support. [COMPETITOR-INDEPENDENT] https://pitchhired.com/blog/is-jobright-legit
- **Resume AI reported to fabricate credentials** — inserting skills and credentials the user does not have. Reported by multiple reviewers. [COMPETITOR-INDEPENDENT] PitchHired, Jobscan, VerveCopilot. This is a genuine liability risk, not just a quality gripe.
- **One hands-on conversion data point, used carefully:** a reviewer reported 3 callbacks from 47 applications over two weeks (~6.4%). Small informal sample. [COMPETITOR-INDEPENDENT] via Jobscan.
- No cease-and-desist, LinkedIn legal action, layoffs or shutdown signals found.

---

## 2. Simplify (simplify.jobs)

### What it actually does mechanically
- **Autofill extension is the flagship, and it is explicitly NOT auto-submit.** "Simplify Copilot is a free browser extension that **autofills** job applications on 100,000+ company career sites in one click and saves every application to your Simplify tracker." [VENDOR CLAIM] https://simplify.jobs/copilot
- **Named ATS coverage** (unusually specific for this batch): Greenhouse, Lever, **Workday**, iCIMS, Jobvite, Breezy HR. [COMPETITOR-INDEPENDENT] https://yespress.io/simplify — vendor's own store listing names "Workday, Lever, Greenhouse, and more… no limits, free forever." [VENDOR CLAIM] Chrome Web Store
- **Also:** AI job matching from "millions of openings," AI resume tailoring, missing-keyword analysis vs the JD, application tracker, and **"Recruiter introductions"** — an AI talent agent that introduces candidates directly to hiring teams. [VENDOR CLAIM] https://simplify.jobs/
- **Curated lists** of new-grad roles and internships (the open-source new-grad GitHub list is how they originally went viral). [VENDOR CLAIM] + [COMPETITOR-INDEPENDENT] yespress
- **Two-sided monetization:** charges companies to post/promote listings *and* sells Simplify+ to job seekers. [COMPETITOR-INDEPENDENT] https://consumerstartups.substack.com/p/simplify-0-1m-arr-playbook-behind

### Exact pricing — `/pricing` is a 404, but the help center publishes the numbers
- **I verified:** `https://simplify.jobs/pricing` returns **HTTP 404** (checked 27 Sep 2026). ApplyAll captured the 404 page's copy: "This page took another offer." [COMPETITOR-INDEPENDENT] https://applyall.com/guides/simplify-review
- **However — and this contradicts several reviewers who said the numbers were unverifiable — Simplify's own help center DOES publish them.** I fetched it directly:
  - **1 Week — $19.99 total** ($2.85/day)
  - **1 Month — $39.99 total** ($1.33/day, "53% lower daily cost than the weekly plan")
  - **3 Months — $89.99 total** ($0.99/day, "Most Popular," "65% lower daily cost")
  - [VENDOR CLAIM, first-party, verified by me] https://help.simplify.jobs/articles/5623502-whats-included-in-simplify-features-and-pricing
- **All three tiers contain the identical feature set** — the only variable is duration. Simplify+ = AI resume tailoring, AI cover letters, application-question responses, AI Email for follow-ups/recruiter outreach, networking, job competitiveness analytics. [VENDOR CLAIM] same URL
- **Free tier is genuinely generous and the store listing commits to it:** "Autofill Applications on All Major ATSs… **no limits, free forever**," plus free resume builder, keyword analysis, job matching, and tracker. [VENDOR CLAIM] Chrome Web Store listing
- **Help center does NOT explicitly delineate free vs paid scope** — confirmed by my own fetch and flagged by HiringReach. [COMPETITOR-INDEPENDENT] https://hiringreach.com/reviews/simplify-jobs-review (3 Sep 2026)
- **No annual plan. No free trial for Simplify+. No documented refund policy.** [COMPETITOR-INDEPENDENT] https://www.aitools-directory.com/tools/simplify-jobs-app-workflow-manager/ and trackjobs.co
- The weekly option annualises to **>$1,000** — worth flagging as a trap. [COMPETITOR-INDEPENDENT] ApplyAll
- Prices re-verified by iTechGuides on 20 Sep 2026 — https://www.itechguides.com/best/ai-job-search-tools/simplify/ — so these are current within a week of today.

### Auto-submit: no, and the vendor doesn't claim it
- The homepage, the Copilot page and the store listing all say **autofill**, never submit. The help center's Simplify+ article emphasises users "can review and edit all generated content before using it." [VENDOR CLAIM]
- Multiple sources converge: "Assisted autofill, **you click submit**." [COMPETITOR-INDEPENDENT] https://applycove.com/best-auto-apply-tools/, https://myjobb.ai/blog/best-ai-job-search-tools-india-2026, and Jobright reviewers who recommend Simplify *as* the lighter-touch alternative to auto-apply.
- One outlier: `useautoapply.com` labels Simplify's autofill "One-click autofill" vs its own "Fully automated" — consistent with no auto-submit.
- **This is the cleanest of the six on truth-in-advertising for the autofill/auto-submit distinction.** No overclaim found.

### Job data provenance
- **Scraped from the web.** TechCrunch, reporting the seed round, described the product as "combining questionnaires, **job scraping**, job matching, auto filling applications" and said it "presents you with a set of matches **scraped from the web**." [INDEPENDENT] https://techcrunch.com/2024/02/07/simplify-looks-to-ai-to-help-with-job-searches-and-applications/
- Vendor describes matching "from **millions** of openings." [VENDOR CLAIM] https://simplify.jobs/ — no precise database size published, unlike Jobright's 8M.
- **Claimed throughput:** 100,000,000+ applications submitted through the platform (YC page, store listing); 200M+ cumulative by 2025 per one source; 70M as of early 2025. [VENDOR CLAIM] https://www.ycombinator.com/companies/simplify, consumerstartups
- Coverage claimed across **100,000+ company career sites**; a comparison puts autofill at "50+ job boards." [VENDOR CLAIM / COMPETITOR-INDEPENDENT]
- **Does not verify listings** — ghost jobs and expired posts pass through, same as any aggregator. [COMPETITOR-INDEPENDENT] https://trackjobs.co/blog/teal-vs-simplify

### Geography — India is OFFICIALLY SUPPORTED. This is the standout finding for Rahul's use case.
- **Simplify's own help center lists the regions where it has jobs, and India is on the list:** "United States, Canada, United Kingdom, Australia, France, Germany, **India**, Ireland, Italy, Spain." [VENDOR CLAIM, first-party, fetched and verified by me, page dated 26 May 2026] https://help.simplify.jobs/articles/6895855-supported-countries-and-regions
- The same page states Copilot autofill, Resume Builder, cover letters and the Job Tracker **work worldwide** regardless of region, and that region selection only changes what appears in Job Matches and the Job Board.
- **Caveat — the India support is ATS-shaped, not portal-shaped.** No Naukri, no Foundit, no Hirist, no Instahyre, no iimjobs, no Internshala. Confirmed by three separate India-focused competitor reviews: [COMPETITOR-INDEPENDENT] https://myjobb.ai/blog/best-ai-job-search-tools-india-2026 ("It does nothing on Naukri, Foundit, Hirist or Instahyre. Keep it installed for MNC career pages"), https://agentco.in/blog/simplify-jobs-alternative-india (12 Jun 2026), https://applycove.com/best-auto-apply-tools/
- **No INR pricing** found; billing is USD. Not verifiable whether regional pricing exists in-app.
- **Practical read for Bengaluru:** genuinely useful for the Workday/Greenhouse/Lever career pages of GCCs and global product companies hiring in India (which is exactly where JPMorgan, Goldman, Visa, Apple, Salesforce, Shell, AMD roles live), and the India job feed is officially supported. Useless for the Indian portal layer. Best India fit in this batch by a clear margin.
- Simplify's workforce is already distributed across the US, UK, **India**, Argentina and Uruguay. [INDEPENDENT] LinkedIn company data via https://linkedin.com/company/simplifyjobs

### Company status — YC W21, well-positioned, but a tiny seed and no round since Feb 2024
- **Simplify Jobs Inc., San Francisco. Founded 2020.** **Y Combinator Winter 2021 batch.** [INDEPENDENT] https://www.ycombinator.com/companies/simplify
- **Founders:** Michael Yan (CEO, ex-Coupa data scientist), Ethan Horoschak, Rushil Srivastava — met at a hackathon during lockdown, dropped out of Stanford. [INDEPENDENT] Crunchbase https://www.crunchbase.com/organization/simplify-d633, consumerstartups
- **Total raised: $4.2M–$4.35M across 4 rounds.** $125K YC accelerator (Mar 2021) → **$1.2M pre-seed** (Jun 2022, led by **Soma Capital**, with the CEO of Honey and senior engineers from LinkedIn, Meta and Handshake on the cap table) → **$3M seed (7 Feb 2024, led by Craft Ventures)** with YC, Hyphen Capital, Global Founders Capital and angels. [INDEPENDENT] PitchBook https://pitchbook.com/profiles/company/466067-80, TechCrunch, CB Insights https://www.cbinsights.com/company/simplify-jobs
- **No new round since February 2024** — ~2.5 years. Worth flagging.
- **Headcount is genuinely unclear and the sources conflict badly.** YC page says **team size 5**; PitchBook says **10**; TechCrunch (2024) said ~10; the Chrome store listing says "a **<10-person** applied AI research lab based in San Francisco"; LinkedIn-derived data says **117**; LeadIQ says **~126**. The low numbers are near-certainly the real engineering team; the 117/126 figures likely include contractors/annotators or are scraper artifacts. **Use "<10 core team" and flag the discrepancy — do not cite 117 as headcount.**
- **Claimed users: 1M+ (YC page) / 1,000,000+ (store listing) / 1.5M+ (self-reported May 2026).** Help center claims "more than 50,000 job seekers who used Simplify+ have gone on to land jobs." [VENDOR CLAIM]
- **Alive and actively shipping.** Extension v3.1.3, **last updated 2 Sep 2026** [INDEPENDENT] chrome-stats. Help center articles dated May 2026. Product has expanded into recruiter-side "AI talent agency."

### Chrome extension + reputation
- **"Simplify Copilot": 4.9 stars (4.86 precise), 3,785–3,803 ratings, 500,000 users, v3.1.3, last updated 2 Sep 2026, created 26 Feb 2021.** **The best rating-plus-volume combination in this batch.** [INDEPENDENT] https://chromewebstore.google.com/detail/simplify-copilot-autofill/pbanhockgagggenencehbnadejlgchfc and https://chrome-stats.com/d/pbanhockgagggenencehbnadejlgchfc
- Rating distribution: 90% five-star (2,096), 6% four-star (143), 1% three-star (16), 1% two-star (18), **2% one-star (44)**. Recent average 4.90 vs all-time 4.86 — trending up, not decaying. [INDEPENDENT] chrome-stats reviews page
- **Privacy:** chrome-stats flags the extension as **"Very high risk impact / Very low risk likelihood"** on permissions — expected for an autofill tool that needs broad page access, but worth noting. Vendor states "we do NOT sell your data to advertisers." [INDEPENDENT + VENDOR CLAIM]
- One comparison flagged Simplify under "Privacy: concerns noted" vs Teal "Better" — unexplained and from a competitor, so low weight. [COMPETITOR-INDEPENDENT] trackjobs.co
- **No refund policy** is the most substantive consumer complaint. No LinkedIn ToS action, no cease-and-desist, no layoffs, no shutdown signals found. Notably clean record.

---

## 3. Teal (tealhq.com)

### What it actually does mechanically
- **Resume-first, not application-first.** AI resume builder with unlimited resume versions, job-description keyword matching with a Match Score, ATS resume checker, AI resume bullets / professional summary / cover letter generation, job application tracker, AI interview coach, and a contacts CRM. [VENDOR CLAIM] https://www.tealhq.com/ and https://www.tealhq.com/pricing
- **The Chrome extension SAVES jobs — it is a bookmarking/clipping tool, not primarily an autofill tool.** "Bookmark jobs from any job board using Teal's Chrome extension." Works across **40+ job boards** including LinkedIn, Indeed, Glassdoor. [VENDOR CLAIM] https://www.tealhq.com/tool/job-search-chrome-extension
  - One comparison does credit Teal with autofill across 40+ boards [COMPETITOR-INDEPENDENT] trackjobs.co, but Teal's own marketing leads with saving/tracking and never with autofill. **Treat Teal's autofill as secondary and unverified in strength.**
- **NO auto-apply and no auto-submit of any kind.** Nothing in Teal's own materials claims submission. This is consistent across every source.
- **New in 2026:** an **AI job search powered by Exa** (real-time web intelligence) for natural-language queries like "find me fintech companies scaling their product team in the US," plus a **company graph** (funding history, headcount changes, leadership, news). [VENDOR CLAIM] https://www.linkedin.com/posts/tealhq_4-ways-ai-search-changes-your-hunt-activity-7440750083291279360-xdlX (20 Mar 2026)
- **Strategically, Teal is positioned AGAINST volume.** Their own 2026 messaging: "we stopped trying to help people apply faster and started helping them apply smarter"; "In 2022, persistence was the edge. In 2026, precision is." [VENDOR CLAIM] Teal LinkedIn, Feb–Apr 2026

### Exact pricing — fully public, the most transparent in this batch
Fetched directly from https://www.tealhq.com/pricing [VENDOR CLAIM, first-party, verified]:
- **Free Forever — $0**
- **Teal+ checkout options:**
  - **$13 every 7 days** ($1.85/day)
  - **$29 every 30 days** ($0.96/day)
  - **$79 every 90 days** ($0.87/day)
  - "No credit card required to start. Upgrade or downgrade your plan or cancel at any time."
- A **"$9 per week"** column also appears in the feature comparison table alongside the "$13 per week" one — likely a promotional or legacy variant. Flagging the inconsistency; the $13/$29/$79 set is what the checkout block presents.
- **Free tier limits — exact, quoted:**
  - Unlimited Resumes ✓ (free)
  - Unlimited Job Tracking ✓ (free)
  - Resume Templates: **10** (vs Unlimited on Teal+)
  - Job Description Keyword Matching: **Top 5 keywords** (vs Unlimited)
  - Analysis in the Resume Builder: **Basic** (vs Unlimited)
  - Email Templates per Job Stage: **1** (vs Unlimited)
  - Design Mode: **Basic Settings** (vs Advanced)
  - **AI Credits — the real constraint:** Resume Bullets **10 credits**, Professional Summary **2 credits**, Cover Letter **2 credits** (all Unlimited on Teal+)
- **No annual plan.** **Has a refund policy** (one of only two in this batch that does). [COMPETITOR-INDEPENDENT] trackjobs.co
- Unlimited free resumes + unlimited free job tracking makes this arguably the most generous free tier in the batch for resume work specifically.

### Auto-submit: definitively no
- No claim, no mechanism. Teal is a resume builder + tracker + job-saving extension. Anyone expecting submission is in the wrong category. Consistent across [VENDOR CLAIM] and every [COMPETITOR-INDEPENDENT] source.

### Job data provenance
- **Historically Teal had no job database of its own** — the extension clipped jobs from 40+ boards the user browsed. [VENDOR CLAIM]
- **As of March 2026 Teal has a real job search layer, and it licenses the data rather than crawling:** "It's powered by **Exa**, a real-time web intelligence engine, so you get hiring context and live signals, not just keyword-matched listings." Exa pulls live signals: recent funding rounds, team expansions, public hiring announcements. [VENDOR CLAIM] https://www.linkedin.com/posts/tealhq_4-ways-ai-search-changes-your-hunt-activity-7440750083291279360-xdlX
- **This is a genuinely differentiated provenance model in this batch** — a partner/licensed web-intelligence API rather than own-crawler scraping of LinkedIn/Indeed. Worth calling out in the brief.
- **No claimed database size published.** Not verifiable.
- Does not verify listings. [COMPETITOR-INDEPENDENT] trackjobs.co
- Teal's marketing explicitly attacks ghost listings as a problem it solves ("You don't know which roles are newly opened vs. ghost listings") — an unmeasured claim. [VENDOR CLAIM]

### Geography — usable globally, but built for the US and no INR
- Web-based, no geo-gating; the resume builder, tracker and extension work anywhere.
- **No INR pricing, no UPI, no Razorpay.** Indian users need a foreign-currency card and pay conversion fees on top. $29/30 days ≈ ₹2,400+. [COMPETITOR-INDEPENDENT] https://resumevera.com/teal-alternative
- **No Naukri optimisation, no Indian-convention support** (CGPA, Indian section ordering, IT-services resume templates, campus placement formats). "Teal is optimised for US job applications." [COMPETITOR-INDEPENDENT] resumevera
- **Zero Indian portal coverage** — confirmed in the India-focused matrix. [COMPETITOR-INDEPENDENT] myjobb
- **Net:** because Teal is a resume/tracker tool rather than a job-feed tool, the geography penalty is much softer than Jobright's. A Bengaluru user can genuinely use Teal's resume builder and tracker; they just pay in USD and get no India-tuned AI. The new Exa-powered job search is untested for India coverage — **not verifiable**.

### Company status — alive, best-funded in the batch, actively experimenting
⚠️ **Disambiguation warning for the brief:** Revelio Labs returns a "**Teal Technology Services**" — 345 employees, Casablanca **Morocco**, founded 2017, IT services (https://www.reveliolabs.com/companies/teal/employees). **This is a completely different company.** Do not let it into the brief. Similarly `beteal.ai` on Dealroom is a mismatched entity record.
- **The real Teal: Teal (tealhq.com), founded 2019 by David Fano (former Chief Growth Officer at WeWork).** HQ Miami / South Miami, Florida (offices Coral Gables, Miami), fully remote team. [INDEPENDENT] Dealroom https://app.dealroom.co/companies/teal_ai
- **Origin story:** Fano organised a career day for colleagues after witnessing a mass layoff at WeWork while on paternity leave. [INDEPENDENT] Dealroom
- **Total raised: $19M–$19.8M across 4 rounds.** Includes a **$6.3M seed** (led by City Light Capital's Jeff Rinehart, with Rethink Education, Flybridge, Lerer Hippeau, Human Ventures, Gaingels, Oceans Ventures, Basecamp Fund, Zelkova, Pareto, WeWork Alumni Fund, Flamingo Capital) and a **$7.5M Series A in January 2025** co-led by **CityLight Capital and Flybridge**. [VENDOR CLAIM for the seed: https://www.tealhq.com/post/teal-raises-6-3m-to-champion-growth-on-your-terms] + [INDEPENDENT for totals: Dealroom, LinkedIn-derived data]
- **Best-capitalised company in this batch by ~2.5×.**
- **Headcount: 20–30 employees** (+6–7% YoY), annual revenue **$1M–$10M** range. Workforce distributed across 5 countries: **United States, India, Bangladesh, Canada, Serbia**. [INDEPENDENT] LinkedIn-derived company data, Mar 2026
- **Claimed users: 3.2 million members** (homepage, 2026); "over two million members by early 2025, with more than **100,000 paying**" — a rare and useful paid-conversion disclosure. [VENDOR CLAIM / INDEPENDENT via Dealroom]
- **Unambiguously alive and the most active of the six.** Evidence: TipRanks weekly recap dated **19 Sep 2026** (8 days before today) https://www.tipranks.com/news/private-companies/teal-weekly-recap-18; LinkedIn posts Feb, Mar, Apr and Jul 2026; Exa-powered AI job search shipped Mar 2026; **"Skimmer Jobs," a swipe-based job-discovery app, in early iOS beta via TestFlight** as of Sep 2026. Chrome extension actively maintained.
- Long-term vision: "career copilot" across the whole career, not just job search. [INDEPENDENT] Dealroom

### Chrome extension + reputation
- **"Teal - Job Search Companion": 4.9 stars (4.90 precise), 3,157–3,200 ratings, 200,000 users.** **Highest precise rating in the batch.** [INDEPENDENT] https://chromewebstore.google.com/detail/teal-job-search-companion/opafjjlpbiaicbbgifbejoochmmeikep and chrome-stats
- **Named a Chrome Web Store Featured Extension.** [VENDOR CLAIM] https://www.tealhq.com/tool/job-search-chrome-extension — note the same page claims "over 140,000 professionals" while the store shows 200,000 users; the vendor number is stale/conservative, which is the honest direction to be wrong in.
- **One competitor-sourced negative:** Careerflow's own Chrome Web Store listing asserts that using Teal means you "endure advertisements on various websites" and that its checklists are not dynamic. [VENDOR CLAIM by a competitor — treat as marketing, unverified]
- No Trustpilot controversy, no billing-complaint pattern, no LinkedIn ToS issues, no cease-and-desist, no layoffs found. **Cleanest reputation in the batch.**

---

## 4. Huntr (huntr.co)

### What it actually does mechanically
- **Kanban job tracker is the original and still the core product** — jobs move through Saved / Applied / Interview / Offer, with notes, tasks, contacts, deadlines, salaries, a map view of job locations, and analytics. Also doubles as unemployment-claim activity logging. [VENDOR CLAIM] https://huntr.co/ and Chrome Web Store
- **Chrome extension does two things: job clipping and autofill.** Clips postings from "hundreds of supported job search sites including LinkedIn, Indeed, Glassdoor, ZipRecruiter and hundreds more" plus ATS sites (Greenhouse, Lever). Autofill "works on thousands of sites and supports the top ATS systems." [VENDOR CLAIM] https://help.huntr.co/en/articles/9859408-the-huntr-chrome-extension
- **2024 pivot into AI resume tailoring:** AI resume builder, per-JD tailored resumes, AI cover letters, keyword extraction, match scoring, resume checker (spellcheck, metrics, repetition, length), 7 templates, and a personal job-search CRM. [VENDOR CLAIM] https://huntr.co/pricing
- **Explicitly "the most advanced job ↔ resume matching system in the world"** — matches not just keywords but responsibilities and qualifications. [VENDOR CLAIM] huntr.co/pricing
- **Autofill has a hard architectural limit the vendor documents itself:** "Our Autofill function only works on pages where the application form is visible… **When a job site does not allow our extension, this autofill section will not populate any information.**" [VENDOR CLAIM — unusually candid] help.huntr.co

### Exact pricing — fully public
Fetched directly from https://huntr.co/pricing [VENDOR CLAIM, first-party, verified]:
- **Free:** Resume Builder, **Unlimited Base Resumes**, Free PDF Export, **2 Job Tailored Resumes** (total, not per month), **2 Application Packets**, access to all Resume Templates, Basic Resume Job Matching, Basic Resume Scoring, **100 tracked jobs**, **up to 100 document uploads**, **unlimited application autofills**
- **Pro — $40/month** billed monthly
- **Pro — $30/month** billed quarterly (**$90 every 3 months**)
- **Pro — $26.66/month** billed biannually (**$160 every 6 months**)
- Pro adds: unlimited job tailored resumes, unlimited application packets, unlimited AI resume generations, unlimited AI cover letters, unlimited AI resume reviews, unlimited AI resume tailoring, advanced job matching (full keyword visibility + responsibility/qualification matching), advanced resume scoring, unlimited job tracking, advanced job insights, unlimited document uploads
- **No free trial** — vendor states so explicitly: "There is no free trial, but our free plan includes a small number of complimentary AI credits." [VENDOR CLAIM] huntr.co/pricing FAQ
- **Self-serve cancellation** via Plan & Usage in account settings; **data is retained** after cancellation. [VENDOR CLAIM]
- **Most expensive monthly sticker price in this batch at $40/mo — for a product that does not submit applications.** The "2 job tailored resumes" free cap being lifetime rather than monthly is the sharpest free-tier limit in the batch.

### Auto-submit: no — but Huntr's own FAQ copy is misleadingly worded
- **The truth:** autofill only. The vendor's own help center walks through Autofill then says "Click Save Job to Applied Stage" — the user submits. [VENDOR CLAIM] help.huntr.co
- **The misleading bit:** Huntr's own product page asks "**Is there an app to automatically apply to jobs?**" and answers "**Huntr's web app can help you automatically apply to jobs** by auto-filling job applications for you." It also says "you can apply to hundreds of jobs in a single day, with only a click per application." [VENDOR CLAIM] https://huntr.co/product/job-application-autofill — **"only a click per application" quietly concedes the human is in the loop**, but the framing invites the wrong conclusion. Worth quoting in the brief as an example of category-wide language laundering.
- **Independent confirmation is unanimous and emphatic:** "Huntr **never** actually applies to jobs for you"; "you still open, review, and submit every single application yourself." [COMPETITOR-INDEPENDENT] https://www.wobo.ai/blog/huntr-review/ (8 Jul 2026), https://www.loopcv.pro/directory/huntr/, https://www.autoapplymax.com/compare/autoapplymax-vs-huntr
- **Autofill reliability is the recurring complaint: "hit-or-miss."** A Trustpilot reviewer who otherwise gave 5 stars: "The auto-fill feature was a bit hit-or-miss but being able to generate unique applications and cover letters to jobs was invaluable." [INDEPENDENT — Trustpilot, via Wobo]
- No named breakdown of which ATSes fail. Vendor claims "supports the top ATS systems" and names Greenhouse/Lever/Workday for *clipping*; autofill success by ATS is **not verifiable**.

### Job data provenance
- **Huntr has NO job database of its own.** It is a pure tracker/clipper — the user finds jobs on LinkedIn/Indeed/Glassdoor/ATS pages, and the extension clips them in. There is no crawler, no partner feed, no job board. [VENDOR CLAIM across huntr.co, help.huntr.co, Chrome Web Store]
- **It does maintain a company database:** "Prepopulated company info, from a database of **millions of companies**." [VENDOR CLAIM] Chrome Web Store
- **Claimed usage:** "Over **250k** people have used Huntr" (store listing) vs "Join **500,000+** job seekers" (homepage). Internally inconsistent. "Over **5 million jobs tracked**." [VENDOR CLAIM]
- **The 500K claim is challenged:** SimilarWeb ranks huntr.co around **#153,000 globally** with low-hundreds-of-thousands of monthly visits — "a healthy mid-size player rather than a mass-market one." The 500K figure is plausible only as cumulative signups since 2017. [COMPETITOR-INDEPENDENT] Wobo
- **Because there's no job feed, provenance/freshness/ghost-job risk is entirely inherited from wherever the user browses.** Notable structural difference from Jobright/Simplify.

### Geography — geographically neutral by architecture, but USD-only and no India tuning
- **Works anywhere by design** — since Huntr has no job feed, there is no regional inventory to be missing. The extension clips from any site, including Naukri or Instahyre pages, and the tracker is location-agnostic. Store listing: "Our job tracker is used by job seekers from around the world." [VENDOR CLAIM]
- "Huntr is web-based and can be accessed globally by users from any country." [COMPETITOR-INDEPENDENT] https://techshark.io/tools/huntr/
- **No INR pricing** found; USD only. $40/mo ≈ ₹3,300+/mo.
- **No India-specific features** — no Naukri optimisation, no CTC/notice-period handling, no campus-placement formats. Zero Indian portal auto-apply (it has no auto-apply at all). [COMPETITOR-INDEPENDENT] myjobb India matrix
- **Net:** architecturally the most India-*compatible* of the batch (nothing to break), but you pay the most for it in USD and get nothing India-tuned. Reasonable as a tracker for a Bengaluru search; poor value at $40/mo.

### Company status — bootstrapped, 9 years old, alive, no VC
- **Huntr LLC, 809 North 47th Street Unit C, Seattle, WA 98103, US** (per Chrome Web Store developer record). Crunchbase places it in **Vancouver, Canada**, where founder **Rennie Haylock** is based — best described as a Vancouver-origin company with a US LLC. [INDEPENDENT] Chrome Web Store listing; [COMPETITOR-INDEPENDENT] Wobo
- **Launched on Product Hunt April 2017 — hit #1 Product of the Day. Bootstrapped ever since.** [COMPETITOR-INDEPENDENT] Wobo
- **No venture rounds, no acquisitions, no layoffs, no data breaches** found in 2024–2026 searches. **No BBB profile at all** — not accredited, but also no complaint file, which for a nine-year-old company is a quietly good signal. [COMPETITOR-INDEPENDENT] Wobo
- **"Nine years of quiet, self-funded operation is a real trust signal"** — this is the one thing every reviewer, including competitors, credits Huntr for. Only unfunded/bootstrapped company in the batch.
- **Alive:** Chrome extension **v2.0.45, last updated 27 April 2026** [INDEPENDENT] Chrome Web Store. Help center article dated 12 Nov 2025. Third-party listing updated 30 Jun 2026.
- Headcount not published anywhere — **not verifiable**. Presumably very small given bootstrapped status.

### Chrome extension + reputation, including three marketing-hygiene red flags
- **"Huntr - Job Search Tracker & Autofill": 4.8 stars, 1,300 ratings, 90,000 users, v2.0.45, last updated 27 Apr 2026.** [INDEPENDENT] https://chromewebstore.google.com/detail/huntr-job-search-tracker/mihdfbecejheednfigjpdacgeilhlmnf
- Registered as an **EU "Trader"**, committing to EU-law compliance — minor but a real trust marker. [INDEPENDENT] Chrome Web Store
- **Trustpilot 4.5/5 but only 19 reviews** — too thin to read either way. [COMPETITOR-INDEPENDENT] Wobo
- **Three marketing-hygiene flags worth putting in the brief** [COMPETITOR-INDEPENDENT, all checkable] Wobo:
  1. Homepage advertises the extension as having "over **1.1k** reviews and a **4.9** star rating" while the store shows **4.8 from 1.3K** — rounded up and stale in both directions. *(I confirmed the homepage text: "With over 1.1k reviews and a 4.9 star rating.")*
  2. The "**Huntr Ranks #1 in 2026 Report**" badge circulating on LinkedIn refers to **Huntr's own blog post**, "10 Best Resume Builders in 2026," in which Huntr scores *itself* 90.77/100 and awards *itself* first place. Self-ranking presented as an award.
  3. The **r/HuntrCo subreddit reads like a community but is company-operated**, run by Huntr's Head of Career Strategy. Much of Huntr's visible Reddit footprint is its own content engine. **Relevant because Reddit is where most people go for "independent" validation in this category.**
- No LinkedIn ToS issues, no cease-and-desist, no layoffs, no shutdown signals. Safety record is clean; the criticisms are about **value ($40/mo for a tracker), the 2-use lifetime AI cap, and marketing hygiene** — not fraud.

---

## 5. Careerflow.ai

### What it actually does mechanically
- **The LinkedIn profile optimiser is the genuine differentiator and it is free.** Scores your live LinkedIn profile **0–100 across 14 sections** (headline, about, experience, skills, endorsements) and returns section-level rewrites via an interactive wizard, rendered in-page on LinkedIn with the score updating live. **Nothing else in this batch touches your LinkedIn profile.** [VENDOR CLAIM] Chrome Web Store listing; [COMPETITOR-INDEPENDENT] https://www.remotejobassistant.com/blog/careerflow-review (13 Mar 2026) — their test moved a stagnant profile from **42 to 81 in under an hour**.
- **Job tracker (Kanban)** saving jobs from **45+ job platforms** including LinkedIn, Indeed, Monster, USAJobs, Greenhouse — auto-capturing salary info, recruiter contact and JD details. [VENDOR CLAIM] Chrome Web Store
- **Autofill** across "45+ ATS/job sites." [VENDOR CLAIM]
- **AI suite:** resume builder + ATS score/keyword optimiser, AI cover letters (one-click from 20+ career sites with auto-imported JD), elevator pitch writer, LinkedIn post generator, LinkedIn about/headline writer, JD summariser, **AI mock interview + interview analysis** (top tier only), networking tracker, salary benchmarking, automated follow-up reminders.
- **Human services add-on:** Expert Resume Review from **$79**, plus LinkedIn Makeover. [VENDOR CLAIM] https://www.careerflow.ai/blog/careerflow-vs-jobright
- **No auto-apply. No auto-submit.** Confirmed below.

### Exact pricing — `/pricing` is a 404; the real page is `/premium`
- **I verified:** `careerflow.ai/pricing` → **301** → `www.careerflow.ai/pricing` → **404**. `/plans` → 404. **The live pricing page is `https://www.careerflow.ai/premium`.** (Checked 27 Sep 2026. ApplyAll and others reported the /pricing 404 on 13 and 20 Aug 2026 and concluded there was no stable pricing URL — **they missed /premium**, which does publish full prices.)
- Fetched directly from https://www.careerflow.ai/premium [VENDOR CLAIM, first-party, verified]:

**Free — $0:** 1 resume (basic features), Job Application Tracker (limited — reported as **10 tracked jobs**), Networking Tracker (limited), Job Application Autofill (limited), Document Storage (limited), Basic LinkedIn Optimizer, Basic Resume Analysis, Basic Support

**Premium:**
- **$8.99/week**
- **$23.99/month**
- **$18.33/month quarterly ($54.99 total per quarter)**
- **$14.41/month yearly ($172.99 total per year)** — "Save 20% on yearly plans"
- Adds: unlimited AI resumes, unlimited AI Resume ATS Optimizer, advanced AI resume analysis, advanced LinkedIn Optimizer, unlimited AI cover letter writer, unlimited AI elevator pitch writer, unlimited AI LinkedIn post writer, JD summariser, premium support

**Premium Plus:**
- **$19.99/week**
- **$44.99/month**
- **$39.99/month quarterly ($119.99 total per quarter)**
- **$24.99/month yearly ($299.99 total per year)** — "Save 35% on yearly plans"
- Adds on top of Premium: AI Mock Interview, Interview Analysis, Priority Support

- **Currency: USD only. No INR pricing shown.**
- **Careerflow is the ONLY product in this batch with a genuine annual plan.** Its own comparison makes this the pitch: ~half Jobright's price at every tier. [VENDOR CLAIM] careerflow.ai/blog/careerflow-vs-jobright
- **Refund policy — published but harsh:** default is **"final and non-refundable"**, with a **discretionary 7-day request window**, and **the weekly plan is non-refundable under any circumstances**. [COMPETITOR-INDEPENDENT, dated capture] https://applyall.com/guides/careerflow-review (13 & 20 Aug 2026)
- Self-serve Stripe cancellation; vendor claims automatic renewal reminders 7 days before each renewal. [VENDOR CLAIM via Trustpilot reply] + [INDEPENDENT] https://www.hireaiscore.com/vendors/careerflow

### Auto-submit: definitively no — and this is the clearest autofill/auto-submit mismatch in the batch
- **Careerflow's marketing says "automate your job search by auto-fill applications"** (Chrome store listing) and it is positioned as an "AI job application" tool — but it never submits. [VENDOR CLAIM]
- Unanimous independent confirmation: "Careerflow autofills; it does not auto-apply… Nothing is sent while you're away from your computer, and **no Careerflow plan changes that**." [COMPETITOR-INDEPENDENT] ApplyAll
- HireAIScore's structured audit: "Describes an autofill feature that pre-fills application forms rather than auto-submitting them"; "**no true auto-apply**." [INDEPENDENT-ish, rubric-based] https://www.hireaiscore.com/vendors/careerflow
- A Reddit thread quoted verbatim: "**Careerflow feels like a glorified form filler. You still click Submit 20 times a day. That's not auto-apply.**" [INDEPENDENT — user report, via remotejobassistant, sourced Mar 2026]
- **Autofill accuracy is the worst-documented in this batch, with an actual measured number:** independent testing across **n=45 applications (Feb–Mar 2026)** found **~60% autofill accuracy on Workday** — roughly 4 in 10 fields needed manual correction, with frequent failures on multi-page forms and education history. **Zero compatibility with Taleo or iCIMS.** [COMPETITOR-INDEPENDENT but a dated, sample-sized hands-on test] remotejobassistant
  - **Why this matters concretely:** Taleo powers applications at Dell, **JPMorgan Chase**, UPS and hundreds of large employers; iCIMS is used by ~4,000 companies. Given Rahul's target list includes JPMorgan, this is a direct hit.
  - Root cause given: extension-based autofill reads simple HTML forms and breaks on JavaScript-rendered enterprise ATS inputs. Structural, not a bug.
- **Documented data-corruption error:** autofill **transposed a graduation year from 2015 to 2025**, causing an application rejection; AI also "added incorrect information" to a resume. [INDEPENDENT] HireAIScore, citing a review; corroborated by Product Hunt reviewer text.
- A Trustpilot reviewer reported having to **reinstall the extension six times in a single week**. [INDEPENDENT — Trustpilot, via remotejobassistant]

### Job data provenance
- **No job database of its own.** Careerflow is an optimiser/tracker; jobs are saved by the user from 45+ external platforms via the extension. No crawler, no partner feed, no job board. [VENDOR CLAIM] Chrome Web Store, https://www.loopcv.pro/directory/careerflow/
- **Claimed users — and this is a live credibility problem:** the homepage stat block read **"1.2M" job seekers on 13 Aug 2026** and **"1M+" on 20 Aug 2026** — a 200,000-person swing between two dated reads a week apart. Other headline claims: "60% faster" to interviews, "2x more job offers," "2.5X improvement in search appearances," "3x" profile views — **all published with no methodology, no sample size and no time window.** [VENDOR CLAIM; discrepancy documented by] ApplyAll, dated captures
- HireAIScore penalises exactly this: "unsubstantiated '10X faster / 2x more offers / 60% faster to interviews' marketing with no published methodology." [INDEPENDENT]

### Geography — US company, India-heritage founders, but no INR and no Indian portals
- **Careerflow Inc. is headquartered in San Francisco, California.** [INDEPENDENT] HireAIScore, Caplight. Chrome Web Store developer address: **Puneet Kohli, 950 Linden Ave Apt 230, Sunnyvale, CA 94086-8817, US.**
- Founders **Puneet Kohli (CEO, ex-Apple and Amazon engineer) and Nikita Gupta (COO)** are of Indian origin, but **the company and product are US-based.** [INDEPENDENT] HireAIScore, https://appliedai.tools/product/careerflow-ai-best-job-search-management-linkedin-optimization/
- One aggregator listing shows a "Kandivali West, Mumbai, Maharashtra, India" address. I could not corroborate this against any Careerflow-controlled source — **not verifiable**; possibly an India office, possibly an aggregator artifact. Do not put it in the brief as fact.
- Careerflow's Substack job postings include "Remote | International" roles (data annotators in Chinese/Japanese/Danish), suggesting distributed contract staff. [VENDOR CLAIM] https://careerflow.substack.com/p/apply-to-100-jobs-in-one-click
- **No INR pricing — USD only, confirmed by my own fetch of /premium.**
- **Zero Indian portal support.** Named explicitly in the India matrix among tools supporting "zero Indian portals." [COMPETITOR-INDEPENDENT] myjobb
- **However — the LinkedIn optimiser is geography-neutral and genuinely useful from Bengaluru**, since LinkedIn India recruiter search runs on the same profile fields. This is the one Careerflow feature that transfers cleanly.

### Company status — alive, tiny funding, thin independent record, strong security posture
- **Careerflow Inc., San Francisco, founded 2020.** [INDEPENDENT] HireAIScore, Caplight https://www.caplight.com/company/careerflow
- **Techstars Accelerator Oakland Class of 2023.** [VENDOR CLAIM via company blog, confirmed by] HireAIScore
- **Funding is small and stale, and sources conflict:** ~**$220K total** primarily via a 2023 pre-seed/accelerator round including **$120K from Techstars**, with Ganas Ventures, Greylock Scout Fund, Oasis Ventures, Rise Ventures [COMPETITOR-INDEPENDENT] appliedai.tools; Caplight shows two pre-seed rounds (23 Mar 2023, 20 Nov 2023) with **$800,000 total raised** and a **$12M** valuation figure [INDEPENDENT]. **Last funding November 2023 — no round in ~2 years.** Report the range ($220K–$800K) and the date, not a single number.
- Claimed **$5M+ revenue in 2024** and an **OpenAI 10B Token Award**. [COMPETITOR-INDEPENDENT, uncorroborated] appliedai.tools — treat sceptically; a $5M revenue on <$1M raised would be remarkable and is not confirmed anywhere neutral.
- **Headcount: 85** per Caplight [INDEPENDENT] — high relative to funding, consistent with offshore contract staff.
- **Alive and shipping.** Chrome extension **v2.20.6, last updated 1 Sep 2026** [INDEPENDENT] Chrome Web Store. Founder publishing on Substack **19 Jun 2026**. Blog comparison posts dated Aug 2026. Actively hiring ("20+ more open" roles).
- **Notably strong security posture — a real differentiator:** documented **SOC 2 Type 2** report (ConstellationGRC, published Dec 2025, **no exceptions**), **TX-RAMP Level 2**, encryption, penetration testing, Vanta continuous monitoring. Authenticates via **Google OAuth** and extension autofill rather than harvesting LinkedIn/email/job-board passwords. [INDEPENDENT] HireAIScore
- **HireAIScore rates Careerflow 60/100, grade D "Concerning"** — ranked 6 of 11 vendors in AI career coaching against a category average of 54. Rubric js-v1.0, last reviewed 17 Jul 2026. [INDEPENDENT] https://www.hireaiscore.com/vendors/careerflow

### Extension, reputation, and two genuine trust problems
- **"Careerflow AI Job Application Tracker, ATS Resume Checker, Autofill & more": 4.4 stars, 289 ratings, 200,000 users, v2.20.6, last updated 1 Sep 2026.** [INDEPENDENT] https://chromewebstore.google.com/detail/careerflow-ai-job-applica/iadokddofjgcgjpjlfhngclhpmaelnli — rating drift documented: 266 ratings (Mar 2026) → 287 (13 Aug) → 289 (20 Aug).
- **4.4 is the lowest extension rating of the five non-LazyApply products** — notably below Simplify's 4.9, Teal's 4.9 and Huntr's 4.8 **on the same store**. [INDEPENDENT]
- **Trustpilot 3.8–4.0 across only ~10 reviews.** Careerflow has replied to 66% of negative reviews. [INDEPENDENT] https://www.trustpilot.com/review/careerflow.ai
- **Product Hunt ~4.6 across ~22 reviews.** [COMPETITOR-INDEPENDENT]
- **Zero Capterra reviews; dormant G2 profile inactive for over a year as of March 2026.** For a platform claiming 1M+ users, "the independent review footprint is unusually small." [COMPETITOR-INDEPENDENT] remotejobassistant
- **Trust problem 1 — review-for-refund solicitation.** A verified Trustpilot reviewer wrote that support's "initial response included a **request to leave a review before processing the refund**." Careerflow replied publicly claiming a 24-hour response and a processed refund. [INDEPENDENT — raw Trustpilot text, both sides] https://www.trustpilot.com/review/careerflow.ai — **this is a concrete, first-hand documented practice and belongs in the brief.**
- **Trust problem 2 — privacy policy permits ad-network data sharing.** The policy discloses disclosing personal information to **ad networks and marketers** in ways it concedes "could be deemed a 'sale'" under privacy laws, with retention up to ~1 year. This sits awkwardly against the Chrome Web Store data-safety disclosure and the listing's "WE DO NOT SELL YOUR DATA TO ANY 3RD PARTIES" claim. [INDEPENDENT] HireAIScore
- **No self-serve account deletion:** a Trustpilot reviewer reports you must email support and wait until end-of-month to be added to a "deletion queue." [INDEPENDENT — Trustpilot] Corroborated by HireAIScore.
- Other recurring complaints: AI output reads generic without editing, limited resume design control, "sw bugs and difficulty of use," unexpected renewal charges, confusing premium flows. [COMPETITOR-INDEPENDENT + Reddit user reports]
- **ATS/LinkedIn ban risk is LOW** — precisely because it fills but does not mass-submit. HireAIScore states this explicitly. [INDEPENDENT] Worth noting as the flip side of "no auto-apply."
- **Notable positioning irony for the brief:** Careerflow's CEO published a post titled "apply to 100 jobs in one click?" (19 Jun 2026) **attacking** the bulk-apply category by name — "LazyApply, Sonara, Massive, JobCopilot, and the EasyApply bots" — arguing "the bulk-apply tools took something that could sharpen your search and turned it into a slot machine," citing a Resume Now report of 925 HR workers finding **62% are more likely to reject an AI resume that hasn't been customised**. [VENDOR CLAIM] https://careerflow.substack.com/p/apply-to-100-jobs-in-one-click — Careerflow, Teal and Jobscan are all converging on the same anti-volume narrative, which is a real market-positioning shift worth flagging in the brief.

---

## 6. LazyApply

### What it actually does mechanically — the only TRUE auto-submit in this batch
- **A Chrome extension ("Job GPT") that opens postings and submits applications automatically while your browser runs.** It reads your stored "resume profile" (name, email, work history, resume PDF, basic screening answers) and drives job-board application forms at machine speed. **This is not autofill-then-you-click. It submits.** [VENDOR CLAIM] https://lazyapply.com/pricing
- **Vendor's own words:** "Our AI Job search tool **automatically apply to all the jobs** on platforms like **Greenhouse, Dice, Indeed and Ziprecruiter** using Job GPT." [VENDOR CLAIM, fetched 27 Sep 2026] https://lazyapply.com/pricing
- Chrome Web Store listing still leads with **LinkedIn and Indeed**. [COMPETITOR-INDEPENDENT] applyall
- **Reported platform coverage:** Indeed, LinkedIn Easy Apply, ZipRecruiter, Dice, Glassdoor, partial Greenhouse. Reviewers variously say "nine platforms" or five. [COMPETITOR-INDEPENDENT] https://noxjobs.com/compare/lazyapply-review-2-3-trustpilot-rating, remotejobassistant
- **"Smart Referrals":** automatically emails employees at companies you apply to requesting a referral. [VENDOR CLAIM] lazyapply.com
- Also: AI cover-letter generator, analytics dashboard, duplicate-application tracking.
- **What it does NOT have:** no resume builder, no ATS checker, no per-job resume tailoring, no match scoring, no interview coaching. "Resume profiles" are stored data sets used to fill forms, not documents. **It sends the same generic resume to every job.** [COMPETITOR-INDEPENDENT] resumly.ai, roboapply
- **Runs locally in your browser on your own IP** — not a cloud service. You generally must keep the session open. No IP rotation, no request throttling. [COMPETITOR-INDEPENDENT] resumly.ai, remotejobassistant
- **It does not apply on company career pages.** All submissions happen on aggregator boards. If a job exists only on a Greenhouse/Workday/Lever-hosted employer page, LazyApply cannot reach it. [COMPETITOR-INDEPENDENT] noxjobs
- **It does not verify successful submission.** The activity log records what the extension *attempted*, not what the employer's system *accepted*. [COMPETITOR-INDEPENDENT] noxjobs — this is the mechanism behind the "silent failure" complaints.

### Exact pricing — the lifetime deal is DEAD. This is the most important pricing change in the batch.
Fetched directly from https://lazyapply.com/pricing [VENDOR CLAIM, first-party, verified 27 Sep 2026]:
- **Basic Plan — $119 struck through, $99 per year** — 15 Applications/Day, 1 Resume Profile, Basic Analytics, Email Support
- **Premium Plan — $179 struck through, $149 per year** ("Most Popular") — 150 Applications/Day, 5 Resume Profiles, Basic Analytics, Email Support
- **Ultimate Plan — $1099 struck through, $999 per year** ("10X Value") — 1,500 Applications/Day, 20 Resume Profiles, Advanced Analytics, Priority Support
- **"30 DAYS MONEY BACK GUARANTEE — We offer a 30-day refund policy. To qualify, you must submit your request within 30 days of purchase."**
- Requires a **Gmail account** to attach the plan to.
- **Annual billing only. No monthly option. No free trial. No free tier** (a "limited free tier" claim appears in one competitor review but the live page shows none).

**The lifetime-deal change, dated:**
- For years LazyApply sold **one-time "lifetime" plans at roughly $99–$249** (Trustpilot reviewers reference $250 and $300 lifetime purchases). Between **28 Jul 2026 and 20 Aug 2026** the word "lifetime" **vanished** from lazyapply.com and three annual subscriptions appeared in its place, alongside the new 30-day guarantee banner. **The top plan that used to be a ~$249 one-time purchase is now a $999/year subscription.** [COMPETITOR-INDEPENDENT, but with two dated captures — the strongest-evidenced claim in that review] https://applyall.com/guides/lazyapply-review
- **No public statement from LazyApply about the change** could be found — nothing about when, why, or what happens to existing "lifetime" buyers. The site does not address them. I confirmed the current page contains no "lifetime" wording.
- **Any "LazyApply lifetime deal" content still circulating is stale.** Corroborated independently by resumly.ai (Jun 2026) and noxjobs (May 2026), both of which verified annual-only pricing on the live page.
- **Cost-per-application is genuinely the lowest in the category:** $999/yr ÷ 1,500/day works out to a fraction of a cent per application. [COMPETITOR-INDEPENDENT] nexthireconsulting

### Auto-submit: yes, genuinely — and that is exactly the problem
- **Not in dispute by anyone, including critics:** "It's a real product that really submits applications — that part isn't in dispute. The dispute is quality and risk." [COMPETITOR-INDEPENDENT] applyall
- **Hands-on 30-day test, Premium plan, $149 paid:** **892 applications in 30 days → 13 callbacks → 4 interviews.** A **1.5% callback rate**. Hit the 150/day cap on 4 days. **87% of successful submissions were on Indeed and ZipRecruiter.** [COMPETITOR-INDEPENDENT but a dated, quantified first-hand test] https://aiapplyd.com/blog/lazyapply-honest-review-2026 (19 Apr 2026)
- **Second hands-on test, 21 days, Premium:** **340 applications** across LinkedIn Easy Apply, Indeed and ZipRecruiter targeting $80K+ remote roles. [COMPETITOR-INDEPENDENT] https://www.remotejobassistant.com/blog/lazyapply-review (Mar 2026)
- **Where it fails by ATS — this is the sharpest finding for senior/enterprise roles:**
  - **0 successful submissions on Workday** in a 30-day window. **0 on Taleo.**
  - **Workday, iCIMS, Taleo, SAP SuccessFactors: skipped entirely or failed on screening questions.** "Senior roles on enterprise ATS were invisible to it."
  - Optimised for 1-click "easy apply" style boards only. [COMPETITOR-INDEPENDENT] aiapplyd
  - **For Rahul's target list (JPMorgan → Taleo, most GCCs → Workday), LazyApply reaches essentially none of it.**
- **Screening-question failures actively disqualify you:** "'How many years of Kubernetes experience?' LazyApply often defaulted to **0 or the minimum in the range**, which auto-disqualifies you from the role." [COMPETITOR-INDEPENDENT] aiapplyd
- **Documented form-fill misfires on fields that matter:**
  - **H-1B/visa sponsorship status filled incorrectly across an entire batch**, yielding zero responses (widely-cited r/jobs thread). A Trustpilot reviewer reports it answering "Yes" to needing H-1B sponsorship for a US citizen — "highly probable this will eliminate any possibility of securing employment in a company that does not provide sponsorship."
  - **Salary fields filled $20,000 below the stated range.**
  - Middle-name fields auto-populated for users without one.
  - One tester found the bot **could not even enter name fields on its first 25 applications**.
  - **Errors are often SILENT** — the activity log shows success while the employer-side form was rejected or filled wrong. [INDEPENDENT — Trustpilot raw text] + [COMPETITOR-INDEPENDENT] noxjobs, resumly.ai
- **Indeed CAPTCHA blocking:** Indeed tightened CAPTCHA enforcement; multiple reviewers from late 2025/early 2026 report LazyApply cannot pass them, breaking an integration the tool is partly sold on. **Glassdoor reportedly "never worked."** [INDEPENDENT — Trustpilot/Reddit reports, via] noxjobs, remotejobassistant
- **Relevance failure is structural** — it applies to every keyword match with no fit check. A Trustpilot reviewer targeting software testing roles reports it applying to "Fullstack developer, Solution architects, Project manager" jobs; another on Indeed reports applications to "nursing, DEA jobs and things like Night Machine Operator." A reviewer said it "applies for irrelevant jobs that damages the job seeker's reputation over a period across all companies." [INDEPENDENT — Trustpilot raw text]
- **ATS spam flagging:** one widely-shared Reddit account describes auto-applying to **14,000+ positions** and being met with mass rejections and ATS spam flags. ATS platforms group identical high-velocity submissions. [INDEPENDENT — Reddit user report, via] pitchhired, resumly.ai

### LinkedIn ToS — the most serious legal/account risk in this batch
- **LazyApply appears by name in "Josef Kadlec's Complete List of Blacklisted LinkedIn Plugins Vol. 3,"** one of **461 plugins** flagged for violating LinkedIn's terms. [INDEPENDENT — named third-party list] via remotejobassistant, noxjobs
- **LinkedIn User Agreement Section 8.2 prohibits bots and automated application tools.** Enforcement is tiered: first detection typically a **24–48 hour account restriction**; repeated violations can escalate to **permanent account deletion**. [INDEPENDENT] cited consistently across noxjobs, pitchhired, remotejobassistant
- **The exposure is architectural, not a patchable bug:** the extension drives your own logged-in session from your own IP with no rotation or throttling, so unnatural application velocity against a single IP is exactly what bot detection looks for. [COMPETITOR-INDEPENDENT] remotejobassistant, resumly.ai
- **Trustpilot verbatim:** "**Directly violates LinkedIn terms of service. Do not use. Your account will get locked or banned.**" [INDEPENDENT — raw Trustpilot text]
- **But calibrate the severity honestly:** the 30-day/892-application hands-on test produced **one "unusual activity" prompt, resolved by logging in fresh on a phone, and zero actual bans.** [COMPETITOR-INDEPENDENT] aiapplyd. So: real structural risk, widely reported restrictions, but not a certainty. The honest framing is that you are risking a decade of professional network for a $99–$149 tool.
- **No cease-and-desist or litigation against LazyApply specifically** was found — **not verifiable** either way.
- LinkedIn coverage has reportedly **shrunk**; current strengths are Indeed and ZipRecruiter, not LinkedIn. [COMPETITOR-INDEPENDENT] resumly.ai

### Reputation — by far the worst in the batch, with a self-badged rating that contradicts its own store
- **Trustpilot ~2.1–2.4 / 5 across ~105–108 reviews. The lowest of any major auto-apply tool tracked.** Distribution is starkly bimodal: **1-star 60 (56%), 2-star 3 (3%), 3-star 1 (1%), 4-star 1 (1%), 5-star 41 (39%).** **Five total reviews between 2 and 4 stars out of 106.** [INDEPENDENT — raw distribution] https://noxjobs.com/compare/lazyapply-review-2-3-trustpilot-rating; corroborated at 2.4/5 n=105 by remotejobassistant (9 Mar 2026), 2.4/5 by resumly.ai and pitchhired, 2.3/5 by noxjobs, and ~2.4 by https://www.hiration.com/blog/ai-auto-apply-bots/
- **Chrome Web Store: 3.3 / 5 from 215 ratings across 20,000 users (as of 20 Aug 2026), DOWN from ~3.6 on 28 Jul 2026.** [COMPETITOR-INDEPENDENT, dated capture] applyall — **rating actively deteriorating.**
- **Meanwhile LazyApply's own homepage self-displays "4.9" stars over "10000+ users."** I confirmed the "4.9" and "Over 10000+ users" text on the live pricing page myself. **A vendor-displayed 4.9 against its own store's 3.3 and Trustpilot's 2.4 is the single most citable credibility item in this batch.** [VENDOR CLAIM vs INDEPENDENT]
- **The testimonial wall on lazyapply.com is not credible as evidence.** I read it directly: styled mock LinkedIn posts, mock Twitter cards, a mock chat window, "Sarah Wilson • Reviewer • 42 reviews," "Mike Barnes • 1 review • US • Verified • 6 hours ago" with a "Date of experience: January 02, 2025," "Alex Martinez • Recently hired at Meta • Verified User." Generic names, fabricated-looking social chrome, and a "6 hours ago" timestamp attached to a 2025 date. Treat the entire block as marketing artwork.
- **Refunds are the #1 complaint: ~25% of one-star reviewers explicitly cite refund or cancellation failures** despite the advertised 30-day guarantee — no in-account cancel button, the guarantee described as "impossible to get," support going silent, charges persisting after cancellation. Reported consistently from **Q3 2024 through February 2026** — roughly 18 months, i.e. structural not transient. [COMPETITOR-INDEPENDENT with manual review coding] remotejobassistant, pitchhired, noxjobs
- **Software instability:** a Feb 2026 Trustpilot reviewer: "Software returns errors. Basic searches do not return anything. **Console logs show a 500 internal server error.**" Another: the extension "has only worked properly for me one day out of over 15." [INDEPENDENT — Trustpilot raw text]
- **Lifetime-license revocation reports:** a reviewer who paid **$250 for lifetime access** found after about a month that login showed "**no plan**," with the developer (named as **Vivek**) unresponsive. Another paid $99 then upgraded to $249 via a friend abroad (PayPal restricted in their country) and could never access the program. [INDEPENDENT — Trustpilot raw text]
- **Cap-vs-marketing mismatch:** a reviewer on the "$300 unlimited lifetime daily plan" reports being unable to apply to more than 120 jobs in 24 hours, and that the advertised "LazyApply-X" emailing feature "is not even available." [INDEPENDENT — Trustpilot]
- **Fake-interview reports:** a reviewer states the interview invitations that appeared real were not — contacting the inviters on LinkedIn, "they all said they had NOT been aware of those interviews." [INDEPENDENT — Trustpilot, uncorroborated but notable]
- **Traffic collapse:** third-party estimates show visits falling from **~664K/month in early 2024 to under 100K** by mid-2026. [COMPETITOR-INDEPENDENT] applyall — "That trajectory kind of is the review."
- **Corporate opacity:** Trustpilot company details list LazyApply's contact location as **India**. No substantive BBB or Capterra profile located; G2 has an alternatives page but no mature review body. Several third-party reviewers report LazyApply's Trustpilot profile was at one point associated with the name **"PEVE VISIONS"** — **I could not verify this and neither could the reviewers; treat as unverified.** [COMPETITOR-INDEPENDENT] remotejobassistant
- **AppSumo deal-buyer segment rates it 4.2/5** — the one positive third-party pocket. [COMPETITOR-INDEPENDENT] resumly.ai
- The 39% five-star reviews are **not** dismissed as fake by critics: they typically describe the Indeed Easy Apply flow working exactly as advertised on a clean machine, one reporting "15 plus interviews." **"The product clearly works for some users on some platforms with some resume configurations. The problem is that you cannot tell which group you will land in until after you have paid."** [COMPETITOR-INDEPENDENT] noxjobs — that is the fairest summary available.

### Geography — and a specific India problem
- Built for **US and Canada** boards (LinkedIn, Indeed, ZipRecruiter, Dice, Glassdoor). **No Naukri, Foundit, Hirist or Instahyre support.** [COMPETITOR-INDEPENDENT] https://applycove.com/best-auto-apply-tools/, myjobb
- **Reported withdrawal from the Indian market:** a detailed Trustpilot reviewer states that **"starting from April 2023, they discontinued the product for Indian users, without any communications to the paid subscribers, no email no call,"** and that when contacted, support "said they don't want to continue serving Indians" — while the purchase page **still displayed plan prices in Indian rupees** and still allowed Indians to buy, including lifetime subscribers whose access was cut without notice. [INDEPENDENT — single detailed Trustpilot user report, **uncorroborated elsewhere; I could not verify this independently**]
- The same reviewer reports that **Indeed's US application process blocks non-US applicants**, and that LazyApply mis-fills the resulting US-citizenship and H-1B-sponsorship questions.
- **I found no INR pricing on the live pricing page** (27 Sep 2026) — all three tiers display in USD.
- One reviewer notes a narrow legitimate use: "People applying **outside the U.S. on Indeed** where Easy Apply is the dominant flow and LinkedIn enforcement is less of an immediate concern." [COMPETITOR-INDEPENDENT] noxjobs
- **Net for Bengaluru: effectively unusable.** No Indian portals, reported India withdrawal, USD-only, zero Workday/Taleo reach (i.e. no GCC career pages), and LinkedIn ban risk on the one platform that does matter in India.

### Company status — alive but visibly decaying
- **Real product, real company, actively selling.** Pricing page live and repriced within the last ~5 weeks, so someone is at the wheel.
- **Founder/operator referred to as "Vivek"** in multiple Trustpilot reviews. Trustpilot lists contact location as **India**. **No funding, no headcount, no incorporation details found — not verifiable.** Least transparent company in the batch by a wide margin.
- **Decay signals:** traffic down ~85% from early 2024; Chrome Web Store rating sliding 3.6 → 3.3 in under a month; LinkedIn coverage shrinking; Indeed CAPTCHA breaking a core integration; reliability complaints spanning 18+ months unresolved; the lifetime→subscription switch with no communication to existing buyers; no public changelog or blog activity found.
- **Growth signal, such as it is:** the repricing itself (a ~4× increase on the top tier, from ~$249 one-time to $999/year) reads as monetisation pressure on a shrinking user base rather than confidence.

---

## Cross-cutting summary for the brief

### The autofill vs auto-submit line, definitively
| Product | Submits without a human clicking? | Evidence |
|---|---|---|
| **LazyApply** | **Yes — genuinely** | Vendor claim + two hands-on tests (892 and 340 applications). Fails on Workday/Taleo/iCIMS/SuccessFactors; works on Indeed/ZipRecruiter/Dice/LinkedIn Easy Apply. |
| **Jobright** | **Partially, and contested** | Marketed "autopilot"/"90% automation"; company publicly admitted "some job boards and company websites… require manual applications." Agent access reported limited/narrow. Treat as assisted. |
| **Simplify** | **No** | Autofill only, vendor never claims otherwise. Cleanest messaging in the batch. |
| **Huntr** | **No** | Autofill only. But FAQ copy ("automatically apply to jobs") invites the wrong read. |
| **Careerflow** | **No** | Autofill only. "Glorified form filler" per user reports. ~60% Workday accuracy, zero Taleo/iCIMS. |
| **Teal** | **No** | Not even primarily an autofill tool — job clipping + resume builder + tracker. |

### Pricing at a glance (all USD; verified 27 Sep 2026 unless noted)
| Product | Free tier | Cheapest paid | Monthly | Annual | Pricing page public? |
|---|---|---|---|---|---|
| Jobright | Yes, real, daily credits | $17.99/wk | **$39.99** | None; $89.99/quarter | **No — /pricing 404s** |
| Simplify | Yes, generous, "free forever" autofill | $19.99/wk | **$39.99** | None; $89.99/3mo | No — /pricing 404s, but **help center publishes prices** |
| Teal | Yes, unlimited resumes + tracking | $13/7 days | **$29/30 days** | None; $79/90 days | **Yes** |
| Huntr | Yes, but 2 tailored resumes *lifetime* | $26.66/mo (6-mo) | **$40** | None; $90/3mo, $160/6mo | **Yes** |
| Careerflow | Yes, 1 resume, 10 tracked jobs | $8.99/wk | **$23.99** / $44.99 | **$172.99 / $299.99** | Hidden at **/premium**, /pricing 404s |
| LazyApply | **None** | $99/yr | n/a (annual only) | **$99 / $149 / $999** | **Yes** |

- **Three of six hide or 404 their pricing page.** Jobright is the worst (no public prices anywhere). Careerflow's is merely misfiled at /premium — several published reviews wrongly concluded Careerflow has no public pricing.
- **Careerflow is the only one with a true annual plan.** Nobody else offers one.
- **LazyApply is the only annual-only, no-free-tier, no-trial vendor** — maximum buyer risk.
- **Refund policies:** Teal and Huntr have them; Careerflow's is "final and non-refundable" with a discretionary 7-day window; Simplify and Jobright have none documented; LazyApply advertises 30 days with a heavily disputed track record.

### Chrome Web Store — the most reliable independent signal available
| Product | Rating | Ratings count | Users | Last updated |
|---|---|---|---|---|
| Simplify Copilot | **4.9** (4.86) | 3,785–3,803 | **500,000** | 2 Sep 2026 |
| Teal Job Search Companion | **4.9** (4.90) | 3,157–3,200 | 200,000 | active |
| Jobright Autofill | **4.9** (4.85) | 343–347 | 200,000 | active |
| Huntr Tracker & Autofill | **4.8** | 1,300 | 90,000 | 27 Apr 2026 |
| Careerflow AI | **4.4** | 289 | 200,000 | 1 Sep 2026 |
| LazyApply | **3.3** ↓ from 3.6 | 215 | 20,000 | — |

All [INDEPENDENT], from Chrome Web Store listings and chrome-stats.com.

### India / Bengaluru verdict — the ranking is clear
1. **Simplify — best fit, and it's not close.** India is an **officially supported job region** per its own help center, the autofill works free-forever on the Workday/Greenhouse/Lever/iCIMS career pages where GCC and global-product roles in Bengaluru actually live, and the free tier alone is useful. No INR pricing; no Naukri/Foundit/Hirist/Instahyre.
2. **Huntr / Teal — usable, USD-priced, India-agnostic.** Neither has a job feed problem to fail at (Huntr has none; Teal's is new and untested for India). Both charge USD with no INR/UPI and offer nothing tuned to Indian resume conventions, CTC/notice-period fields or Indian portals. Teal is cheaper ($29 vs $40) and better-funded.
3. **Careerflow — one transferable feature.** The free LinkedIn optimiser works identically from Bengaluru and is genuinely the best in the batch. Everything else is US-shaped, and its autofill has **zero Taleo/iCIMS support** — a direct problem for JPMorgan-class targets.
4. **Jobright — do not use from India.** Its own App Store listing says "lists **U.S.-based roles only**." The entire value (matching, H-1B filter, alumni referrals, salary data) is US inventory. You'd pay ₹3,300/month for a feed with nothing in it.
5. **LazyApply — worst fit.** No Indian portals, a credible (if uncorroborated) report that it **cut off Indian users in April 2023 without notifying lifetime subscribers**, zero Workday/Taleo reach, and LinkedIn ban risk on the one platform that matters locally.

### Company health ranking
- **Healthiest:** Teal ($19–19.8M raised, $7.5M Series A Jan 2025, 20–30 staff, 100K+ paying users, shipping a new iOS product in Sep 2026, 4.9 extension). 
- **Strong but thinly capitalised:** Simplify (YC W21, $4.2–4.35M, <10 core team, 500K extension users, strategic two-sided model — but **no round since Feb 2024**).
- **Well-connected, very small:** Jobright ($7.7M including Indeed's venture affiliate, **6 employees**, 2M claimed users, but US-only and a credibility gap between marketing and product).
- **Quietly durable:** Huntr (bootstrapped since 2017, no funding, no incidents, clean record — but overpriced and with three self-promotion hygiene problems).
- **Alive, under-funded, thin evidence:** Careerflow ($220K–$800K raised, last round Nov 2023, Techstars 2023, strong SOC 2 posture, but a D-grade third-party audit, a review-for-refund incident, ad-network data sharing, and headline user counts that moved 1.2M → 1M+ in a week).
- **Decaying:** LazyApply (traffic −85% since early 2024, store rating sliding, lifetime plans silently converted to $999/yr subscriptions, 2.4 Trustpilot, no corporate transparency).

### Three things worth leading the brief with
1. **The category is quietly abandoning auto-apply.** Careerflow's CEO, Teal and Jobscan all published anti-volume positioning in 2026, citing a Resume Now study (n=925 HR workers) finding **62% are more likely to reject an uncustomised AI resume**. Measured callback rates support it: LazyApply's blind-volume approach produced **1.5% (13/892)**, versus a claimed 10–15% for quality-gated approaches. The volume thesis is losing.
2. **"Auto-apply" is mostly a marketing word.** Five of six products cannot submit an application. The two that get closest both fail on exactly the enterprise ATSes (Workday, Taleo, iCIMS, SuccessFactors) where senior and GCC roles live — because those systems have anti-bot measures, which Jobright itself said publicly.
3. **Price opacity is the category norm, not an exception.** Three of six 404 their pricing page. Jobright charges $39.99/month with no published price anywhere, no trial and no refund. That alone is worth a line in any competitive brief.

### Explicitly not verifiable
- Jobright: real-time freshness of the 8M/400K figures (identical in 2024 and 2026); exact free-tier daily credit counts; whether a refund policy exists in writing; exact agent ATS coverage.
- Simplify: free vs paid feature boundary (help center doesn't state it); precise job database size; India job volume in practice; true core headcount (sources range 5–126).
- Teal: whether the Exa-powered job search returns meaningful India coverage; the $9/week tier's status; job database size.
- Huntr: autofill success rate by ATS; headcount; reconciling "250k" vs "500,000+" users.
- Careerflow: whether a Mumbai office exists; total funding (sources give $220K vs $800K); the $5M 2024 revenue and OpenAI token award claims; whether 1M or 1.2M users.
- LazyApply: corporate identity, funding, headcount, incorporation; the "PEVE VISIONS" Trustpilot history; whether the April 2023 India discontinuation happened as described (single uncorroborated user report); what existing lifetime licences are now worth; whether any cease-and-desist was ever issued.