# Platform rules

Checked in December 2026. Open the source before a build, because these rules change often.

## Reading a test

- **Range first.** The scripts give a range of about 90%. If zero is inside, the test did not show an effect. If break-even is inside, the budget question is open.
- **Google geo tests** report incremental ROAS with a range and the states "significant", "not enough data", and "no significant lift" ([source](https://support.google.com/google-ads/answer/14102986)). Wait for the end, plus a cool-down time if customers take weeks to decide.
- **Google user tests** use 80% ranges and call 90% certainty very good and 70 to 90% good ([source](https://support.google.com/google-ads/answer/14744837)). So a platform can say "lift" where a 90% range still includes zero. Name the level you use.
- **Geo method in the script:** change in test regions minus change in control regions. The normal noise is measured by repeating this in earlier weeks and with random splits of the control regions. The larger of the two is used, which is careful.
- **Pause tests** measure what is lost without ads. Effects can come late, so add a cool-down.
- Incremental ROAS = extra sales divided by extra spend. Break-even = 1 divided by the margin.

## Google Ads

- Primary actions count in "Conversions" and are used for bidding if the campaign uses their goal. Secondary actions are for observation, except inside a custom goal, where every action is used ([source](https://support.google.com/google-ads/answer/11461796)).
- Count "every" for sales and "one" for leads ([source](https://support.google.com/google-ads/answer/3438531)). Imported GA4 key events start as secondary, so that nothing counts twice ([source](https://support.google.com/analytics/answer/10632359)).
- The transaction ID removes duplicates only within one conversion action ([source](https://support.google.com/google-ads/answer/6386790)). Two primary actions for one sale can count twice.
- Values are converted to the account currency. Without a currency in the tag, the default of the action is used ([source](https://support.google.com/google-ads/answer/13064032)).
- For cart data, item IDs must equal the Merchant Center `id` ([source](https://support.google.com/google-ads/answer/9028254)). Dynamic remarketing also accepts the group ID ([source](https://support.google.com/google-ads/answer/7305793)).
