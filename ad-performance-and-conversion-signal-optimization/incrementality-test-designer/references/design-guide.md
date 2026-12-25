# Design guide

## Regions in Europe

- **Use regions inside one country.** Countries differ in price, holidays, delivery, and competition, and there are too few of them for a split.
- Good units: German federal states or city regions, French regions or departments, Spanish provinces, Italian regions, Dutch or Belgian provinces. The ad platform must be able to target the unit, and the shop data must use the same one.
- **Commuters cross borders.** Keep Berlin with Brandenburg, Hamburg with its surroundings, Vienna with Lower Austria, Paris with Île-de-France. Join them or leave them out.
- **Holidays differ by region**, especially school and public holidays in Germany, Spain, and Switzerland. Check the calendar for both groups.
- One dominant city can decide the result alone. Leave it out of the split and say that the result does not cover it.
- Small countries may not have enough regions. Consider a platform lift study or a user holdout.
- Use the delivery address for shop sales, and location targeting by **presence**, not interest. Region data from IP addresses is imprecise, especially on mobile.

## Size and time

- At least 8 regions in total; 20 or more is much better.
- Cover full weeks, at least two and usually four to eight, and at least one full buying cycle.
- Watch sales for one or two weeks after the end. Some people buy later.
- Avoid Black Friday, sales periods, and launches unless they are the question.
- For extra spend, the change must be large enough to notice. Doubling in the test regions often shows more than +20% everywhere.

## What the script assumes

- The test and control groups keep the same relation as in past weeks.
- Past weeks contain no earlier regional tests, store openings, or regional promotions.
- Limits are for 90% confidence and 80% chance to detect the effect. They are estimates from past weeks, often optimistic, so plan with a margin.
- It plans the test. For the final analysis, use the same comparison or an established geo method such as synthetic control, and report a range.

## Reading the result

- **iROAS** = extra sales / extra spend. Break-even is 1 / margin after returns and order costs.
- Report the range, not only the middle. "Between 1.2 and 4.0" with break-even at 2.5 means not decided.
- Platform ROAS and iROAS measure different things. If they differ, the ratio can guide that channel for some months, then needs a new test.
- The result holds for that spend level, season, and country.

## Platform studies

- **Google Conversion Lift:** by users or by geography. Not available to all accounts; ask the account representative.
- **Meta Conversion Lift:** access is currently limited, through a Meta representative. Breakdowns need at least 100 conversions in total.
- **TikTok Conversion Lift Study:** a managed service with a minimum spend that is not published.

## Fairness and privacy

Work with totals by region. For user holdouts use only lists the company may use for this purpose, and keep the holdout random. Do not choose regions or people by sensitive traits.

Sources: [Google Conversion Lift](https://support.google.com/google-ads/answer/12003020), [Meta lift studies](https://developers.facebook.com/docs/marketing-api/guides/lift-studies), [TikTok lift study](https://ads.tiktok.com/help/article/about-conversion-lift-study), [Trimmed Match, a research library for paired geo tests](https://github.com/google/trimmed_match).
