---
name: webshop-to-game-attribution
description: Connect web shop purchases to the players who made them, their install source, and campaign ROAS, for mobile games and apps with a web store or direct-to-consumer checkout. Use whenever a studio has or plans a web shop, Xsolla, Appcharge, Stash, Stripe, or Shopify store for players, asks how web revenue counts towards UA, sees campaign ROAS fall as players move to the web, or wants web purchases in the MMP, even if they only ask "who are our web shop buyers?".
---

# Web shop to game attribution

Give web shop revenue back to the player and to the campaign that brought the player. Without this, UA looks worse each time a good player moves to the web shop, and the best campaigns get cut.

Reply in the user's language.

## Workflow

### 1. Understand the shop

Ask in one message: how a player is identified in the shop (login, player ID typed by hand, link from the game), who runs the checkout, where orders are stored, the MMP, and whether the MMP ID is stored with the player account. Files are fine. For missing data, look for a connected MCP first, then an official one: [data-sources.md](references/data-sources.md).

Separate two questions that are often mixed:

- **Who brought the player?** Belongs to the original install campaign. This skill's main subject.
- **What brought the player to the shop today?** An email, a community post, or a web ad. Measured with links and web analytics.

One purchase may appear in both views, but must never be added up across them.

### 2. Check the connection

The player ID is the bridge: `web order > player ID > MMP ID > install source`. Look for the usual breaks: IDs typed by hand, changed letters, guest checkout, several accounts per person, players who installed again, players from before the MMP.

### 3. Measure

```bash
python3 scripts/match_webshop.py orders.csv players.csv --order-player player_id --order-value net --order-time paid_at \
  --player-id player_id --source media_source --install-time installed_at \
  --first-app-purchase first_iap_at --app-revenue iap_revenue
```

Use the same revenue definition on both sides. Web and store fees differ, so compare revenue after fees and VAT, or say clearly that it is gross.

Then show how ROAS per source changes. Use spend and players from the same install period.

### 4. Interpret with care

- Revenue from players who already paid in the app may have **moved**. It can still be worth more because of lower fees, but it is not all extra. Only a test shows how much is extra; `incrementality-test-designer` helps when it is available.
- A player who buys after day 30 changes long-term value, not this week's bids.

### 5. Send it back

If the MMP should know: server event with the stored MMP ID, a separate event name such as `webshop_purchase`, order ID, real time, and net or gross as agreed. Do not use the name of the in-app purchase event before checking that validation or automatic purchase tracking will not reject or double it. Read [platform-rules.md](references/platform-rules.md), including the store rules on linking to web purchases. These differ by country and change often, so legal advice belongs to the user's lawyer.

## Output

```markdown
# Web shop attribution: [game]
**Short answer:** X% of web revenue can be linked to a player. It adds Y% to [source] and changes the decision on [..].

| Install source | In-app revenue | Web shop revenue | ROAS before | ROAS with web shop |
## Who buys
[new or existing payers, player age]
## Broken links
| Break | Orders | Revenue | Fix |
## Event for the MMP
## What we cannot say
```

Close with one line on how to build the fix, using [fix-options.md](references/fix-options.md). If the user's current tools can do it, say that first.
