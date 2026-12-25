---
name: meta-emq-diagnostics
description: Diagnose a low Meta Event Match Quality (EMQ) score and Pixel/Conversions API deduplication problems. Finds missing or badly formatted em, ph, fbc, fbp, IP and user agent, and mismatched event_id values, then writes a prioritised fix list. Use whenever someone mentions EMQ, match quality, Events Manager warnings, CAPI payloads, fbc/fbp, event_id, duplicate or double-counted Meta purchases, low event coverage, or asks why Meta is not matching or attributing conversions, even with only a screenshot.
---

# Meta EMQ diagnostics

Explain why Meta cannot match a server event to a person, or why it counts one twice, and turn that into fixes a developer can apply. Matching and deduplication are separate problems: a perfect EMQ score can sit beside double-counted purchases, so check both.

Reply in the user's language and keep Meta's labels and parameter names as they are.

## Choose the evidence

| Available | What to do | Confidence |
|---|---|---|
| CAPI payload export (JSON, JSONL) | Run the script | Highest: sees the format itself |
| Dataset Quality API response | Run the script with `--quality` | High for coverage, no raw format |
| Meta Ads MCP, connected | Read `ads_get_dataset_quality` for EMQ and match-key coverage | High for coverage, no raw format or deduplication |
| Events Manager screenshots | Read score, parameter coverage, and dedup rows | Medium: names the gap, not the cause |
| Only a score | Give the likely checks and ask for the event's **View details** screen | Low: do not name a cause |

Files are fine. For anything missing, check whether Meta has an MCP connected in this session, then whether an official one exists. [data-sources.md](references/data-sources.md) has the order, the known servers, and what each can return.

Work with what is there and state the confidence. To ask for more, use [collect-evidence.md](references/collect-evidence.md).

Payloads hold personal data. Hashed emails still identify people. Ask for a small sample from a test or recent period, keep it local, and never print values, access tokens, or full payloads. The script reports counts and record positions only.

## Run the check

```bash
python3 scripts/check_events.py server.json --browser browser.json
python3 scripts/check_events.py --quality dataset_quality.json
```

`--browser` is optional and takes events with `event_name`, `event_id`, and preferably `event_time`. Without browser events, deduplication is untested, so say that instead of calling it healthy.

Read [rules.md](references/rules.md) to explain a finding or when working from screenshots.

## Judge the result

Work through causes in this order, because an early one can create the later ones:

1. **Rejected or invalid events**: wrong time unit, missing required fields, unhashed contact data.
2. **Present but useless values**: hash of an empty string, wrong phone format, the server's own IP on every event, altered `fbclid`.
3. **Values available but not sent**: email at checkout, or `fbclid` in the page URL with no `fbc`.
4. **Values never available**: anonymous page views have no email. Low `em` coverage there is normal.

Judge each event against what the visitor could have provided. Purchase normally has contact data; PageView normally does not. `fbc` exists only for visits with a Meta click, so low `fbc` coverage is a fault only when a click ID was there and got lost.

Meta's documentation gives no universal EMQ pass mark. Compare the score with the same event's earlier score and its own coverage. Do not promise a score increase or a ROAS gain: matching more events does not create sales.

Before advising more personal data, note that it must come from data the visitor gave, with the consent the user's policy requires. Do not fill gaps with placeholders, guessed values, or purchased data.

## Report

```markdown
# Meta match quality: [event or dataset]
**Verdict:** [main cause, share of events affected, confidence]

## Fixes in order
| # | Event | Problem | Evidence | Fix | How to confirm |

## Match keys
| Event | em | ph | fbc | fbp | IP | User agent | Reading |

## Deduplication
[Pairs matched, mismatched, or "not tested"]

## Developer note
[Copy-paste task: where the value is lost, expected format, one fake example, test step]

## Not checked
```

Give valid coverage, not mere presence: a malformed `ph` on 100% of events is 0% usable. Use fake values such as `test@example.com` in examples. For confirmation, use **Test events** for one event, then recheck EMQ after new traffic arrives.

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
