---
name: ad-network-signal-coverage
description: Map which user actions Meta, Google, TikTok, and other ad networks can really see for a mobile app or game, through which route, with which value and ID, and where they are blind. Use whenever someone asks what Meta, Google, or TikTok knows about their app users, compares network setups, wonders why one network performs worse, or which events are passed on from the MMP, even if they only ask "does TikTok see our purchases?".
---

# Ad network signal coverage

Show in one table what each network sees. An event in the MMP is not automatically an event in the network, and a network that never sees purchases cannot look for buyers.

Reply in the user's language.

## Workflow

### 1. Get evidence per network

For Meta, Google, TikTok, and any other active network ask for: the app events screen of the network, the MMP's partner settings, and the goal of each campaign. A screenshot is enough. Also iOS and Android share and monthly spend per network. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

### 2. Fill the matrix

Use [coverage-matrix.md](assets/coverage-matrix.md), with iOS and Android apart. For every cell give the route and one status:

- **Seen and used:** arrives and a campaign optimises for it
- **Seen:** arrives, not used
- **Partly:** without value, only for users the network can already link, or much later
- **Blind:** not sent
- **Unknown:** no evidence. A switch in the settings is not evidence; volume in the network is.

### 3. Check quality, not only presence

- Does volume in the network fit the MMP and backend? The network may count only users it brought, so ask whether *all* events or only attributed ones are passed on.
- Are value and currency present, gross or net the same everywhere?
- Is an event received twice, from the network's own SDK and the MMP?
- Is there enough volume for the campaign goal? See [platform-rules.md](references/platform-rules.md).
- On iOS, user-level data depends on permission. Apple's postbacks are a separate, limited view.

### 4. Recommend

Start with the network that has the most spend and the largest blind spot. Prefer turning on an existing postback over building a new route. Use a direct Conversions API route only when it carries something the MMP route cannot, and then switch off the matching postback.

Do not send everything everywhere. Each extra event shares user data, so it needs a purpose.

## Output

```markdown
# Signal coverage: [app]
**Short answer:** [network] sees [..] but not [..]. First change: [..].

| User action | Meta iOS | Meta Android | Google iOS | Google Android | TikTok iOS | TikTok Android |

## Blind spots, by spend affected
| Network | Missing | Campaigns affected | Smallest fix | Effort |
## Quality problems
## Unknown, and where to look
```

Do not promise a fixed improvement from better coverage. Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
