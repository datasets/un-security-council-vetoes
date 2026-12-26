The five permanent members of the UN Security Council blocked 274 votes between 1946 and the end of October 2026. The Soviet Union and Russia cast about 160 of those vetoes, the United States 95, Britain 32, China 23 and France 18. (A veto by two or three of them counts once for each.) This dataset gives every one on the UN's list, with the date, the draft, the topic, who voted against and links to the UN documents.

Updated weekly from the UN's own file, which changes only when a veto is cast or a record is corrected (see Upkeep).

## What stands out

- **Moscow first, then Washington.** The Soviet Union had cast 109 vetoes before the United States used its first, in March 1970, over Southern Rhodesia (now Zimbabwe). Since then the US has cast 95 and Moscow about 55.
- **US vetoes since 1990 are nearly all about one conflict.** Of 28, 24 were about Israel and the Palestinians, including the 2024 bid for Palestinian membership. The US was the only permanent member against every time.
- **Russia is back to using it often.** It cast 6 vetoes in the 1990s and 2000s together, then 19 in the 2010s and another 19 from 2020 to October 2026. Syria accounts for 18 and Ukraine for 6.
- **China rarely acts alone.** It joined Moscow in 19 of its 23 vetoes.
- **Britain and France stopped in 1989.** Their last veto, in December that year, was cast with the US on the invasion of Panama.

## Data

### data/vetoes.csv

One row per vetoed vote: the `date`, the draft (`draft_symbol`, `draft_as_listed`, `draft_url`), the meeting record (`meeting_symbol`, `meeting_url`), the `members` that voted against, the formal `agenda_item` and the UN's shorter `topic`. From 1992 it also has the count: `votes_for`, `votes_against` and `abstentions` (blank for three votes on amendments).

### data/member-vetoes.csv

One row per country per vetoed vote, 332 in all, because 45 votes were blocked by two or three members at once. `cast_as` says who held the seat at the time and `member_count` whether the country acted alone (1) or not.

### data/vetoes-by-year.csv

Vetoes per year for each permanent member, zeros included.

## Caveats

- **Votes, not resolutions.** The UN counts each vetoed vote, including votes on single paragraphs, on amendments and on whether a question was procedural. On 13 December 1955 the Council voted name by name on one draft admitting new members, and that day alone adds 16 vetoes.
- **Other counts are lower.** The UN's Dag Hammarskjöld Library publishes a [list with 252 rows](https://research.un.org/en/docs/sc/quick/veto). It leaves out the 16 votes of 13 December 1955 and several on paragraphs or amendments, and enters three votes twice, under two dates of the same meeting. [Every difference is here](https://github.com/datasets/un-security-council-vetoes/blob/main/archive/library-differences.csv). An asterisk there marks a veto taken from the file used here, mostly on a paragraph or amendment.
- **Two seats changed hands.** Russia took over the Soviet seat in December 1991. China's seat belonged to the Republic of China (Taiwan) until October 1971; it cast one veto, against Mongolia's membership in 1955. The Library's list doesn't have it.
- **Secret ballots are mostly missing.** Votes on choosing a Secretary-General are secret. The records of 1953 and 1996 don't name the member; the Library attributes them to the USSR and the US. Other closed ballots are missing from the UN's file altogether, such as China's repeated vetoes of Kurt Waldheim in 1981.
- **Some dates are the last day of a meeting.** The Soviet veto on Afghanistan, for example, is dated 9 January 1980, for a meeting held on 7 and 9 January.
- **The newest veto can be missing for a while.** The UN's voting file shows a Russian veto on 23 December 2026, on the tribunal that finishes the work of the Rwanda and Yugoslavia courts. The UN had not added it to its list of vetoes by 26 December, so it is not counted in the figures above.
- **Threats don't show.** Drafts dropped because a veto was expected are not counted.

## Source and licence

Source: UN Peace and Security Data Hub, [Security Council Data: Vetoes Since 1946](https://data.humdata.org/dataset/dppa-scvetoes) and, for the vote counts, [Voting Records of the Security Council](https://data.humdata.org/dataset/dppa-scvotes), retrieved 22 December 2026. The files are in [`archive/`](https://github.com/datasets/un-security-council-vetoes/tree/main/archive).

Licence: both files are published under "Creative Commons Attribution for Intergovernmental Organisations (CC BY-IGO)", [version 3.0](https://creativecommons.org/licenses/by/3.0/igo/legalcode): reuse for any purpose with credit to the United Nations. Reshaped by DataHub, with links to drafts rebuilt from their symbols; the UN does not endorse this copy.

The Library's web page is under stricter terms, for "personal, non-commercial use, without any right to resell or redistribute" ([UN terms of use](https://www.un.org/en/about-us/terms-of-use)), so we use it only as a check and don't copy it.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/un-security-council-vetoes/blob/main/.github/workflows/update.yml) downloads both files every Wednesday. The build stops if the columns change, a veto disappears, the voting file names different members or has a veto that is still not in the list after 60 days, or the Library's list differs somewhere new. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
