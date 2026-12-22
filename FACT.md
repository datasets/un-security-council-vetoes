# Fact sheet (excluded from DataHub sync)
274 vetoed votes, 332 member vetoes, 16 Feb 1946 to 30 Oct 2026. Russia/USSR 164, US 95, UK 32, China 23, France 18. 229 by one member, 32 by two, 13 by three (45 joint).
Before the first US veto (17 Mar 1970, Southern Rhodesia, S/9696): USSR 109. Since 1 Jan 1970: US 95, Russia/USSR 55.
Since 1990: Russia 44, US 28 (all alone), China 20. US topics: 19 Middle East incl. Palestinian question, 4 occupied Arab territories, 1 Palestinian membership (S/2024/312), and Panama 1990, Secretary-General 1996, Bosnia 2002, terrorism 2020. Russia: Syria 18, Ukraine 6. China: Syria 10, all with Russia.
Russia by decade: 1990s 2, 2000s 4, 2010s 19, 2020s 19. China with Russia/USSR: 19 of 23. Last UK and French veto 23 Dec 1989 (Panama, S/21048).
13 Dec 1955, S/3502: 16 vetoes, 15 USSR and 1 Republic of China (Mongolia: S/PV.704, para. on the words naming it, 8 to 1 with 2 abstentions).
Library list: 252 rows, 15 starred. S/PV.2190 was held on 7 and 9 January 1980.

    python3 - <<'P'
    import csv, collections as c
    m=list(csv.DictReader(open('data/member-vetoes.csv'))); v=list(csv.DictReader(open('data/vetoes.csv')))
    n=lambda f: dict(c.Counter(r['member'] for r in m if f(r)))
    print(len(v), len(m), n(lambda r:1), c.Counter(r['member_count'] for r in v))
    print('before first US veto', n(lambda r:r['date']<'1970-03-17'), 'since 1970', n(lambda r:r['date']>='1970'), 'since 1990', n(lambda r:r['date']>='1990'))
    for w in ('United States','Russia/USSR','China'):
        x=[r for r in m if r['member']==w]; y=[r for r in x if r['date']>='1990']
        print(w, 'alone since 1990:', sum(r['member_count']=='1' for r in y), c.Counter(r['topic'] for r in y).most_common(), sorted(c.Counter(r['date'][:3]+'0s' for r in x).items()))
    print('China with Russia', sum('China' in r['members'] and 'Russia' in r['members'] for r in v), 'last UK/France', max(r['date'] for r in m if r['member'] in ('France','United Kingdom')))
    print('Dec 1955', c.Counter(r['members'] for r in v if r['date']=='1955-12-13'), 'US against counts', c.Counter(r['votes_against'] for r in v if r['members']=='United States' and r['date']>='1990'))
    P
