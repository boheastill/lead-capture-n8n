# Demo script — 3-minute walkthrough

> Before recording: `bash run_demo.sh check` (expect all 200), then
> `bash run_demo.sh fresh` to start from an empty table.
> Layout: left half = terminal (or the `demo_web.py` panel), right = Slack.
> The content matters more than the accent — this is engineering, not narration.

---

## 0:00 — Open (15s)

> "Rather than quote you a number of days, let me just show it running. Form
> comes in, Apollo enriches it, we score it, it lands in Airtable, the team gets
> a Slack summary. Everything runs on mock data — I don't need a single
> credential to prove the logic works."

Do nothing yet, just talk.

## 0:15 — Moment 1: a good lead (35s)

Run `bash run_demo.sh 1`. Wait for Slack, then point at it:

> "A good lead. Enriched — 850 employees, industrial automation. Scored 60,
> tagged HOT. The team already knows, in Slack, with the reason attached. And
> that scoring isn't buried in the workflow — it's a config file your team edits.
> Change what 'a good lead' means, nobody touches n8n."

## 0:50 — Moment 2: dedup (35s)

Run `bash run_demo.sh 2`. Point at Slack (no new message):

> "Now the thing that quietly breaks most of these. The same person submits
> again — double-click, form retry, whatever. Nothing. No second Slack message,
> no second Airtable row. The email is an idempotency key — we check before we
> write. Most workflows would give you this lead twice, and your team would call
> them twice."

## 1:25 — Moment 3: the enrichment outage (50s)

Run `bash run_demo.sh 3`. Slack fires a warning:

> "And the one that actually costs money. Apollo goes down — rate limit, outage,
> doesn't matter. In most workflows the node turns red and the lead is just gone.
> Watch — the lead is still captured. In the table, flagged 'needs review', team
> notified. And notice what it did *not* do: it didn't invent a score from
> missing data. A wrong score is worse than no score. A lead never disappears
> into a broken step."

## 2:15 — Close (45s)

Run `bash run_demo.sh table`.

> "Final state: three submits, two rows. The duplicate is in there once. One hot,
> one parked for review. That's the whole flow, working. Wiring it to your real
> form, Apollo, Airtable and Slack — plus the tested JSON export, docs, and a
> walkthrough like this — is two to three days from the moment I have access.
> One thing I'd need from you: what makes a lead *good* for you? I used company
> size as a placeholder — if it's industry or job title, it goes in the config."

---

## Recording checklist

- [ ] All three Slack messages actually appeared on camera (HOT / none / warning)
- [ ] On the dedup beat, you explicitly said "no second message"
- [ ] You closed with the scoring question
- [ ] Runtime ≤ 3.5 minutes
