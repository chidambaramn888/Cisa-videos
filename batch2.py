import json
EX = {
 "CISA": dict(bundle="CISA Success Bundle", url="www.auditcertdesk.com",
   tools=[("Lock in key terms daily", "Flashcards Library"), ("Practise until it's automatic", "Questions Hub"),
          ("Rehearse under real exam timing", "Mock Exams"), ("See each domain on one page", "Visual Blueprints"),
          ("A structured plan, ready to go", "CISA Accelerator Pack")],
   items=["CISA Accelerator Pack", "Flashcards Library", "Questions Hub", "Mock Exams", "Visual Blueprints"],
   cover=["Your first-attempt toolkit", "CISA Success Bundle"]),
 "CIA": dict(bundle="", url="www.auditcertdesk.com/cia",
   tools=[("The Standards, made visual", "CIA Visual Blueprints"), ("Exam-style practice by part", "CIA Question Hubs"),
          ("Structured revision for every part", "CIA Accelerator Packs"), ("Mind maps for fast revision", "CIA Visual Blueprints"),
          ("Learn the IIA exam logic", "CIA Question Hubs")],
   items=["CIA Accelerator Packs", "CIA Question Hubs", "CIA Visual Blueprints", "Parts 1, 2, 3 and Challenge Exam"],
   cover=["CIA prep, made clear", "auditcertdesk.com/cia"]),
 "AAIA": dict(bundle="", url="www.auditcertdesk.com/aaia",
   tools=[("Structured AAIA preparation", "AAIA Accelerator Pack"), ("545 flashcards for AI audit terms", "AAIA Flashcards"),
          ("1,000 exam-style questions", "AAIA Question Bank"), ("Two full timed simulations", "AAIA Timed Simulations"),
          ("All three domains covered", "AAIA Accelerator Pack")],
   items=["AAIA Accelerator Pack", "545 AAIA flashcards", "1,000 exam-style questions", "Two timed simulations"],
   cover=["Lead the AI audit wave", "auditcertdesk.com/aaia"]),
 "IA": dict(bundle="", url="www.auditcertdesk.com",
   tools=[("Standards and controls, visual", "CIA Visual Blueprints"), ("Think like a senior auditor", "CISA Success Bundle"),
          ("Practise audit judgement", "CIA Question Hubs"), ("Auditing AI is next", "AAIA Accelerator Pack"),
          ("Structured exam revision", "CIA Accelerator Packs")],
   items=["CISA Success Bundle", "CIA Accelerator Packs", "CIA Visual Blueprints", "AAIA Accelerator Pack"],
   cover=["Grow as an auditor", "auditcertdesk.com"]),
}
MUSIC = ["soft_guitar_d", "soft_guitar_g", "soft_guitar_c"]
V = [
 ("is-cisa-hard", "CISA", "CISA EXAM PREP", "Is CISA hard? Not how you think", "Two answers look right. Only auditor judgement picks the best one.", "Is CISA Hard? What Actually Makes It Difficult", [
  ("Broad, not deep", "150 questions, five domains, four hours. The content is learnable in a few months."),
  ("It asks for judgement", "FIRST, BEST, GREATEST. Every option sounds reasonable. Pick the auditor's choice."),
  ("Who struggles most", "IT experts pick the technical fix. Finance auditors trip on terms like RTO and PKI."),
  ("Practise from week two", "You learn judgement by answering questions, not by reading the manual."),
  ("Study the wrong options", "Ask why each wrong answer is wrong. That's where the traps live.")]),
 ("three-lines", "CIA", "CIA EXAM PREP", "The IIA's Three Lines Model, made simple", "Who does what in governance, risk and assurance.", "The IIA's Three Lines Model, Made Simple", [
  ("First line", "Management and staff manage risk day to day while delivering objectives."),
  ("Second line", "Risk, compliance and support functions give expertise, oversight and challenge."),
  ("Third line", "Internal audit gives independent assurance that governance and risk management work."),
  ("Independence matters", "Internal audit reports directly to the board, with full access and freedom from bias."),
  ("Why it works", "Clear roles prevent overlap, sharpen accountability and break down silos.")]),
 ("aaia-or-cisa", "AAIA", "AAIA OR CISA?", "AAIA or CISA first? How to choose", "Should you skip CISA and go straight to AI audit?", "AAIA or CISA First? How to Choose", [
  ("AAIA is advanced", "You need an active CISA, or a qualifying credential with an IT audit focus."),
  ("No credential yet?", "Start with CISA. It's the foundation AAIA builds on."),
  ("Already hold CISA?", "You can go for AAIA now."),
  ("CISA mindset first", "AAIA questions are CISA questions about AI systems. Audit judgement must be automatic."),
  ("What AAIA adds", "Bias, drift, model risk tiers, training data, and threats like prompt injection.")]),
 ("ten-mistakes", "CISA", "CISA EXAM PREP", "5 CISA mistakes that cost candidates the exam", "Small habits that lose marks on every page.", "5 CISA Mistakes That Cost Candidates the Exam", [
  ("Answering like an engineer", "The auditor doesn't configure the firewall. Ask what the auditor would do."),
  ("Jumping ahead", "Don't report before the facts are confirmed. Pick the very next step."),
  ("The auditor fixing it", "Cross out options where the auditor does management's job."),
  ("The wrong person deciding", "The business owns risk. The data owner approves access."),
  ("Never sitting a full mock", "Four hours and 150 questions tests stamina. Sit at least two timed mocks.")]),
 ("risk-appetite", "CIA", "EXPLAINED SIMPLY", "Risk appetite vs risk tolerance: the road trip", "They sound the same. On CIA and CISA, the difference decides answers.", "Risk Appetite vs Risk Tolerance: The Family Road Trip", [
  ("Appetite: the trip plan", "Motorway, not mountain road. No night driving. Big decisions, made in advance."),
  ("The board sets it", "Appetite is how much risk the organisation will take to pursue its strategy."),
  ("Tolerance: 30 minutes late", "The acceptable drift around one objective. Narrower, measurable, a trigger to act."),
  ("Outside tolerance?", "The CAE discusses it with senior management first, then the board if unresolved."),
  ("The exam trap", "Internal audit doesn't set appetite. It checks whether it's being followed.")]),
 ("aaia-worth", "AAIA", "AAIA CAREERS", "Is the AAIA certification worth it?", "Every organisation is adopting AI. Very few know how to audit it.", "Is the AAIA Certification Worth It?", [
  ("What it proves", "You can apply audit judgement to AI across governance, operations and audit techniques."),
  ("Who it's for", "IT auditors, internal auditors assuring AI, and CISA holders seeking an edge."),
  ("Why now", "The EU AI Act, NIST AI RMF and ISO/IEC 42001 mean boards will ask about AI."),
  ("No ML maths", "It tests ownership, data, change, supervision and evidence, applied to AI."),
  ("Not yet if", "You lack CISA or a qualifying credential, or your basic IT audit skills are still forming.")]),
 ("score-450", "CISA", "CISA EXAM FACTS", "The CISA passing score: what 450 really means", "It isn't a percentage, so stop counting misses.", "The CISA Passing Score: What 450 Really Means", [
  ("A scaled score", "Results run from 200 to 800. 450 passes, whichever exam form you get."),
  ("No safe number of misses", "Planning to just pass is planning to fail by a little. Aim well above."),
  ("Answer all 150", "There's no penalty for wrong answers. Blanks score nothing."),
  ("Balance your domains", "A disaster in Domains 4 or 5, at 26% each, is hard to recover."),
  ("Your practice target", "Aim for 75%+ on full, timed mocks you haven't seen before.")]),
 ("control-objectives", "IA", "AUDIT BASICS", "Control objectives vs control activities", "The what and the how every new auditor must know.", "Control Objectives vs Control Activities", [
  ("Objectives: the what", "The goals, like protecting data, keeping systems running and staying compliant."),
  ("They outlast technology", "Objectives stay the same even as the tools change."),
  ("Activities: the how", "Strong passwords, offsite backups, regular vulnerability scans."),
  ("Check the alignment", "Do the activities actually serve the objectives, and are they practical?"),
  ("Test effectiveness", "Verify activities work, then recommend improvements where gaps appear.")]),
 ("no-stats", "AAIA", "AAIA STUDY TIP", "No stats, no pass: the AAIA truth", "AI audit exams rest on statistics more than you think.", "No Stats, No Pass: The Hard Truth About AAIA", [
  ("A bold claim", "Passing AAIA or AAISM without basic statistics is highly improbable."),
  ("Why it matters", "Risk assessment, sampling and model evaluation rest on probability and inference."),
  ("Memorising isn't enough", "Frameworks can't replace choosing the right model or metric for a scenario."),
  ("Know the basics", "Probability, sampling, k-fold validation and Bayesian reasoning."),
  ("Your compass", "Without stats you drift. With them, AI audit questions start making sense.")]),
 ("study-plan", "CISA", "CISA STUDY PLAN", "A 12-week CISA plan that actually works", "Most plans fail in week six. Here's why, and the fix.", "A 12-Week CISA Study Plan That Actually Works", [
  ("Book the date first", "A date makes the plan real. Aim for 8 to 10 hours a week."),
  ("Weeks 1-2: Domain 1", "The audit process is the lens for every other domain. Start here."),
  ("Weight by the exam", "Domains 4 and 5 are 26% each, so give them 2.5 weeks apiece."),
  ("Practise every week", "At least 50 questions a week from week two, plus your error log."),
  ("Weeks 11-12: mocks", "Two full, timed mocks. Review every miss, then rest.")]),
 ("audit-vs-assessment", "IA", "AUDIT BASICS", "Audit vs assessment: what's the big deal?", "Same tools, very different mindset and outcome.", "Audit vs Assessment: What's the Big Deal?", [
  ("Audit", "Formal and structured, often pass or fail, with real consequences."),
  ("Assessment", "Less formal, focused on finding gaps and improving. No pass or fail."),
  ("The mindset", "Audits can bring fear and blame. Assessments feel safer and non-attributive."),
  ("The focus", "Audits look back at compliance. Assessments look at past, present and future."),
  ("Can one replace the other?", "No. Assessments are valuable, but they can't fully replace audits.")]),
 ("cia-vs-cisa", "CIA", "CIA VS CISA", "CIA vs CISA: stop the outdated argument", "'CIA is real audit, CISA is just IT.' Time to retire that view.", "CIA vs CISA: Stop This Outdated Argument", [
  ("The myth", "That business processes and IT systems live in separate worlds."),
  ("CIA today", "Standards, risk, governance, and every process now runs on ERP and cloud."),
  ("CISA isn't IT", "It's about auditing technology, governance and controls, not configuring systems."),
  ("Same job, different doors", "Both evaluate risk, test controls, validate evidence and give assurance."),
  ("The real question", "Can you audit a digital world that moves faster than your syllabus?")]),
 ("domain-4", "CISA", "CISA DOMAIN 4", "CISA Domain 4: operations and resilience", "26% of the exam, and where IT confidence costs marks.", "CISA Domain 4 Study Guide: Operations and Resilience", [
  ("The lens", "The business defines what it needs, IT implements, the auditor checks they match."),
  ("Incident vs problem", "Incidents restore service fast. Recurring ones need problem management."),
  ("BIA comes first", "Business process owners set RTO and RPO before recovery strategies are chosen."),
  ("Untested = no backup", "Backups must meet the RPO, sit offsite and be test-restored."),
  ("Failed test? Report it", "18 hours against an 8-hour RTO is a finding. Don't raise the RTO.")]),
 ("wardrobe", "IA", "INTERNAL AUDIT", "Internal audit isn't one role. It's a wardrobe", "The hats great auditors switch between, sometimes in one meeting.", "Internal Audit Isn't One Role. It's a Whole Wardrobe", [
  ("The truth-seeker", "Connecting dots and asking the uncomfortable why until the real story surfaces."),
  ("The neutral arbiter", "Grounded in evidence, fair and fiercely independent under pressure."),
  ("The translator", "Turning audit language into business language so management sees the risk."),
  ("The enabler", "Coaching teams and building governance maturity through clarity, not fear."),
  ("The custodian", "Standing firm on ethics and knowing when collaboration ends and escalation begins.")]),
]
CTA = {"CISA": "Pass CISA on your first attempt", "CIA": "Prepare for the CIA, clearly", "AAIA": "Be ready to audit AI", "IA": "Keep growing as an auditor"}
meta = []
for k, (slug, ex, kick, hook, sub, yt, pts) in enumerate(V):
    e = EX[ex]
    sl = [{"kind": "cover", "kicker": kick, "title": hook, "body": sub, "foot": e["cover"]}]
    for i, (t, b) in enumerate(pts):
        f1, f2 = e["tools"][(i + k) % 5]
        sl.append({"kind": "point", "num": f"0{i+1}", "title": t, "body": b, "foot": [f1, f2]})
    sl.append({"kind": "cta", "title": CTA[ex], "items": e["items"], "foot": e["cover"]})
    json.dump({"slug": slug, "bundle": e["bundle"], "url": e["url"], "music": MUSIC[k % 3], "slides": sl}, open(f"content/b2-{slug}.json", "w"), indent=1)
    meta.append({"slug": slug, "ex": ex, "yt": yt, "hook": hook, "sub": sub})
json.dump(meta, open("content/b2-meta.json", "w"), indent=1)
print(len(V))
