"""Build data/*.csv from the UN files in archive/.
    python3 scripts/build.py        (standard library only)

vetoes.csv: one row per vetoed vote. member-vetoes.csv: one row per member per vetoed vote.
vetoes-by-year.csv: count for each year and member, zeros included. Stops if the columns change, ids
repeat, a flag disagrees with the member count, a member's "no" is missing from the voting file, a
vetoed draft in the voting file is not in the list after 60 days, or the Library's list disagrees in a new place.
"""
import csv, datetime, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
A, DATA = ROOT / "archive", ROOT / "data"
COLS = ["id", "year", "date", "draft_res#", "record", "url_for_res#", "url_for_record", "#_of_pms", "agenda",
        "short_agenda", "china", "russian_federation_ussr", "france", "united_states", "united_kingdom", "last_update"]
# column -> (member, name in the voting file)
P5 = {"russian_federation_ussr": ("Russia/USSR", "Russian Federation"), "united_states": ("United States",) * 2,
      "united_kingdom": ("United Kingdom",) * 2, "china": ("China",) * 2, "france": ("France",) * 2}
SYMBOL = re.compile(r"S/(?:PV\.\d+|\d{4}/\d+|\d+)(?:/(?:Rev|Corr|Add)\.\d+)*")
# Days where the Library's list is known to count differently (see README, Caveats).
KNOWN = {"1946-06-18", "1946-06-26", "1950-11-30", "1955-12-13", "1960-12-03", "1972-09-10", "1972-09-29",
         "1980-01-07", "1980-01-11", "2025-02-24"}


def die(msg):
    raise SystemExit(f"build: {msg}")


def clean(s):
    return re.sub(r"\s+", " ", s.replace("\xa0", " ")).strip()


def cast_as(member, date):
    if member == "Russia/USSR":
        return "USSR" if date < "1991-12-24" else "Russian Federation"
    if member == "China":
        return "Republic of China" if date < "1971-10-25" else "People's Republic of China"
    return member


def write(name, header, rows):
    with open(DATA / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


with open(A / "dppa-scvetoes.csv", newline="", encoding="utf-8-sig") as f:
    rd = csv.DictReader(f)
    if rd.fieldnames != COLS:
        die(f"columns changed: {rd.fieldnames}")
    src = sorted(({k: clean(v) for k, v in r.items()} for r in rd), key=lambda r: (r["date"], int(r["id"])))
if len({r["id"] for r in src}) != len(src) or len(src) < 274:
    die(f"{len(src)} rows, or repeated ids")

with open(A / "scvotes-vetoed.csv", newline="", encoding="utf-8") as f:
    tally = {clean(r["draft"]): r for r in csv.DictReader(f)}
names = lambda s: {clean(x) for x in s.split(",") if x.strip()}

vetoes, casts, used = [], [], set()
for r in src:
    date = datetime.date.fromisoformat(r["date"]).isoformat()
    if date[:4] != r["year"] or date < "1946-02-16":
        die(f"id {r['id']}: date {date}, year {r['year']}")
    if any(r[k] not in ("0", "1") for k in P5):
        die(f"id {r['id']}: member flag not 0 or 1")
    members = [P5[k][0] for k in P5 if r[k] == "1"]
    if len(members) != int(r["#_of_pms"]) or not members:
        die(f"id {r['id']}: {members} vs {r['#_of_pms']}")
    # Symbol: a draft's own number if the text gives one, else a meeting record, else the source's link.
    found = SYMBOL.findall(re.sub(r"(?<=\.) (?=\d)", "", r["draft_res#"]))
    linked = SYMBOL.findall(r["url_for_res#"])
    found = [s for s in found if "PV." not in s] or found or linked
    if not found:
        die(f"id {r['id']}: no document symbol in {r['draft_res#']!r}")
    symbol = found[0]
    meeting = f"S/PV.{r['record']}" if r["record"].isdigit() else r["record"]
    if not SYMBOL.fullmatch(meeting) or meeting not in r["url_for_record"]:
        die(f"id {r['id']}: meeting record {r['record']!r}, {r['url_for_record']!r}")
    counts = ["", "", ""]
    t = tally.get(symbol)
    if t:
        if t["date"] != date:
            die(f"{symbol}: voting file date {t['date']} vs {date}")
        yes, no, abstain = (names(t[k]) for k in ("yes", "no", "abstain"))
        if {P5[k][1] for k in P5 if r[k] == "1"} != no & {v[1] for v in P5.values()} or len(yes | no | abstain) > 15:
            die(f"{symbol}: members disagree with the voting file")
        counts = [len(yes), len(no), len(abstain)]
        used.add(symbol)
    vetoes.append([r["id"], date, symbol, r["draft_res#"], "https://docs.un.org/en/" + symbol, meeting, r["url_for_record"],
                   len(members), "; ".join(members), r["agenda"], r["short_agenda"], *counts])
    casts += [[r["id"], date, m, cast_as(m, date), len(members), symbol, r["short_agenda"]] for m in members]
recent = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
# The UN adds a new veto to its voting file days before its veto list, so allow a recent gap.
missing = sorted(tally.keys() - used)
if any(tally[s]["date"] < recent for s in missing):
    die(f"vetoed drafts in the voting file but not in the veto list: {missing}")
if missing:
    print(f"WARNING: not yet in the UN's veto list: {missing}")
with open(A / "library-differences.csv", newline="", encoding="utf-8") as f:
    new = [r for r in csv.DictReader(f) if r["date"] not in KNOWN and r["date"] < recent]
if new:
    die(f"the Library's list now differs on {new}")

DATA.mkdir(exist_ok=True)
write("vetoes.csv", ["id", "date", "draft_symbol", "draft_as_listed", "draft_url", "meeting_symbol", "meeting_url",
                     "member_count", "members", "agenda_item", "topic", "votes_for", "votes_against", "abstentions"], vetoes)
write("member-vetoes.csv", ["id", "date", "member", "cast_as", "member_count", "draft_symbol", "topic"], casts)
last = int(json.loads((A / "sources.json").read_text(encoding="utf-8"))["retrieved"][:4])
order = [v[0] for v in P5.values()]
write("vetoes-by-year.csv", ["year", "member", "vetoes"],
      [[y, m, sum(c[2] == m and c[1][:4] == str(y) for c in casts)] for y in range(1946, last + 1) for m in order])
print(f"{len(vetoes)} vetoed votes, {len(casts)} member vetoes, to {vetoes[-1][1]}; {len(used)} with vote counts")
