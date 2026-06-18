# Spec 1.5 - data/sample_reviews.csv (demo dataset)

- **Phase:** 1 - Scaffold & environment
- **Status:** READY
- **Depends on:** Spec 1.1 (folder tree; `data/` exists)

## Objective
Create `data/sample_reviews.csv` - a realistic, theme-rich set of customer reviews for a fictional SaaS
product (**TaskFlow**, a project-management app for small teams) so the app runs out-of-the-box and the
Voice-of-Customer agent has meaningful, recurring pain points to surface in the demo.

## Context (for an agent with no chat history)
Project = **ProductPulse**, a CrewAI Business Analyst app (Python 3.13, Windows). Per
[`../../PROJECT_PLAN.md`](../../PROJECT_PLAN.md), the Voice-of-Customer agent (Phase 3 tool + Phase 5 crew)
ingests an uploaded reviews CSV and extracts sentiment, themes, and pain points. This file is the bundled
demo dataset used by the "Run example" mode (Phase 7). The reviews are intentionally clustered into
recurring themes (performance on large boards, Android/mobile parity, per-seat pricing, onboarding/learning
curve, notifications, support/billing, reporting/dashboards, offline mode, sync/data-loss) with a spread of
1-5 ratings, so the VoC output looks insightful.

## Environment
Work inside the project venv `.venv`. Use `.venv\Scripts\python.exe`. **pandas is not installed yet**
(that is Spec 1.6), so this spec and its verification use only the Python **stdlib `csv`** module.
Content is **ASCII-only** (straight apostrophes and hyphens - no smart quotes / em-dashes).

## Scope
- **In:** create `data/sample_reviews.csv` with exactly the content below.
- **Out (do NOT do here):** installing pandas or anything else (Spec 1.6), writing the CSV tool (Phase 3),
  or any code. Leave `data/.gitkeep` in place (harmless).

## Deliverable(s)
- `C:\Movie\Project_B.A(CrewAI)\data\sample_reviews.csv` - **exactly** this content (header + 32 rows,
  all `review_text` values double-quoted; UTF-8/ASCII; trailing newline):

```csv
review_id,date,source,rating,review_text
1,2026-01-05,App Store,5,"TaskFlow made our 6-person team finally ditch spreadsheets. Boards are intuitive and setup took ten minutes."
2,2026-01-09,G2,2,"The desktop app slows to a crawl once a board has more than ~300 cards. Scrolling stutters and saving lags."
3,2026-01-12,Trustpilot,4,"Love the clean UI and the Slack integration. Wish the mobile app were as polished as the web version."
4,2026-01-15,App Store,1,"Mobile app crashes every time I attach a photo on Android. Lost a comment twice. Unusable on the go."
5,2026-01-18,G2,3,"Good for small teams but the per-seat pricing gets expensive fast when you add part-time contractors."
6,2026-01-20,Trustpilot,5,"Switched from Trello and never looked back. Automations save me an hour a week."
7,2026-01-22,G2,2,"Onboarding was confusing. There is no guided tour, and our new hires needed a week to get comfortable."
8,2026-01-25,App Store,4,"Solid tool. Notifications are a bit much out of the box though - I get pinged for everything until I dig into settings."
9,2026-01-28,Trustpilot,1,"Support took five days to answer a billing question. For a paid plan that is unacceptable."
10,2026-02-01,G2,3,"Reporting is weak. I cannot build a simple burndown or export a clean status report for stakeholders."
11,2026-02-03,App Store,5,"The best part is how fast you can create a board and invite people. Great for client projects."
12,2026-02-06,G2,4,"Integrations with Google Calendar and Slack are smooth. Would love a Notion integration next."
13,2026-02-09,Trustpilot,2,"No offline mode. On my commute the app is basically a blank screen until I get signal."
14,2026-02-11,App Store,3,"Decent, but search is slow and does not find cards by description, only by title."
15,2026-02-14,G2,5,"Customizable workflows are a lifesaver. We mapped our whole content pipeline in an afternoon."
16,2026-02-16,Trustpilot,2,"Pricing jumped at renewal with little notice. Felt nickel-and-dimed for features that used to be included."
17,2026-02-19,App Store,4,"Really like it overall. The mobile widget is handy. Push notifications sometimes arrive an hour late though."
18,2026-02-21,G2,1,"Lost two days of updates after a sync error. No clear way to recover card history. Scary for real work."
19,2026-02-24,Trustpilot,5,"Customer success rep onboarded our team personally. Easily the smoothest rollout we have had."
20,2026-02-26,App Store,3,"Works well until you scale. With three boards open the fan on my laptop spins up - feels heavy for what it does."
21,2026-03-01,G2,4,"Templates are great for starting fast. Wish I could save my own as company-wide defaults."
22,2026-03-03,Trustpilot,2,"The Android app and the web app feel like two different products. Mobile is missing half the features."
23,2026-03-06,App Store,5,"Clean, fast on web, and the keyboard shortcuts are excellent. My team adopted it without training."
24,2026-03-08,G2,3,"Good core product but the admin controls are thin - I cannot set granular permissions per board."
25,2026-03-11,Trustpilot,1,"Billing charged us for five extra seats we removed. Took weeks and several emails to get refunded."
26,2026-03-13,App Store,4,"The automations and due-date reminders keep us on track. Setup UI for rules could be friendlier."
27,2026-03-16,G2,2,"Performance degrades badly on large boards. Our ops board with 500+ cards is painful to use daily."
28,2026-03-18,Trustpilot,5,"Affordable for a startup, easy to teach, and the support docs are actually good."
29,2026-03-21,App Store,3,"Like the product, but I wish notifications were smarter. Too many emails, not enough useful in-app nudges."
30,2026-03-23,G2,4,"Reliable for sprint planning. Reporting and dashboards are the main gap versus Jira."
31,2026-03-26,Trustpilot,2,"Steep learning curve for non-technical teammates. We needed to make our own how-to guide."
32,2026-03-28,App Store,5,"Honestly the easiest PM tool I have used. Onboarding a client takes minutes, and they get it immediately."
```

## Detailed requirements
1. Write the file verbatim - header `review_id,date,source,rating,review_text` then the 32 rows.
2. Keep every `review_text` value wrapped in double quotes (they contain commas).
3. ASCII-only (no smart quotes / em-dashes). Save UTF-8 with a trailing newline.
4. Do not change ratings or text - the theme/rating mix is deliberate for the VoC demo.

## Acceptance criteria (checklist)
- [ ] `data/sample_reviews.csv` exists.
- [ ] Header is exactly `review_id,date,source,rating,review_text`.
- [ ] Exactly **32** data rows; every `review_text` is non-empty.
- [ ] Every `rating` is an integer 1-5.
- [ ] Parses cleanly with the stdlib `csv` module (correct quoting).
- [ ] Content is ASCII-only.

## How to verify
From the project root, with the venv Python (stdlib only - no pandas needed):
```powershell
.venv\Scripts\python.exe -c "import csv,pathlib; b=pathlib.Path('data/sample_reviews.csv').read_bytes(); assert all(c<128 for c in b),'non-ASCII'; rows=list(csv.DictReader(open('data/sample_reviews.csv',encoding='utf-8'))); assert list(rows[0].keys())==['review_id','date','source','rating','review_text'],'bad header'; assert len(rows)==32,'expected 32 rows, got '+str(len(rows)); assert all(r['review_text'].strip() for r in rows),'empty review_text'; assert all(r['rating'] in {'1','2','3','4','5'} for r in rows),'bad rating'; from collections import Counter; print('rows=',len(rows),'ratings=',dict(sorted(Counter(r[\"rating\"] for r in rows).items()))); print('OK sample_reviews.csv valid')"
```
Expected (approximately):
```
rows= 32 ratings= {'1': 4, '2': 7, '3': 6, '4': 7, '5': 8}
OK sample_reviews.csv valid
```

## Notes / handoff
- The fictional product is **TaskFlow**; the Phase 7 "Run example" demo will use a matching TaskFlow product
  idea so the bundled reviews and the entered idea are coherent.
- The custom CSV tool (Phase 3) will auto-detect the `review_text` column and use `rating` if present - this
  schema is chosen to exercise that.
- When done, tell Claude **"spec 1.5 implemented"** for review.
