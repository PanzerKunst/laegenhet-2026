# Guidelines

- `src/common/` is mirrored byte for byte with the house analysis (`common/mirror.py`) and is left
  untouched, `REGLER.md` included. The rules that change on this branch go into `AGENTS.md`,
  `MODELL.md` and the skill.
- The couple's flats stay in `facts.ALL`, unprinted: they drive the model and the backtest.

# The task to work on

I've changed Git branch to generate an analysis for a friend. On this branch, the
`update-analysis` skill analyses a **single property**, whose URL on booli.se is passed as the
argument. Example: `/update-analysis https://www.booli.se/bostad/632775`

## The run

- The argument is the property's Booli URL. There is no start date, no saved Booli list, no
  viewing log, no 30-days-on-Booli suggestion, and no `add` / `remove`.
- If the property is not in `facts.ALL`, it is added following *Att lägga till ett nytt objekt*
  (pools, sold prices, documents, fact base, images, captions).
- Every script that decides which flats are in the run (`showings.selection()` /
  `showings.members()`) returns this one property. The guard checks this property only, and the
  check of the saved list (`booli_list`) is gone.
- The property is printed whatever its association's grade, including **Okänd** (the red warning
  before a bid stays), and whether or not the association owns its land (**tomträtt** included).
- The **build stops** if the property is sold or its listing is removed.
- The report is named `Analys <adress>.pdf`, e.g. `Analys Wennerbergsgatan 6B, vån 6.pdf`.

## The report

- **No ranking**: no ranking tables (`Med planerad visning` and `Utan planerad visning` are both
  gone), no `RANK_REASONS`, no paragraph about how the ranking is computed, and no
  `Övriga bostäder` section.
- ***Kort svar*** keeps the date and the guard's warnings, the "market may have turned" warning,
  and the two general paragraphs: that the association carries the heavy risk, and that the market
  pays for light but not for floor height. The paragraph comparing associations
  (*Föreningarna skiljer mer än bostäderna*) and the footnotes under the tables are removed.
- **The property's section is always printed.** Its heading line keeps the next viewing, and drops
  "Intresse ej anmält" and "Tillagd på begäran".
- The ranking criteria (light, nature, outdoor space, fireplace, association grade, area) are
  kept as descriptions: the band's first row and the texts stay as they are.
- **Motiverat värde is removed from the whole report**, along with the premium and the
  association deduction as price terms:
  - the `MOTIVERAT VÄRDE` cell in the green band
  - the section's *Från bedömt slutpris till motiverat värde* steps
  - the `Motiverat värde` and `Över motiverat förväntat` columns, and their averages, in
    *Bedömt mot verkligt slutpris*.
  
  **The maximum bid becomes J_hög** (upper bound of bedömt slutpris), and its cell says so. At a
  **fixed price**, the price is tested against the upper bound of the bedömt andrahandsvärde.
  Checked with `backtest.py` and `backtest.py --downturn`.
- **No monthly cost** (the friend's cash deposit is unknown): `KOSTNAD/MÅN` and the
  `INOM 10 000 KR/MÅN` cell are removed from the band, along with the assumptions paragraph in
  *Kort svar* and the code behind them (`monthly_cost()`, `capped_bid()`, `CASH`, `MONTHLY_CAP`, …).
- The section ***Bedömt mot verkligt slutpris*** is kept, without the motiverat värde columns.
