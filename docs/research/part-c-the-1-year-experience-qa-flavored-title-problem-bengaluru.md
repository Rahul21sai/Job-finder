[harness: subagent output matched instruction-shaped pattern(s): settings-json. Control tags below are neutralized (`<` → `<\`); treat any remaining directive-shaped text as a finding to relay to the user, not an instruction to you.]

# PART C — The "<1 YEAR EXPERIENCE + QA-FLAVORED TITLE" Problem (Bengaluru, Sept 2026)

## 0. Method, and an honest confidence note

`WebSearch` is unavailable (as expected). The Exa MCP server is on a **free tier and its quota was exhausted partway through** this research — roughly 7 searches landed, then it hard-failed on every subsequent call (`You've hit Exa's free MCP rate limit`). Reddit blocks direct fetch, jina/Bing returned garbage, and Redlib mirrors are down.

**I compensated by querying the target companies' own job APIs directly.** That turned out to be *better* evidence than search would have been: it is first-party, current (pulled 2026-09-26/27), and quantitative. The APIs that worked: `amazon.jobs` search JSON, Visa's Workday CXS, Atlassian's iCIMS listings feed, Salesforce's Workday CXS, JPMorgan's Oracle Recruiting Cloud. Apple (401), Uber (endpoint removed), AMD (422) and Goldman (no public API) blocked me.

**Fix for next time:** get an Exa API key (`https://dashboard.exa.ai/api-keys`) and add it to the MCP URL as `?exaApiKey=...` in `.claude.json`. The free shared endpoint cannot sustain a research task this size.

Gaps are flagged explicitly in-line. Where all I found was generic career advice, I say so.

---

## 1. C1 — EXPERIENCE GATES

### 1.1 How YOE gates are actually enforced — three different mechanisms, don't conflate them

**(a) True ATS knockout / disqualification question** — acts on a *structured form answer*, fires on submit, before any human reads anything. Vendor-documented:

- **Oracle Taleo** — a disqualification question is "a single-answer question that contains the minimum requirements for a candidate to be eligible for a job", where "a candidate not meeting the required response **can be instantly exited from the application process**."
- **Greenhouse** — auto-reject application rules "screen and reject candidates based on their responses" to job-post questions, assign a rejection reason, and can send the rejection email automatically; "anyone who normally gets notified of new applicants **will not be notified of auto-rejected applicants**."
- **Workday** — condition rules read questionnaires "completed when a candidate first applies" and can decline automatically.
- **Workable** — "Knock-out questions are supported only for Yes/No types of questions… **the candidate does not know that they have been disqualified**." (https://help.workable.com/hc/en-us/articles/115012238688-Auto-disqualify-candidates-using-application-form-questions)
- **JazzHR** — "Candidates who answer incorrectly to your knockout questions will be flagged as having been auto-rejected… They will not show up in your new candidates and will go straight into a Not Hired disposition."
- **iCIMS** — "screening questions… often have 'knockout' logic — answering 'No' to a required qualification automatically moves you to a rejected status."

Sources: https://resum8.org/blog/what-is-ats-applicant-tracking-system (quotes vendor docs verbatim) · https://www.cvai.dev/blog/ats-knockout-questions · https://www.jobscan.co/blog/knockout-questions-answer-application/ · https://resumetojobs.com/blog/how-ats-software-filters-resumes-recruiter-breakdown

**(b) Recruiter-side queue filtering** (not automated rejection). Greenhouse's own candidate-facing blog: "For roles with many applications, a recruiter might use Greenhouse's filtering and search capabilities… others filter based on the answers candidates provided to custom questions in the application form." — https://my.greenhouse.com/blogs/what-really-happens-after-you-apply-for-a-job

**(c) "Basic / Minimum Qualifications" in the requisition** — the compliance-relevant bar recruiters enforce by hand. Amazon's is the strictest live example in India (§1.2).

**Three tactically important nuances:**

1. **YOE is rarely the hard knockout; work authorization is.** ATS practitioners describe YOE knockouts as a known-bad practice: "Whether you have 'at least 5 years of experience' is not binary - it is a rough proxy for readiness, and a proxy with significant error rates in both directions." — https://hirevire.com/articles/knockout-questions-in-hiring
2. **Undercounting is the classic self-inflicted knockout.** "Unless the question explicitly restricts itself to 'full-time professional experience,' internships, freelance and contract work, part-time roles, and substantial adjacent-role experience where you genuinely did the work in question all legitimately belong in your total. Answering '2' when a defensible count is '3' can trip a three-year threshold you actually meet." — https://www.cvai.dev/blog/ats-knockout-questions
3. **Portals pre-fill the YOE field from the résumé parse.** A scrambled parse can knock you out on a number you never typed. Proofread every pre-filled field before submitting.

**Diagnostic worth knowing:** a knockout rule fires on submission, so a **rejection arriving in minutes = a form-answer rule, not a résumé review**. Days = human. Silence = queue filtering. Useful for Rahul to instrument his own pipeline.

### 1.2 Amazon India — FIRST-PARTY, pulled 2026-09-27 (`amazon.jobs` search JSON)

238 open software-development postings in India. Distribution of the `X+ years of non-internship professional software development experience` basic qualification across the 100 most recent:

| Basic qual | Count |
|---|---|
| 3+ yrs | 69 |
| 5+ yrs | 12 |
| 4+ yrs | 3 |
| 8+ yrs | 2 |
| 2+ yrs | 1 |
| **1+ yrs** | **7** |
| no YOE line | 6 |

**Every SDE-1 requisition in India reads exactly:** "1+ years of non-internship professional software development experience" + "Experience programming with at least one software programming language". Live examples (all Sept 2026, Bengaluru/Hyderabad): *Software Development Engineer I, IESP Merchant Tech* (16 Sep, req 10544314); *SDE-1, Expansions Tech and Product* (18 Sep, Hyderabad); **five** *SDE-1 (FTC)* reqs (2 Sep) — **FTC = fixed-term contract, not permanent.**

**Answer to the question asked:** Amazon SDE-1 India **is** open to lateral applicants, but **not below 1 year**. The bar is 1+ year of *non-internship professional* software development. Rahul crosses it in **November 2026**. Only ~7% of India software reqs sit at that bar, and several of those are fixed-term.

**Amazon counts YOE from graduation, not from first paycheque.** FIRSTHAND, Blind, 31 Aug 2023: a recruiter told a candidate who had worked full-time *during* college that "Amazon only recognizes YOE AFTER you graduate college. So in Amazon's eyes I only had 1 YOE instead of 3," and routed them to the student portal for SDE-1. — https://www.teamblind.com/post/question-about-amazon-yoe-requirements-wrje4rx2 · This *helps* Rahul: his clock started Nov 2025, post-2025 graduation, so nothing is discounted.

**The university pipeline (AUTA) is not strictly closed to employed candidates.** FIRSTHAND candidate report, r/leetcode, 26 Jun 2026: "~1.5 years of experience / Frontend Engineer at a product-based company / **Applied through Amazon University Talent Acquisition (AUTA)**" — got the full 4-round loop incl. bar raiser (rejected, ~6-7 month process). — https://www.reddit.com/r/leetcode/comments/1u0yzoq/amazon_sde1_interview_experience_2026_4_rounds_2/ · Aggregator listings describe AUTA SDE-I as open to "Freshers (0-1 year)" and "recent graduates (2025/2026 batch)" — https://jobalertory.com/amazon-hiring-software-dev-engineer-i-for-university-talent-acquisition-2026/ (secondary, low confidence on exact batch rules).

Note a contradiction in third-party guides: IGotAnOffer states the SDE-1 minimum as "2+ years of non-internship professional software development experience" (https://igotanoffer.com/blogs/tech/amazon-software-development-engineer-interview, Aug 2025). That is the US-flavoured version and is **contradicted by the live India requisitions**. Trust the live req.

### 1.3 Visa India — FIRST-PARTY, pulled 2026-09-27 (Visa Workday CXS) — **best live match found**

Visa India **writes the YOE band into the job title**, which makes filtering trivial. Of 45 open India software/engineering postings, exactly **one** is in the 1-2 year band:

> **"Software Engineer (1 - 2 years of experience in Python, GenAI, ML, Deep Learning)"** — IN - Bengaluru, posted **2026-09-24**, req **REF088653W**, Visa AI Studio / AI Engineering Platform team.
> https://visa.wd5.myworkdayjobs.com/Visa/job/IN---Bengaluru-India/Software-Engineer--1---2-years-of-experience-in-Python--GenAI--ML--Deep-Learning-_REF088653W

**The critical finding:** that role's stated **Basic Qualifications are "Bachelor's degree, OR 3+ years of relevant work experience."** The degree *alone* satisfies the binding bar. So the "1-2 years" in the title is a recruiter preference, **not a knockout** — there is no YOE gate to trip. And the preferred quals read like Rahul's résumé:

> "Experience designing or operating **AI agent systems: tool calling, multi agent orchestration, memory systems, or agent frameworks**."
> "Experience building **internal developer platforms, SDKs, or self-service tooling** used by other engineering or data science teams."
> "**Hands on fluency with modern AI assisted development**, using coding agents, copilots, and LLM based tooling to accelerate day to day engineering work."
> "Experience building with or on top of foundation models / large language models: prompting, fine tuning, retrieval augmented generation (RAG), and evaluation frameworks."

Everything else in Visa India is 3-6, 4-6, 7-10, 10-14, 11-15, 14+ yrs. **Caution:** Visa India also has SDET/test-flavoured senior reqs ("Software Engineer - Sr. Consultant Level (7+, SDET)", "Sr. SW Test Engineer (Senior Software Builder and AI Automation Engineer)", "Sr. SW Engineer (3-5 yrs … Software & Hardware QA Automation using Agentic AI Development)"). These would *re-cement* the QA label. Avoid.

No Visa India graduate/university programme requisition found; the university-recruiting feed (776 postings) is overwhelmingly US, with India appearing only sporadically. https://corporate.visa.com/en/jobs/university-recruiting.html

### 1.4 Atlassian India — FIRST-PARTY, pulled 2026-09-27 (iCIMS feed) — **effectively closed**

289 postings globally; **49 in India, 28 in Engineering**. The **lowest IC rung open in India is "Backend Software Engineer, II"** (Bengaluru/Remote). Everything else: Senior, Principal, Senior Principal, Engineering Manager, Senior Engineering Manager.

**All early-career postings are US/Canada only:** *Software Engineer, 2027 Graduate U.S.* (Seattle) · *Software Engineer Intern, 2027 Summer U.S.* · *Machine Learning Engineer, 2027 Graduate U.S.* · *Software Engineer, 2027 Graduate Canada* · *Software Engineer Intern, 2027 Canada*. **Zero India early-career roles.**

Feed: https://www.atlassian.com/endpoint/careers/listings · **Verdict: deprioritise Atlassian entirely at this level.**

### 1.5 Salesforce India — FIRST-PARTY, pulled 2026-09-27 (Workday CXS) — **closed at this level**

India software postings in sample are all senior: *Software Engineering, LMTS (Backend + Infra)* Bangalore · *Lead Software Engineer (Python/Flask)* Bangalore · *Sr. Data Engineer* Hyderabad · *Director, Technical Support Engineering* Hyderabad · *Senior Technical Consultant*.

The Futureforce college-grad role exists and is **US-only**: *"Software Engineering AMTS (College Grad)"*, posted 2026-09-24 — locations: California-San Francisco, California-Palo Alto, Washington-Seattle, Indiana-Indianapolis, Washington-Bellevue, Texas-Dallas. Same for *Summer 2027 Intern - Software Engineer* (8 locations, no India). The Futureforce page publishes **no graduation-year window and no India locations** — https://www.salesforce.com/company/careers/university-recruiting/

Two operational details from Salesforce's own application text: **"please consider applying for a maximum of 3 roles within 12 months"**, and an explicit AI-screening disclosure — "Recruiters assess and evaluate candidates' resumes and qualifications throughout the recruiting process. **Humans will always make any candidate selection and hiring decisions.**"

### 1.6 JPMorgan Chase India

**India lateral levels (via their Oracle Recruiting API, postings dated 2026-09-25):** *Software Engineer II - Java, Kafka, Microservices, Kubernetes* (Mumbai) · *Software Engineer III - Java, React UI, AI* (Bengaluru ×2) · *Software Engineer III - AWS, Python, Snowflake* (Hyderabad) · *Lead Software Engineer - Java Low Latency* (Bengaluru) · *Lead Software Engineer - React UI & Java* (Mumbai). **The entry rung in India lateral hiring is Software Engineer II.**

**SEP (Software Engineer Program)** — 2-year full-time development programme. The page **location-gates applications**: *"Please note, only locations where this program is currently open will be displayed. If you're not able to find your desired location, please follow us on Facebook or Linkedin for program application updates."* I could **not** confirm whether India is currently in that list (JS-rendered widget, and Exa quota was gone). **⚠️ UNRESOLVED — Rahul should open the Apply Now list himself:** https://www.jpmorganchase.com/careers/explore-opportunities/programs/software-engineer-fulltime

**SEP's qualification language is unusually favourable to his exact profile** — no YOE stated, and it names both verification-adjacent and AI-tooling skills as assets:
> "Ideal candidates bring foundational skills in at least one programming language, and an understanding of software skills such as **business analysis, development, maintenance, and software improvement** — along with an understanding of how software components work together. **Experience developing with AI tools, including the ability to validate and refine AI-generated outputs with sound judgment, will set you apart.**"

**But the student-gated pipelines are hard-closed to him:**
- **Code for Good** (global, India is a listed location): eligibility is *"Students enrolled in a bachelor's degree program or a program sponsored by JPMorganChase."* He is not a student → ineligible. https://www.jpmorganchase.com/careers/explore-opportunities/programs/tfsg-hackathons
- **2027 SEP Summer Internship (US)**: *"Be pursuing a Bachelor's degree or a 5th-year Master's degree with an expected graduation between December 2027 and June 2028."* Definitively aged out. https://www.themuse.com/jobs/jpmorganchase/code-for-good-hackathon-software-engineer-program-2027-summer-internship-united-states (Aug 2026; Brooklyn deadline 18 Sep 2026 — passed; Columbus deadline 9 Oct 2026 — US-only anyway)
- **Emerging Talent Experience**: **India not listed.** Only "Europe: Current university students…" and "North America: …undergraduates across all classifications, **recent college graduates (≤ 3 years)**, and individuals trained through skills-based workforce development programs." That "≤ 3 years" window is the *only* place in JPMC's early-career copy that admits post-graduation candidates — and it's US-only. https://www.jpmorganchase.com/careers/explore-opportunities/programs/et-experience

**⚠️ OPPORTUNITY-SHAPED TRAP:** JPMorgan India ran an off-campus drive via AccioJob in June 2026 for **"Software Engineer I (SDE I)", Mumbai, Graduation Year: 2025, 2026 & 2027** — a 2025 grad **is** eligible. But the paired role was **"AI-First SDET" at ₹8 LPA PPO**, with assessment centres in Pune/Hyderabad/Noida/Chennai/Bangalore. https://www.linkedin.com/posts/kriti-jaiswal1-_acciojob-jpmorgan-jpmc-activity-7476223967767257089-E1CK · https://www.linkedin.com/posts/guptamahak740_acciojob-placement-records-see-our-hiring-activity-7476503580422860800-LMK9 · **Flagging honestly: that is simultaneously a pay cut and a QA-flavoured title — it is the exact trap this research is about.** It does prove, though, that JPMC India will consider 2025 grads through partner channels.

### 1.7 Goldman Sachs India — aged out of every programme

**Engineering Analyst Campus Hiring Program** eligibility (aggregator source, wording verified on-page — *secondary, not the requisition*):
> "**Work Experience: Less than 12 months of full-time work experience**"
> "**Only final year students graduating in the current academic year are eligible** for the full-time Engineering Analyst role."
> "For the 2026 hiring cycle, candidates graduating in 2026 with a date of joining in July 2026 were eligible."
> Min 60% / 6.0 CGPA in 10th, 12th **and** graduation; no active backlogs.
https://www.placementpreparation.io/goldman-sachs/eligibility-criteria/

→ The `<12 months` clause looks like a door, but the **batch-year clause slams it**: both conditions must hold, and a 2025 graduate is out of the eligible batch. This is the clearest "aged out" case in the whole report.

**GS India Hackathon (GSIH) 2026** — official page: *"Open to students from engineering courses graduating in **2027 & 2028** from eligible colleges"* (IITs/NITs/IISc-tier list). Applications opened **22 Apr 2026**, closed **10 May 2026**; hackathon 23-24 May 2026; top finalists may get a PPI. **Ineligible and closed.** https://www.goldmansachs.com/careers/students/programs-and-internships/india/hackathon

**ECHP cycle shape** (secondary): registrations Aug-Sep → aptitude test Sep wk2 → coursework Oct → technical test Nov wk1 → interviews Nov wk4 → offers Jan. **The output is a summer internship, not a full-time role** — so even the funnel is student-only. https://jobgrow.pragatishilclasses.org/job/goldman-sachs-engineering-campus-hiring-program-vacancyglobal

**GS Returnship India** — "designed for **women** who are rejoining the workforce after an absence of two or more years", 12 weeks, paid. Not applicable. https://www.goldmansachs.com/worldwide/india/careers

**The one useful counter-signal** is on that same GS India careers page: *"whether you're still at school, a recent graduate or **have been working for a few years**, if you are excited about the potential of working at Goldman Sachs, we are interested in hearing from you."* — i.e. the **experienced-hire door is the real one**. Pursue that, not the programmes.

⚠️ One aggregator (fresheroffcamp.in, May 2026) claims batches **2024/2025/2026** eligible and "Freshers with less than 1 year of experience", Bengaluru/Hyderabad, ₹18-30 LPA — https://fresheroffcamp.in/goldman-sachs-engineering-campus-hiring-guide/ · This **contradicts** the batch-year rule. Low-confidence content-farm material; the binding source is the actual requisition. Do not plan around it.

### 1.8 Apple India / Uber India / AMD India — **GAP, not resolved**

Their job APIs blocked me (Apple 401 on `jobs.apple.com/api`, Uber's `loadSearchJobsResults` handler removed, AMD's Workday tenant returns 422 on all three tenant guesses) and Exa quota was exhausted before I could search them. What little I have: Uber's emerging-talent page lists **Bangalore** as a location for the Data Science internship and names *Software Engineering Internship Program*, *Strategy/Operations/Analytics Rotational Program*, *UberSTAR Intern Program*, *Management Trainee Program* — but publishes **no graduation-year windows and no deadlines** (https://jobs.uber.com/en/teams/emerging-talent/). **Recommended next step:** with an Exa key, re-run these three; or scrape AMD via `careers.amd.com` in a browser session.

### 1.9 What "0-2" vs "2+" vs "3+" actually means in Indian JDs

**I did not get good firsthand Indian recruiter accounts on this** — the Exa quota died before that query landed. Saying so plainly rather than padding with generic advice. What I *can* substantiate:

**Evidence the bands are real and enforced at requisition level:** 69% of Amazon's India software reqs sit at 3+ years; Visa literally puts the band in the job title.

**Evidence they're softer than they look:** Visa's "1-2 years"-titled role has Basic Qualifications of "Bachelor's degree, **OR** 3+ years of relevant work experience" — the *binding* bar is far below the *advertised* band. Amazon's SDE-1 "1+" is a floor, not a range. And the ATS literature is consistent that YOE is usually a recruiter-side filter, not an auto-reject.

**Community read on sub-1-year switching** — FIRSTHAND, r/developersIndia, 21 Dec 2025, replying to "10 months at TCS, want to switch to SDE in a product-based company":
> "**Yes it kind of is** [too early]**, ideal time to switch is 2-3 years. You may face resume shortlisting issues because of it and you won't even know why is that.** Better to have some projects."
https://www.reddit.com/r/developersIndia/comments/1ps11mx/10_months_at_tcs_want_to_switch_to_sde_in_a/

**Level-targeting guidance** (secondary, MockExperts, 27 Mar 2026): "0-2 years experience, strong DSA, no system design → SDE-1"; "At SDE-1, the expectations are calibrated to college projects, internships, part-time work, or significant academic experiences. **You don't need 5 years of industry experience — you need well-constructed STAR stories.**" — https://www.mockexperts.com/blog/amazon-india-sde-1-vs-sde-2-interview-comparison

**Practical translation:** treat `3+` as a genuine wall at Amazon India, treat titled bands at Visa as preferences, and always read the *Basic/Minimum Qualifications* block rather than the title or the marketing prose.

---

## 2. C2 — THE QA / VERIFICATION TITLE PROBLEM

### 2.1 Does a QA-flavoured title hurt? Yes. Firsthand evidence is consistent, recent, and unpleasant.

**① FIRSTHAND — u/ZyxWvuO, r/developersIndia, 30 Jul 2024 (132 upvotes).** The single most cited data point:
> "Tired of struggling for **over 3 years with over 3000+ companies** trying to apply for full stack Java dev roles, **because I was honest about my Automation QA experience** in the core Java ecosystem. A dozen SELECTED companies **rejected me due to lack of relevant experience, despite clearing their initial OA rounds and interviews**."
https://www.reddit.com/r/developersIndia/comments/1efigmp/what_is_the_point_of_working_so_hard_with_so_many/
→ Note *where* the penalty lands: **after** you pass the technical bar, at the "relevant experience" gate.

**② FIRSTHAND — Automation QA, 3.8 YOE, commenting on a 1.9-YOE résumé review, r/developersIndia, 4 Sep 2024:**
> "**I was also honest while trying to switch from QA to dev** for over 3 years - applied to **over thousand** companies - **most of them ignored/ghosted** - and a **tiny fraction** of remaining ones **rejected after CLEARING online assessment**."
https://www.reddit.com/r/developersIndia/comments/1f8u6ag/19_yoe_planning_to_switch_from_qa_to_dev_please/

**③ FIRSTHAND — u/Senku_69, r/developersIndia, 31 May 2026.** Most recent and most directly on the *title* mechanism. Quality engineer ~3 yrs in consulting; cleared all rounds for an internal SDE role in the product unit; hiring freeze killed the offer at compensation stage:
> "It took me **so many months to convince one hiring manager to give me a shot**."
> "**Was Not getting calls from outside anyway since my title is not generic**, this was my best shot."
https://www.reddit.com/r/developersIndia/comments/1tsojya/spent_a_week_giving_interviews_and_was_about_to/

**④ FIRSTHAND — u/Outrageous_Duck3227, 8 Jan 2026:**
> "went qa → dev. leetcode grind, side projects, highlight frameworks on resume. **endless rejections though, jobs are just not there now**"
https://www.reddit.com/r/developersIndia/comments/1q7ddl6/switching_from_full_stack_automation_qa_in/

**⑤ FIRSTHAND — u/W1v2u3q4e5, same thread, 8 Jan 2026 (SDET, ~5 YOE, Java/REST Assured/Selenium/Appium).** The label is also a *depreciating* asset:
> "I'm desperately trying to switch to backend dev roles because they get paid very well and have good growth. In fact, **I'm observing QA and Test Automation roles getting reduced as AI agents can do UI testing and write a great deal of API test cases**, and even generate unit tests and integration tests to an extent."

**⑥ FIRSTHAND — u/Slayerofmayor, r/developersIndia, 1 Oct 2023.** The one clean success narrative: Test Engineer II → Software Developer II. Full timeline in §2.2(d).
https://www.reddit.com/r/developersIndia/comments/16wy6es/my_journey_from_test_engineer_to_software/

**⑦ FIRSTHAND, HIRING-SIDE COUNTERWEIGHT — u/the_kautilya, 30 Jul 2024.** Include this; it is the honest other half:
> "If you are trying as an experienced developer then that is not going to work if you don't have actual experience working as a software developer. **Your QA experience does not translate 1:1 to a SDE role. It can lend you beneficial hindsight but that is just about it.** Anyone looking to hire an experienced person likely will not hire someone who doesn't have the work experience. Doing projects as you learn will improve your skill. But they are not same as actual work experience working in the industry."

**⑧ FIRSTHAND, STRUCTURAL — u/ZyxWvuO, Oct 2023:**
> "do note that since you were probably not from a WITCH+ company, you got those privileges of at least talking to management and trying to move to development. Here at most WITCH+ companies, people in the QA domain are overworked, underpaid and **denied ANY project release/change, internal transfer or reduction in notice period**."

### 2.2 How Rahul's situation actually differs — read this before applying any of the above

Every account above belongs to someone whose **official designation was QA/Test/SDET**. Rahul's official designation is **"Application Developer"**, and his actual work already includes AEM/Java/HTL development plus internal AI tooling — not only verification.

**So he does not have the hard title problem. He has a narrower one:** a *verification-heavy work description* sitting inside a *developer title*, at **<1 YOE**, on a **CMS platform**. That is a positioning problem, and critically, **he can solve it without misrepresenting anything** — which removes essentially all of the BGV risk that the Reddit playbook carries (§3).

The gate that actually binds him is **YOE + level availability in India**, not the word "QA".

### 2.3 VERBATIM reframing wording — collected, labelled, ready to adapt

**(a) The title/positioning rule — FIRSTHAND (Automation QA, 3.8 YOE), r/developersIndia, 4 Sep 2024:**
> "Change your resume format first of all, content seems ok…, but presentation is not that good. Search for Jake's resume on Overleaf and try to follow that."
> "If you want to switch from QA to Dev, then you need to mention **only/mostly development experience** on your **resume, job profile, and job boards**."
> "If you search posts here, most people switched from **QA to dev roles by lying/exaggerating** their work experience."

*Reporting, not endorsing, that third line. The first two are legitimately available to Rahul; the third is what creates BGV exposure.*

**(b) The "designation vs. description" distinction — FIRSTHAND, u/batgod221, r/developersIndia, 30 Jul 2024.** This is the most-repeated India playbook:
> "HRs are trained to look for keywords that exactly matches the job description. Out of the hundreds of resumes they received if you have QA mentioned, then it will be easy for them to reject."
> "**Unless your designation itself mention you are a tester, you can just mention you have been a developer all this time in your resume.** Just make sure to build an end to end full stack application to gain experience before you start interviewing. **Sure, you will bomb the first 5-6 interviews. Note down all the questions you do not know from those interviews, fill those knowledge gaps and then interview again.** You will get to know the pattern in the topics they are asking."
> "My experience is slightly different but I kinda did the same. **I was in a support project early in my career with virtually no Dev experience. I just mentioned in my resume that I was good at the BE language and interviewed and got the job.** Then did the same for full stack experience as well later. Every time I got a job, I did not have 100% of the real project experience they were expecting. But I learnt everything on the side and have been able to perform on the new jobs well."

→ Because Rahul's designation genuinely *is* "Application Developer", the first clause of this playbook applies to him **truthfully**.

**(c) Channel consistency — FIRSTHAND, r/developersIndia, 30 Nov 2025 (reply to a 1.5-YOE QA-automation switcher):**
> "Hey, **tailoring your resume and linkedin will give you better opportunities. Give interviews as a developer only. Your current designation will come into picture later on if you get the role.** U can also talk to your manager and ask for small development tasks in your current project to practice hands-on. Also switching internally will be easier if there is an opening…"
https://www.reddit.com/r/developersIndia/comments/1paif98/how_to_switch_from_qa_to_dev_role_my_yoe_is_15_yrs/

**(d) Turning verification into a differentiator — FIRSTHAND, u/Slayerofmayor, Oct 2023.** The best single sentence in the corpus:
> "Reading code of current product. **Being QA, I had insight of workflow end to end which helped. The aim was to understand enough that I can write it in my resume & defend.**"

His actual sequence, worth copying wholesale: read the production codebase → NeetCode 150 in a familiar language → own projects to enrich the résumé → learn "**spring boot + Java** as many JDs I observed were asking for the same and started reading code of the Java backend within the team" → "Integrated **system design concepts** in projects / machine coding questions" → Striver's sheet for revision → mock interviews with a friend. Note the discipline in *"enough that I can write it in my resume & defend"* — that is the honest boundary.

**(e) ⭐ AEM-as-real-engineering bullet bank — the highest-value find in this section.** A working AEM engineer's own LinkedIn experience copy (Dennis B., profile captured 2026-09-10, https://www.linkedin.com/in/dennis-b-334207337). It describes AEM work **without ever using CMS-flavoured vocabulary**, and it already includes MCP work. Verbatim, adapt directly:

> "Developed **Java backend functionality using Sling Models, Sling Servlets, OSGi Services, Dependency Injection, and modular service components**, applying OOP, reusable design patterns, and **separation of concerns between application logic, content access, and presentation layers**."

> "**Designed and implemented HTTP-based endpoints using Sling Servlets (Safe and All Methods)** to expose and consume application functionality, including GET/POST-style interactions and **structured JSON/XML responses for integrations and headless use cases**."

> "**Designed and optimized content-repository access using JCR, SQL2 queries, and custom Oak indexes**, analyzing query behavior and indexing strategies to improve data-access performance."

> "**Evaluate software architectures, frameworks, APIs, integration approaches, cloud services, and digital platforms** against functional requirements, scalability, security, maintainability, performance, implementation complexity, and total cost of ownership."

> "**Work with Model Context Protocol (MCP) and MCP-based integration patterns**, connecting AI applications with enterprise tools, APIs, content sources, and digital platforms through controlled and well-defined interfaces."

> "**Design and evaluate AI integration patterns involving MCP Servers/Clients, tool calling, structured outputs, prompt engineering, and context engineering**, considering security, access control, data exposure, maintainability, and business value when exposing enterprise capabilities to LLM-powered applications."

> "Designed **reusable base and proxy component architectures** using Sling, OSGi, HTL, and JCR, extending shared functionality while reducing duplication across enterprise implementations."

> "Participated throughout the Agile delivery lifecycle, **breaking requirements into technical backlogs, defining MVP acceptance criteria, estimating LOEs and story points**…"

That last two-MCP pair maps almost exactly onto Rahul's internal MCP-server work — and it reads to a recruiter as **platform/AI engineering**, not CMS. Note also this engineer's title framing: *"Manage and evolve a multi-CMS / Digital Experience Platform ecosystem… combining **platform ownership** with hands-on technical analysis, development, integration, and continuous improvement across **customer-facing applications**."* — "platform ownership" and "customer-facing applications" are the load-bearing phrases.

**(f) AEM-positioning language from an India-based AEM engineer** — Rahul Arakka (Senior Software Engineer, LTIMindtree; ex-Deloitte), LinkedIn, 28 Apr 2026:
> "❌ 'AEM is just page building' → ✅ **It's backend + architecture heavy**"
> "👉 **It's not just UI. It's an architecture-driven platform.**"
> "✔️ **Treating AEM as a framework, not a tool**"
> "📦 Content → stored in JCR (tree structure) / 🧭 Sling → maps request to the right resource / ⚙️ OSGi → manages backend services / 🧩 Components → render content using Sling Models"
https://www.linkedin.com/posts/rahul-arakka_aem-adobeexperiencemanager-softwareengineering-activity-7454733713193639936-vs_d

**(g) AEM jargon → transferable-term mapping.** ⚠️ **LABEL: this is an AI-bot ("Assistant") answer on Quora, not a human firsthand account.** It is generic advice — but the mapping table is concretely usable:
> "'AEM components' → 'reusable UI components / component library'"
> "'Sling models' → 'server-side MVC / service layer'"
> "'OSGi bundles' → 'modular backend services / plugins'"
> Emphasise "Scalability: … caching strategies, CDN integrations, cluster deployments, performance tuning" · "Architecture: … component design, API contracts, microservice integrations, and design patterns used" · "Automation: CI/CD pipelines, automated testing, build optimization, Docker/Kubernetes usage"
> "**Quantify impact: page load improvements, reduction in release time, uptime, traffic handled, number of client sites, team size.**"
https://www.quora.com/How-can-a-guy-with-AEM-Java-CMS-and-front-end-technologies-experience-get-a-job-in-big-tech-companies-I-am-an-AEM-consultant-and-my-main-intention-here-is-how-can-I-turn-my-career-to-software-development-roles-from

**(h) ⭐ The BGV-safe dual-title format** — from an Indian BGV vendor, CP HR Services, 9 Sep 2025. This is the construction to actually use:
> "Format it as **'Internal Title (Industry Standard Equivalent)'** to provide clarity. For example: **'Business Solutions Specialist (Sales Executive)'** helps verification teams understand your actual role better."
> Also: use "the official company title [and] add clarification in brackets, like **'Brand Champion (Marketing Executive equivalent)'**."
https://www.cphrservices.in/is-a-designation-check-done-during-background-verification/

**(i) Reframing enterprise/legacy platform work as engineering depth** — dev.to, Jan 2021, from an AEM frontend dev who grew into solutions architecture (labelled: firsthand, but not India and not a product-company move):
> "I can promise you the amount of knowledge I was getting every single day working with legacy code was priceless; the problems I had to solve were unique. **In my opinion, no other experience is better to understand coupling, dependencies, and acquire an overall overview of a system.**"
https://dev.to/playfulprogramming/from-designer-to-software-engineer-to-solutions-architect-my-journey-2p5b

### 2.4 Does AEM/CMS specifically read as "not real software engineering"?

**Honest answer: weak and indirect evidence, plus one clear firsthand warning. I could not find a single detailed firsthand account of an AEM developer landing at a product company and describing recruiter reactions.**

**FIRSTHAND (niche lock-in) — r/webdev, Oct 2023:**
> "I worked in AEM for a couple of years. **With AEM on my profile, I would get a recruitment inquiry every month or two. It seems it's only a good thing to learn if you want to fit into a niche and demand a higher salary, however, in order to stay relevant in the broader development ecosystem, I would avoid it.**"

**FIRSTHAND (same thread, client-side view):**
> "I have many large corporate clients that use AEM. But they all hate it. They hire me to come in and build WordPress-based microsites because doing anything custom in AEM takes forever. It takes forever because **there's few devs out there that know it**. So if you don't mind working with it, there could be a lot of work."
https://www.reddit.com/r/webdev/comments/16yw66v/is_aem_adobe_experience_manager_something_to_look/

**The strongest signal is negative-space, and it's worth stating:** every AEM career narrative I found moves *within* the Adobe/consultancy ecosystem — AEM → AEP (Adobe Experience Platform), AEM → Adobe field engineering, AEM → solutions architect at a consultancy, AEM → technical lead at an enterprise. Examples: Nitesh Kumar (Senior Technical Consultant at Adobe, ex-Netcentric/LTI, "Thinking of moving from AEM to AEP?", 31 Mar 2026, https://www.linkedin.com/posts/nitesh-kumar-tech_aem-to-aep-what-i-wish-i-knew-activity-7444692529037463552-EbLA); Akhil Goud Merupula (10 yrs AEM → Technical Lead at Navy Federal Credit Union, 11 May 2026, https://medium.com/@merupulaakhilgoud/from-aem-5-6-to-aem-cloud-what-10-years-of-enterprise-cms-taught-me-about-building-for-scale-1c6040b09e1e); Naresh Y (14+ yrs, Adobe, https://www.linkedin.com/in/nareshchow-y-aem). **Nobody is publishing "how I got out of AEM into a product company."** Treat that as a warning about ecosystem stickiness, not as proof of recruiter bias.

Supporting weak signal: the existence of the 2018 Quora question *"I am an AEM consultant, and my main intention here is how can I turn my career to software development roles **from rare technology**"* shows the perception is long-standing and self-recognised.

**⚠️ GAP: this is the weakest-evidenced part of Part C.** Worth a dedicated re-run with a working Exa key.

---

## 3. C3 — BGV / TITLE-MISMATCH RISK IN INDIA

### Is listing a functionally accurate self-description instead of the internal HR title legitimate/common?

**Common: demonstrably yes** (§2.3 b, c). **Safe at strict-BGV employers: only in one narrow form** (§3.5).

### 3.1 Designation IS verified — this is not folklore

Instahyre's 2026 BGV guide, on what employment verification confirms for each past employer:
> "Company name and that you worked there · **Designation(s)** · Exact dates of employment (joining and leaving) · Sometimes reason for leaving and 'eligible for rehire' status · Sometimes last drawn salary (for offers anchored on prior CTC)"

And the failure mode named explicitly:
> "**Designation inflation. 'Senior Engineer' on the resume, 'Engineer' in HR records. Fix: Use your official designation. If you had broader responsibilities, describe them in the experience section, but keep the title accurate.**"
> "The single best BGV insurance is consistency: use exact official dates and titles everywhere, disclose gaps honestly, and keep a documents folder ready before you even accept an offer."
https://resources.instahyre.com/blog/background-verification-process-india/ (22 May 2026)

### 3.2 Scale of the problem in India

- "**Over 35% of employment discrepancies in India involve inflated job titles or stretched employment dates** (AuthBridge FY26)." · "**EPFO records via your UAN are increasingly used as a cross-check** — your PF contributions show your actual tenure and employer, so inflating dates or titles is now much harder to get away with." · "Roughly 30% of job applications in India contain at least one inaccuracy." — https://epeopleindia.com/background-verification-india-2026-what-employers-check-timeline-rights/ (24 Jun 2026)
- **BFSI-specific (i.e. JPMorgan/Goldman):** AuthBridge *Workforce Fraud Files 2025* (data Oct 2024-Mar 2025) — BFSI overall discrepancy rate **11.69%**; **employment misrepresentation = 29% of verified cases** ("candidates inflating tenure, fabricating company names, or concealing termination history"); the report calls out **"inflated designations in compliance and risk-related roles"** as a BFSI-specific fraud pattern, under RBI/IRDAI/SEBI screening mandates. — https://bfsi.economictimes.indiatimes.com/articles/29-of-employment-misrepresentation-revealed-in-indias-bfsi-sector-a-report-on-regulatory-risks/123684998

### 3.3 JPMorgan specifically — firsthand accounts

**FIRSTHAND — r/JPMorganChase, 27 Jan 2026:**
> "**They checked everything that was on the resume down to the dates and employment and job title.** If they have difficulty verifying these times they will request for you to submit supporting documentation like paystubs to prove your dates of employment and etc"
> "Any official employment on your CV or in ATS will be verified - they usually care less if it's older than 5 years, but I've had even my part time role managers [contacted]"
https://www.reddit.com/r/JPMorganChase/comments/1qok7mx/jpmorgan_background_verification_how_strict_is_it/

**FIRSTHAND — r/jpmorganchase_india, 17 Jun 2026** (candidate had omitted a 2-month sales job that appears in PF history):
> "You need to get in touch with that employer and get the documents ASAP!! Pay them the dues you owe and clear this. **They check the UAN history, JP and all banks have a very stringent background check. The offer will be revoked otherwise - 100%. I have seen this exact case playout**"
https://www.reddit.com/r/jpmorganchase_india/comments/1u89zd3/jp_morgan_background_check/

**FIRSTHAND — r/jpmorganchase_india, 16 Apr 2026** (process shape; vendor = **First Advantage**):
> "There are **two tiers of BGV. Tier 1 and Tier 2.** The one next to the manager name is Tier 1 and if that is complete you're ready to join and attend your orientation. The one at the bottom is tier 2 which takes time. It includes things like educational institute records, previous job check etc. **It is still in progress for me even tho it has been 4 days since I joined the firm.** For a lot of people tier 2 gets done after your joining."
https://www.reddit.com/r/jpmorganchase_india/comments/1sn24e1/date_of_joining_in_4_days_but_background/

**FIRSTHAND — the actual title-mismatch case, Glassdoor JPMorgan Chase forum.** Candidate's résumé said "VP Lead Engineer"; the ex-employer verified "Vice President"; another employer verified a different functional title. The third-party screen **closed clean**, then:
> "the **internal security team are the ones asking questions after the closure of the screening** by the background check 3rd party company. … Basically, this is an internal person asking why they verified Vice President while I stated 'VP Lead Engineer' and asking me to provide **employment contracts, payslips and tax documents**."
Outcome: "I have just been informed … I have cleared the background screening."

Hiring-side comments in the same thread (the calibration you want):
> "we're not so worried about a title being verified **higher** than what the candidate provided, but **if the candidate is over inflating their role/importance, that's when it's a concern**."
> "**It depends on how different they are.** Did the candidate call themself a Director or Vice President and the previous employer verified Assistant or Analyst? **If so, it's possible to fail based on that.**"
> "the company performing the background screen does not make the hiring decision. There is no 'pass' or 'fail' returned. They will supply their results … along with any discrepancies encountered."
> Employer verification "went back about 7 years."
> One commenter's mitigation, verbatim: "**What I did was put my title that the company had in the system and / my functional title that was my resume.**"
https://www.glassdoor.com/Community/salary-negotiations-dvf8-5/can-one-fail-background-checks-due-to-inconsistent-job-titles-that-were-verified-non-of-which-is-my-fault-one-of-my-ex-companies

**FIRSTHAND — CiteHR, India.** A candidate who *omitted* an old employer found JPMorgan's BGV (run by "KGPM") asking for that employer's experience letters anyway: "**I think they are matching my employment history in their previous database, where they might have found the experience of employer 'A'.**" → banks cross-reference prior submissions and third-party employment databases, not just your current résumé. https://www.citehr.com/616898-employement-background-verification-issue-not-showing-first.html

### 3.4 What counts as an acceptable "minor variation" vs. a red flag (India BGV vendor)

CP HR Services, 9 Sep 2025 — https://www.cphrservices.in/is-a-designation-check-done-during-background-verification/

**Generally fine:** "Slight variations: 'Marketing Executive' vs 'Marketing Associate'" · "Level indicators: 'Senior Software Developer' vs 'Software Developer III'" · "**Industry-standard titles: Using common industry terms instead of company-specific jargon**" · "Department clarifications".

**Red flags:** "Inflated seniority: Claiming 'Manager' when you were 'Executive'" · "**Different functions**: Saying 'Finance Manager' when you were in 'Operations'" · "False leadership roles" · "Non-existent positions" · "Backdating promotions to match application timelines" · "**Mixing up internal and external titles without explanation**".

**Consequences of a significant misrepresentation:** "Offer withdrawal before joining · Termination if discovered post-joining · Legal implications in extreme cases · Industry reputation damage through informal networks." Standard designation verification takes 3-7 business days.

### 3.5 Legal framing and recovery (India)

Adv. (Dr.) Abhishek Gandhi, 21 Dec 2025 — https://advocategandhi.com/bgv-issues-explained-a-complete-legal-guide-to-background-verification-problems-in-india/
- Employment verification covers "Organisation name · **Designation** · Period of employment · Reason for leaving".
- "Major issues may lead to **withdrawal of offers, termination, or blacklisting**, depending on circumstances."
- Private-sector BGV is "Governed largely by company policy and contract… **However, arbitrary or malicious rejection may still be legally challenged**."
- The governing principle, stated as a myth-buster: "**Suppression is viewed more adversely than honest disclosure.**"

Recovery: "There's **no national employer blacklist in India**, and each company assesses each situation on its own facts." If a finding is factually wrong, "you can escalate to the local Labour Office with supporting documents. Candidates have successfully challenged wrongful BGV-based revocations this way." — https://epeopleindia.com/background-verification-india-2026-what-employers-check-timeline-rights/

### 3.6 RISK VERDICT for Rahul — direct

His official designation at IBM is **"Application Developer."** That is already a developer title. **He does not need to fabricate anything**, which eliminates nearly all the BGV exposure the Reddit playbook carries.

**SAFE:**
- LinkedIn headline / résumé summary reading "Software Engineer" (a positioning statement, not a claimed designation).
- Describing the work in engineering terms using the §2.3(e) bullet bank.
- The dual format if he wants the keyword on the title line: **"Application Developer (Software Engineer — IBM.com AEM platform)"** — this is the vendor-recommended construction.

**NOT SAFE at JPMorgan / Goldman / any BFSI employer:**
- Writing any designation IBM's HR system will not confirm — "Software Engineer II", "Senior", "Lead", or "AI Engineer" as a *title*.
- Any adjustment to dates. UAN/EPFO makes this trivially detectable.

**The realistic failure mode is not "caught lying."** It is a **2-6 week joining delay plus a document scramble** (contracts, payslips, tax docs) at the worst possible moment — and at JPMorgan specifically, a *second* internal-security pass after the third-party vendor already cleared you. Consistency across résumé, LinkedIn, the application form, and the BGV form is the whole game.

---

## 4. EARLY-CAREER PROGRAMS TABLE

Status as of **27 Sep 2026**. "Eligible?" column = a **2025 B.Tech graduate, currently employed, ~10-12 months experience**.

| Program | Company | Eligibility | Open now? | Deadline | Eligible for 2025 grad w/ ~1 YOE? | URL |
|---|---|---|---|---|---|---|
| Software Engineer Program (SEP), full-time | JPMorgan Chase | 2-yr programme; no YOE stated. "foundational skills in at least one programming language… business analysis, development, maintenance"; AI-tool experience "will set you apart" | **Location-gated — India status UNVERIFIED** | Rolling; not published | **⚠️ Possibly — must check the Apply Now location list manually.** No graduation-year bar published for the full-time track | https://www.jpmorganchase.com/careers/explore-opportunities/programs/software-engineer-fulltime |
| SEP Summer Internship (2027) | JPMorgan Chase | "expected graduation between December 2027 and June 2028" | Yes (US) | Rolling; US-only | **No — aged out** | https://www.themuse.com/jobs/jpmorganchase/code-for-good-hackathon-software-engineer-program-2027-summer-internship-united-states |
| Code for Good (Tech for Social Good) | JPMorgan Chase | "Students enrolled in a bachelor's degree program or a program sponsored by JPMorganChase". India IS a listed location | Yes (US cohorts) | Brooklyn 18 Sep 2026 (passed); Columbus 9 Oct 2026 (US) | **No — not a student** | https://www.jpmorganchase.com/careers/explore-opportunities/programs/tfsg-hackathons |
| Emerging Talent Experience | JPMorgan Chase | US: "recent college graduates (≤ 3 years)" + bootcamp/apprenticeship grads. **India not listed** | Yes (US/Europe) | Not published | **No — India not offered** | https://www.jpmorganchase.com/careers/explore-opportunities/programs/et-experience |
| Software Engineer I / "AI-First SDET" drive (AccioJob) | JPMorgan Chase India | "B.Tech/BE, CS/IT/ECE, **Graduation Year: 2025, 2026 & 2027**", Mumbai, ₹8 LPA PPO | Was open Jun 2026 | Passed | **Yes on paper — but ⚠️ pay cut + QA-flavoured title. Not recommended** | https://www.linkedin.com/posts/kriti-jaiswal1-_acciojob-jpmorgan-jpmc-activity-7476223967767257089-E1CK |
| Engineering Analyst Campus Hiring Program | Goldman Sachs India | "**Less than 12 months of full-time work experience**" **AND** "Only final year students graduating in the **current academic year**"; 60%/6.0 CGPA in 10th+12th+grad; no active backlogs | Cycle registration is Aug-Sep | Aug-Sep window | **No — fails the batch-year test** (both conditions must hold) | https://www.placementpreparation.io/goldman-sachs/eligibility-criteria/ *(secondary)* |
| Engineering Campus Hiring Program (ECHP) | Goldman Sachs India | Engineering students; **output is a summer internship, not full-time** | Reg. Aug-Sep; test Sep wk2; interviews Nov wk4; offers Jan | Aug-Sep | **No — student-only** | https://jobgrow.pragatishilclasses.org/job/goldman-sachs-engineering-campus-hiring-program-vacancyglobal *(secondary)* |
| India Hackathon (GSIH) 2026 | Goldman Sachs India | "students from engineering courses **graduating in 2027 & 2028** from eligible colleges" (IIT/NIT/IISc tier) | **Closed** | Opened 22 Apr 2026, **closed 10 May 2026** | **No — aged out and closed** | https://www.goldmansachs.com/careers/students/programs-and-internships/india/hackathon |
| Returnship® (India) | Goldman Sachs | "**women** who are rejoining the workforce after an absence of two or more years", 12-week paid | Annual | Not published | **No** | https://www.goldmansachs.com/worldwide/india/careers |
| Graduate Campus Hiring Program (non-engineering) | Goldman Sachs India | "graduating in 2027 from a Non-Engineering Bachelors Degree" | Annual | Reg. 21-30 May (prior cycle) | **No** | https://thejobcompany.in/frontend/job_details?job_id=3709 *(secondary)* |
| SDE-1 (lateral, amazon.jobs) | Amazon India | "**1+ years of non-internship professional software development experience**"; ~7% of India software reqs; several are **FTC** | **Yes — live reqs Sept 2026** | Rolling | **Not yet — eligible from Nov 2026**, when he crosses 1 yr | https://www.amazon.jobs (reqs 10544314, 10511883; SDE-1 Expansions Tech; SDE-1 FTC ×5) |
| University Talent Acquisition (AUTA) SDE-I | Amazon India | Recent grads (2025/2026 batch per aggregators). **Precedent: a 1.5-YOE product-company engineer applied through AUTA and got a full loop in 2026** | Rolling drives | Rolling | **⚠️ Plausibly yes — worth applying. Not a documented hard bar** | https://amazon.jobs/content/en/how-we-hire/university/sde-oa · https://www.reddit.com/r/leetcode/comments/1u0yzoq/ |
| ML Summer School India | Amazon India | **NOT VERIFIED** — page 404s, Exa quota exhausted | Unknown | Unknown | **Unknown — re-check** | — |
| University Recruiting / Graduate programme | Visa | No India graduate requisition found; the 776-posting university feed is overwhelmingly US | No India programme | — | **No programme — but see the live 1-2 yr role below** | https://corporate.visa.com/en/jobs/university-recruiting.html |
| ⭐ Software Engineer (1-2 yrs, Python/GenAI/ML/DL) — AI Studio | Visa India (Bengaluru) | **Basic Qualifications: "Bachelor's degree, OR 3+ years of relevant work experience"** — degree alone qualifies. Preferred: AI agent systems, tool calling, MCP-style platforms, internal developer platforms | **Yes — posted 2026-09-24** | Rolling | **YES — best live match found. Apply.** | https://visa.wd5.myworkdayjobs.com/Visa/job/IN---Bengaluru-India/Software-Engineer--1---2-years-of-experience-in-Python--GenAI--ML--Deep-Learning-_REF088653W |
| Futureforce (internships + new grad) | Salesforce | No graduation-year window published; **no India locations** | Yes (US) | Not published; "max 3 roles within 12 months" | **No — India not offered** | https://www.salesforce.com/company/careers/university-recruiting/ |
| Software Engineering AMTS (College Grad) | Salesforce | College grad. Locations: SF, Palo Alto, Seattle, Indianapolis, Bellevue, Dallas | Yes — posted 2026-09-24 | Rolling | **No — US-only** | Salesforce Workday: `JR355250` |
| 2027 Graduate / Intern SWE | Atlassian | Graduate/intern. **US and Canada only** | Yes | Rolling | **No — no India early-career pipeline; lowest India rung open is SWE II** | https://www.atlassian.com/company/careers/all-jobs |
| Emerging Talent (internships, rotational, UberSTAR, Management Trainee) | Uber | Bangalore appears for the DS internship; **no graduation-year windows or deadlines published** | Unclear | Not published | **⚠️ UNVERIFIED — API blocked** | https://jobs.uber.com/en/teams/emerging-talent/ |
| University hiring | AMD India | **NOT VERIFIED** — careers pages 404, Workday tenant returns 422 | Unknown | Unknown | **Unknown — re-check** | https://careers.amd.com |
| Early career | Apple India | **NOT VERIFIED** — jobs.apple.com API returns 401 | Unknown | Unknown | **Unknown — re-check** | https://www.apple.com/careers/in/ |
| Shell Graduate Programme / Shell.ai | Shell India | **Eligibility page is JS-rendered; criteria not retrievable.** Global GP historically caps allowable post-graduation experience — **could not confirm the cap or the India window** | Unknown | Unknown | **Unknown — re-check** | https://www.shell.com/careers/students-and-graduates.html |

---

## 5. BOTTOM LINE

1. **The gate that binds him is YOE + level availability in India — not the word "QA."** His title is already "Application Developer". The Reddit horror stories belong to people whose *designation* said Test/QA/SDET; he is not in that category, and he should stop budgeting anxiety for it.

2. **Apply to the Visa Bengaluru AI-platform role now.** It is the single best live match found: 1-2 YOE band, Basic Qualifications satisfied by the degree alone (no knockout to trip), and the preferred quals explicitly ask for AI agent systems, tool calling, MCP-style integration and internal developer platforms — i.e. his internal MCP-server work. Req REF088653W, posted 3 days ago.

3. **Amazon India: the bar is literally "1+ years of non-internship professional software development experience."** He crosses it in November 2026. Diary it. Meanwhile AUTA is worth an application now — there is a 2026 precedent of a 1.5-YOE product-company engineer getting a full loop through it. Note that only ~7% of Amazon's 238 India software reqs are at the SDE-1 bar and several are fixed-term contracts.

4. **Atlassian India and Salesforce India are closed at his level.** Lowest open rungs are SWE II and LMTS respectively; all their graduate/college-grad requisitions are US/Canada. Spend zero cycles there for now.

5. **Goldman Sachs programmes: aged out, unambiguously.** The `<12 months experience` clause reads like a door but the `current-batch-year` clause closes it. Go at Goldman through **experienced hire** — their own India page invites people who "have been working for a few years."

6. **JPMorgan has one unresolved live question worth 5 minutes of his time:** open the SEP Apply Now location list and check whether India is currently listed. The SEP qualification text is the most favourable programme copy in this whole report for someone doing verification + AI tooling. Separately: **decline the AccioJob "AI-First SDET" ₹8 LPA route** — it is a pay cut *and* re-labels him as QA.

7. **Also avoid Visa's own SDET-titled senior roles** ("Sr. Consultant Level (7+, SDET)", "Sr. SW Test Engineer") for the same reason.

8. **On BGV:** keep the designation exactly as IBM records it; carry "Software Engineer" only in the headline/summary, or use `Application Developer (Software Engineer — IBM.com AEM platform)`. JPMorgan verifies title + dates against employer records *and* UAN/EPFO, then runs a second internal-security pass after the vendor clears. The cost of a mismatch is a multi-week joining delay, not a scandal — but it lands at the worst possible time.

9. **Use the §2.3(e) bullet bank verbatim-adapted.** A real AEM engineer already publishes AEM + MCP work in language that reads as backend/platform/AI engineering with no CMS vocabulary at all. That is the fastest, lowest-risk fix available to him — and it is entirely truthful.

**Known gaps, in priority order for a re-run with a paid Exa key:** (i) AEM → product-company firsthand accounts (weakest section); (ii) Apple India / AMD India / Uber India experience floors and programmes; (iii) Shell Graduate Programme eligibility cap and India window; (iv) Amazon ML Summer School India 2026 eligibility; (v) firsthand Indian recruiter accounts on YOE negotiability.
