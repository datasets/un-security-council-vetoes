"""Download the UN's Security Council veto and voting files into archive/.
    python3 scripts/fetch.py        (standard library only)

archive/dppa-scvetoes.csv        every veto since 1946, as downloaded (UN Peace and Security Data Hub, via HDX)
archive/scvotes-vetoed.csv       the rows of the UN voting file (1992 on) whose outcome is a veto
archive/library-differences.csv  days on which the Dag Hammarskjöld Library's veto list counts differently
archive/sources.json             URL, bytes, sha256 and date of each download
The library page is only used as a check: it is not kept, and if it can't be read the last check stays.
"""
import collections, csv, datetime, hashlib, html, io, json, pathlib, re, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
HDX = "https://data.humdata.org/api/3/action/package_show?id="
GUIDE = "https://research.un.org/en/docs/sc/quick/veto"
MEMBERS = {"china": "China", "russian_federation_ussr": "Russia/USSR", "france": "France",
           "united_states": "United States", "united_kingdom": "United Kingdom"}
files = []


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)


def note(name, url, body, **extra):
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), **extra})
    print(f"{url}: {len(body)} bytes")


def hdx_csv(dataset):
    pkg = json.loads(get(HDX + dataset))["result"]
    if pkg["license_id"] != "cc-by-igo":
        raise SystemExit(f"fetch: {dataset}: licence is now {pkg['license_id']}")
    urls = [r["url"] for r in pkg["resources"] if r["url"].endswith(".csv")]
    if len(urls) != 1:
        raise SystemExit(f"fetch: {dataset}: expected one CSV, got {urls}")
    return urls[0], get(urls[0])


ARCHIVE.mkdir(exist_ok=True)
url, vetoes = hdx_csv("dppa-scvetoes")
(ARCHIVE / "dppa-scvetoes.csv").write_bytes(vetoes)
note("dppa-scvetoes.csv", url, vetoes)

url, votes = hdx_csv("dppa-scvotes")
rows = list(csv.DictReader(io.StringIO(votes.decode("utf-8-sig"))))
KEEP = ["id", "date", "meeting_record", "draft", "outcome", "yes", "no", "abstain"]
with open(ARCHIVE / "scvotes-vetoed.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, KEEP, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(r for r in rows if "veto" in r["outcome"].lower())
note("scvotes-vetoed.csv", url, votes, extract="rows whose outcome is a veto; bytes and sha256 are of the full file")

# The Library's list: count vetoes by day and members, and keep only the days that differ.
page = get(GUIDE).decode("utf-8", "replace")
src = re.search(r'src="([^"]*sc_veto_list/EN)"', page)
listing = get("https:" + src[1] if src[1].startswith("//") else src[1]) if src else b""
text = lambda c: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", c))).strip()
lib, starred = collections.Counter(), 0
for tr in re.findall(r"<tr.*?</tr>", listing.decode("utf-8", "replace"), re.S):
    td = [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
    if len(td) != 5:
        continue
    who = td[4].replace("USSR", "Russia/USSR").replace("Russian Federation", "Russia/USSR")
    named = "; ".join(sorted(m for m in MEMBERS.values() if m in who))
    lib[(datetime.datetime.strptime(td[0], "%d %B %Y").date().isoformat(), named)] += 1
    starred += "*" in td[4]
if sum(lib.values()) < 252:
    print(f"WARNING: Library list not read ({sum(lib.values())} rows); archive/library-differences.csv left as it was")
else:
    hub = collections.Counter()
    for r in csv.DictReader(io.StringIO(vetoes.decode("utf-8-sig"))):
        hub[(r["date"], "; ".join(sorted(v for k, v in MEMBERS.items() if r[k] == "1")))] += 1
    with open(ARCHIVE / "library-differences.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "members", "rows_in_library_list", "rows_in_data_hub"])
        w.writerows([*k, lib[k], hub[k]] for k in sorted(lib.keys() | hub.keys()) if lib[k] != hub[k])
    note("library-differences.csv", GUIDE, listing, rows=sum(lib.values()), starred=starred,
         extract="only days whose counts differ; bytes and sha256 are of the Library's table")

(ARCHIVE / "sources.json").write_text(json.dumps(
    {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2, ensure_ascii=False) + "\n")
