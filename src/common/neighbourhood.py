# -*- coding: utf-8 -*-
"""Omradets framtid: how the neighbourhood is likely to develop, as a grade.

Introduced 2026-10-24 (uppdragsgivarens beslut). The question is not what the
neighbourhood is worth today -- the comparables already price that, and with
it everything buyers expect of the area's future. A premium for "the area
will improve" would count that twice, which is why the grade enters the
ranking and never the price (J, motiverat varde, maxbud). What the market
prices poorly is what is decided but not yet visible, and slow social drift,
and those are the three signals:

  tunnelbana   a decided metro station (NEW_STATIONS) brings the property
               within walking distance of the metro, or markedly closer to it.
               0 or +1. Only lines under construction count; a line that is
               still being studied is a hope, not a fact.
  befolkning   the RegSO's (SCB's regional statistical area, a neighbourhood
               of 5 000-20 000 people) drift over about ten years in median
               economic standard and in the share with at least three years
               of post-secondary education, each ranked against every RegSO
               in Stockholm county. -1, 0 or +1. Relative drift of this kind
               is the best documented predictor of which areas rise against
               the others; the level itself is already in the price.
               A RegSO whose population aged 25-64 grew by NEW_BUILD_GROWTH
               or more over the period counts 0 whatever its rank: there the
               drift is mostly new flats and the people who moved into them,
               a change that happens once rather than a trend that goes on.
               Known and left alone: a RegSO dominated by students (Ekhagen's
               "Universitetet") can drift down in education as the student
               housing turns over. A rule for that would be written for one
               area.
  planer       building planned nearby, read by hand from the municipality's
               zoning plans (the repo's facts.NEIGHBOURHOOD_PLANS). -1, 0 or
               +1: more services count up, long construction and many new
               flats count down. A plan that blocks the view is a risk to the
               flat itself and belongs among its risks as well.

The sum maps to five grades. What we do not know counts as 0 with a flag,
never silently: a property with no coordinates, a RegSO without statistics,
plans not read (AGENTS.md: "det vi inte vet raknas som noll med en flagga").

Why the metro and not all rail: the metro is what the Stockholm market is
known to price by distance, and it is the one network whose decided additions
are listed and dated in one place. A commuter-rail or light-rail station is
real access, but treating it as the metro would make Saltsjobanan's Sickla
equal to the blue line's.

The thresholds (WALK_M, GAIN_M, the quartiles, NEW_BUILD_GROWTH) are choices,
like the ranking weights, and not estimates.

Nothing here touches the network at build time. fetch() is called by each
repo's fetch_neighbourhood.py and writes raw/omradesdata.json; assess() reads
only that file and the hand-read plans.
"""
import json
import math
import time
import datetime
import urllib.parse
import urllib.request

from common.fetching import get

GRADES = ("Mycket god", "God", "Neutral", "Svag", "Mycket svag")
# The scale rank_check uses: best 4, worst 0, even steps.
SCALE = {"Mycket god": 4, "God": 3, "Neutral": 2, "Svag": 1, "Mycket svag": 0}

# Straight-line metres. 800 m is about a ten-minute walk on Stockholm's
# street grid; a station that brings the metro less than 300 m closer changes
# nothing anyone notices.
WALK_M = 800
GAIN_M = 300
# Within this distance an OSM station point is taken to be the new station
# itself. OSM already tags some of the Nacka stations as open.
SAME_STATION_M = 150
# The share of the county's RegSOs at either end that moves the signal.
QUARTILE = 0.25
# About ten years of drift; the base year is the first with data at or after
# the latest year minus this.
DRIFT_YEARS = 10
# Population growth over the education years at which the drift is taken to
# be new construction rather than a trend. Set before looking at which objects
# it moves (2026-10-25); the county as a whole grows far less than this.
NEW_BUILD_GROWTH = 0.30

# The decided metro stations at sites that have no metro today, with the
# region's own estimated start of traffic ("bedomd trafikstart"). New
# platforms at existing metro stations (Gullmarsplan, Fridhemsplan,
# Liljeholmen) are left out: they add a line, not access. Coordinates are the
# station or its entrances: OpenStreetMap where it has the station, otherwise
# the entrance streets the station page names, geocoded (+/- 100 m).
# Checked 2026-10-24.
NEW_STATIONS = (
    ("Grön linje till Arenastaden", 2029, "https://nyatunnelbanan.se/arenastaden/", (
        ("Hagastaden", ((59.3456, 18.0332), (59.3486, 18.0283))),
        ("Södra Hagalund", ((59.3575, 18.0141),)),
        ("Arenastaden", ((59.3681, 18.0055), (59.3639, 18.0085))))),
    ("Blå linje till Barkarby", 2028, "https://nyatunnelbanan.se/barkarby/", (
        ("Barkarbystaden", ((59.41416, 17.87752),)),
        ("Barkarby", ((59.40541, 17.85894),)))),
    ("Blå linje till Nacka och Söderort", 2032, "https://nyatunnelbanan.se/nacka-soderort/", (
        ("Sofia", ((59.31598, 18.08647),)),
        ("Hammarby kanal", ((59.30608, 18.09171),)),
        ("Sickla", ((59.30650, 18.12426),)),
        ("Järla", ((59.30810, 18.14872),)),
        ("Nacka", ((59.31199, 18.16528),)),
        ("Slakthusområdet", ((59.29213, 18.08012),)))),
    ("Gul linje", 2037, "https://nyatunnelbanan.se/gul-linje/", (
        ("Årstaberg", ((59.29983, 18.03172),)),
        ("Årstafältet", ((59.29484, 18.03870),)),
        ("Östbergahöjden", ((59.28893, 18.03699),)),
        ("Älvsjö", ((59.27788, 18.01242),)))),
)

SOURCES = dict(
    regso="https://geodata.scb.se/geoserver/stat/wfs (RegSO_2020)",
    inkomst="https://api.scb.se/OV0104/v1/doris/sv/ssd/HE/HE0110/HE0110I/Tab3InkDesoRegso",
    utbildning="https://api.scb.se/OV0104/v1/doris/sv/ssd/UF/UF0506/UF0506D/UtbSUNBefDesoRegso",
    tunnelbana="OpenStreetMap via Overpass, railway=station + station=subway",
)


def distance_m(a, b):
    """Great-circle metres between two (lat, lon) points."""
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = (math.sin((la2 - la1) / 2) ** 2
         + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2)
    return 2 * 6371000 * math.asin(math.sqrt(h))


def _new_points():
    for line, year, _url, stations in NEW_STATIONS:
        for name, points in stations:
            for p in points:
                yield line, year, name, p


def existing_metro(osm_stations):
    """[(name, (lat, lon))] of the metro as it runs today.

    OSM is ahead of the timetable for some of the stations under construction,
    so a point at a new station is dropped whatever its tags say.
    """
    new = [p for _l, _y, _n, p in _new_points()]
    return [(n, (la, lo)) for n, la, lo in osm_stations
            if all(distance_m((la, lo), p) > SAME_STATION_M for p in new)]


def transport_signal(point, osm_stations):
    """(signal, detail) for the decided metro stations, or (None, None) without a point."""
    if point is None or not osm_stations:
        return None, None
    today = min(((distance_m(point, p), n) for n, p in existing_metro(osm_stations)))
    new = min(((distance_m(point, p), n, line, year) for line, year, n, p in _new_points()))
    gain = today[0] - min(today[0], new[0])
    signal = 1 if new[0] <= WALK_M and gain >= GAIN_M else 0
    return signal, dict(idag_m=today[0], idag=today[1], ny_m=new[0], ny=new[1],
                        linje=new[2], ar=new[3])


def _years(series):
    return sorted(int(y) for y, v in series.items() if v is not None)


def _drift_years(regsos, key):
    """(base, latest) for the series `key`: the latest year most RegSOs have, and ~ten back."""
    count = {}
    for r in regsos.values():
        for y in _years(r.get(key) or {}):
            count[y] = count.get(y, 0) + 1
    if not count:
        return None
    top = max(count.values())
    latest = max(y for y, c in count.items() if c >= 0.9 * top)
    base = min(y for y, c in count.items() if c >= 0.9 * top and y >= latest - DRIFT_YEARS)
    return (base, latest) if base < latest else None


def _income_drift(r, yrs):
    s = r.get("inkomst") or {}
    a, b = s.get(str(yrs[0])), s.get(str(yrs[1]))
    return math.log(b / a) if a and b else None


def _education_drift(r, yrs):
    s = r.get("utbildning") or {}
    a, b = s.get(str(yrs[0])), s.get(str(yrs[1]))
    return (b - a) if a is not None and b is not None else None


def _growth(r, yrs):
    """Growth of the population aged 25-64 over the education years, or None."""
    s = r.get("antal") or {}
    a, b = s.get(str(yrs[0])), s.get(str(yrs[1]))
    return (b / a - 1) if a and b else None


def _rank(value, values):
    """The share of `values` below `value`, ties counted half: 0 worst, 1 best."""
    below = sum(1 for v in values if v < value)
    same = sum(1 for v in values if v == value)
    return (below + 0.5 * (same - 1)) / max(len(values) - 1, 1)


def population_signal(code, data):
    """(signal, detail) for the RegSO `code` against the county, or (None, None)."""
    regsos = data.get("regso") or {}
    r = regsos.get(code)
    yi, ye = _drift_years(regsos, "inkomst"), _drift_years(regsos, "utbildning")
    if r is None or yi is None or ye is None:
        return None, None
    own_i, own_e = _income_drift(r, yi), _education_drift(r, ye)
    if own_i is None or own_e is None:
        return None, None
    all_i = [v for v in (_income_drift(x, yi) for x in regsos.values()) if v is not None]
    all_e = [v for v in (_education_drift(x, ye) for x in regsos.values()) if v is not None]
    county = data.get("lan") or {}
    ci, ce = _income_drift(county, yi), _education_drift(county, ye)
    rank = (_rank(own_i, all_i) + _rank(own_e, all_e)) / 2
    by_rank = 1 if rank >= 1 - QUARTILE else -1 if rank <= QUARTILE else 0
    growth = _growth(r, ye)
    new_build = growth is not None and growth >= NEW_BUILD_GROWTH
    return (0 if new_build else by_rank), dict(
        ar_inkomst=yi, ar_utbildning=ye, rang=rank, antal=min(len(all_i), len(all_e)),
        efter_rang=by_rank, tillvaxt=growth, nybygge=new_build,
        inkomst_mot_lan=(math.exp(own_i - ci) - 1) if ci is not None else None,
        utbildning_mot_lan=(own_e - ce) if ce is not None else None)


def grade_of(total):
    """The grade for the summed signals."""
    return ("Mycket god" if total >= 2 else "God" if total == 1 else "Neutral" if total == 0
            else "Svag" if total == -1 else "Mycket svag")


def assess(key, data, plans):
    """The grade for one object and everything the report says about it.

    `data` is raw/omradesdata.json; `plans` maps key -> (signal, text) for the
    plans read by hand. Returns dict(betyg, signaler, okant, ...).
    """
    obj = (data.get("objekt") or {}).get(key) or {}
    point = (obj["lat"], obj["lon"]) if obj.get("lat") is not None else None
    t, t_detail = transport_signal(point, data.get("tunnelbana") or [])
    b, b_detail = population_signal(obj.get("regso"), data)
    p, p_text = plans.get(key, (None, None))
    signals = dict(tunnelbana=t, befolkning=b, planer=p)
    return dict(
        betyg=grade_of(sum(v for v in signals.values() if v is not None)),
        signaler=signals, okant=[k for k, v in signals.items() if v is None],
        regsonamn=obj.get("regsonamn"), tunnelbana=t_detail, befolkning=b_detail,
        planer=p_text, hamtad=data.get("hamtad"))


# ------------------------------------------------------------------ the text
def _km(m):
    return ("%d m" % (round(m / 50) * 50)) if m < 1000 else ("%.1f km" % (m / 1000)).replace(".", ",")


def _against(x, unit, verb):
    """'vuxit 3 % mer än länets', 'ökat 1 procentenhet mindre än länets', ..."""
    n = round(abs(x))
    if n == 0:
        return "%s lika mycket som länets" % verb
    if unit == "%":
        amount = "%d %%" % n
    else:
        amount = "%d %s" % (n, "procentenhet" if n == 1 else "procentenheter")
    return "%s %s %s än länets" % (verb, amount, "mer" if x > 0 else "mindre")


def _sign(v):
    return "räknas som 0" if v is None else "%+d" % v if v else "0"


def describe(a):
    """The grade's reasons in Swedish, one sentence per signal. Markup-free."""
    s = a["signaler"]
    out = []
    d = a["befolkning"]
    if d:
        by_rank = d.get("efter_rang", s["befolkning"])
        place = ("bland de %d %% starkaste" % (100 * QUARTILE) if by_rank == 1
                 else "bland de %d %% svagaste" % (100 * QUARTILE) if by_rank == -1
                 else "i mitten")
        text = ("%s (SCB:s statistikområde): %d–%d har medianinkomsten (ekonomisk standard, "
                "fasta priser) %s, och %d–%d har andelen med minst treårig eftergymnasial "
                "utbildning %s. Det placerar området %s av länets %d"
                % (a["regsonamn"] or "Området", d["ar_inkomst"][0], d["ar_inkomst"][1],
                   _against(100 * d["inkomst_mot_lan"], "%", "vuxit"),
                   d["ar_utbildning"][0], d["ar_utbildning"][1],
                   _against(d["utbildning_mot_lan"], "pe", "ökat"), place, d["antal"]))
        if d.get("nybygge") and by_rank:
            text += (", men antalet invånare i åldern 25–64 år ökade med %d %% under samma tid. "
                     "Förändringen speglar då främst nya bostäder och dem som flyttade in – "
                     "något som sker en gång och inte är en trend som fortsätter (0)."
                     % round(100 * d["tillvaxt"]))
        else:
            text += " (%s)." % _sign(s["befolkning"])
        out.append(text)
    else:
        out.append("Befolkningens utveckling: SCB:s statistik finns inte för bostadens läge "
                   "(%s)." % _sign(None))
    d = a["tunnelbana"]
    if d:
        if s["tunnelbana"]:
            out.append("Tunnelbana: närmaste station i dag är %s på %s; %s ger %s på %s, "
                       "bedömd trafikstart %d (%s)."
                       % (d["idag"], _km(d["idag_m"]), d["linje"], d["ny"], _km(d["ny_m"]),
                          d["ar"], _sign(1)))
        else:
            out.append("Tunnelbana: närmaste station i dag är %s på %s, och ingen beslutad "
                       "station kommer bostaden närmare (0)." % (d["idag"], _km(d["idag_m"])))
    else:
        out.append("Tunnelbana: bostadens läge är inte känt (%s)." % _sign(None))
    if a["planer"]:
        out.append("Planerat byggande: %s (%s)." % (a["planer"], _sign(s["planer"])))
    else:
        out.append("Planerat byggande i närheten: inte läst (%s)." % _sign(None))
    return " ".join(out)


# --------------------------------------------------------------- the fetching
_WFS = "https://geodata.scb.se/geoserver/stat/wfs"
_PX = "https://api.scb.se/OV0104/v1/doris/sv/ssd/"
# Overpass mirrors in the order they answered on 2026-10-24; the main server
# refused stdlib requests (406) that day.
_OVERPASS = ("https://maps.mail.ru/osm/tools/overpass/api/interpreter",
             "https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter")
# Greater Stockholm, wide enough for every object either analysis has had.
_BBOX = (59.05, 17.45, 59.65, 18.65)
# SCB asks for at most 30 calls per 10 seconds.
PAUSE = 1.0


# SCB's geoserver drops a connection now and then, after a few dozen calls.
BACKOFF = (5, 20, 60)


def _json(url, body=None, timeout=90):
    for wait in (0,) + BACKOFF:
        time.sleep(wait)
        try:
            if body is None:
                data, _ct, _u = get(url, timeout=timeout)
                return json.loads(data.decode("utf-8"))
            req = urllib.request.Request(url, json.dumps(body).encode("utf-8"),
                                         {"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8"))
        except (OSError, ValueError) as e:
            err = e
            print("   försöker igen (%s) %s" % (type(e).__name__, url[:80]))
    raise err


def regso_at(lat, lon):
    """(code, name) of the RegSO containing the point, or (None, None)."""
    q = urllib.parse.urlencode(dict(
        service="WFS", version="1.1.0", request="GetFeature", typeName="stat:RegSO_2020",
        outputFormat="application/json", propertyName="regsokod,regsonamn",
        cql_filter="INTERSECTS(sp_geometry,SRID=4326;POINT(%r %r))" % (lon, lat)))
    f = _json(_WFS + "?" + q)["features"]
    return (f[0]["properties"]["regsokod"], f[0]["properties"]["regsonamn"]) if f else (None, None)


def _px(path, query):
    body = {"query": [{"code": k, "selection": {"filter": "item", "values": v}}
                      for k, v in query.items()], "response": {"format": "json"}}
    time.sleep(PAUSE)
    return _json(_PX + path, body)["data"]


def _num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None   # SCB's ".." -- no figure for the year


def _county_regsos(path):
    """The plain (2020) RegSO codes of Stockholm county in the table's region list."""
    meta = _json(_PX + path)
    region = next(v for v in meta["variables"] if v["code"] == "Region")
    return [c for c in region["values"] if c.startswith("01") and len(c) == 8 and c[4] == "R"]


def fetch_population():
    """{"regso": {code: {...}}, "lan": {...}} for every RegSO in Stockholm county."""
    inc, edu = ("HE/HE0110/HE0110I/Tab3InkDesoRegso", "UF/UF0506/UF0506D/UtbSUNBefDesoRegso")
    codes = _county_regsos(inc)
    out = {c: dict(inkomst={}, utbildning={}, antal={}) for c in codes}
    county = dict(inkomst={}, utbildning={}, antal={})
    for i in range(0, len(codes), 200):
        for row in _px(inc, {"Region": codes[i:i + 200] + ["01"], "ContentsCode": ["000008AB"]}):
            (code, year), v = row["key"], _num(row["values"][0])
            (county if code == "01" else out[code])["inkomst"][year] = v
    counts = {}
    edu_codes = set(_county_regsos(edu))
    shared = [c for c in codes if c in edu_codes]
    for i in range(0, len(shared), 100):
        for row in _px(edu, {"Region": shared[i:i + 100] + ["01"],
                             "UtbildningsNiva": ["21", "3+4", "5", "6", "US"]}):
            (code, level, year), v = row["key"], _num(row["values"][0])
            c = counts.setdefault((code, year), {})
            c[level] = v
    for (code, year), c in counts.items():
        total = sum(v for v in c.values() if v is not None)
        share = 100 * c["6"] / total if total and c.get("6") is not None else None
        r = county if code == "01" else out[code]
        r["utbildning"][year] = share
        # The table counts everyone aged 25-64, so the sum is also the head
        # count that tells new construction from drift.
        r["antal"][year] = total or None
    return dict(regso=out, lan=county)


def fetch_metro():
    """[(name, lat, lon)] for every metro station point OSM has in the area."""
    q = ('[out:json][timeout:90];(nwr["railway"="station"]["station"="subway"](%s,%s,%s,%s););'
         "out center tags;" % _BBOX)
    err = None
    for url in _OVERPASS * 2:
        try:
            req = urllib.request.Request(url, urllib.parse.urlencode({"data": q}).encode(),
                                         {"User-Agent": "property-analysis (stdlib)"})
            with urllib.request.urlopen(req, timeout=150) as r:
                els = json.loads(r.read().decode("utf-8"))["elements"]
            out = []
            for e in els:
                c = e.get("center") or e
                if e.get("tags", {}).get("name") and c.get("lat") is not None:
                    out.append((e["tags"]["name"], c["lat"], c["lon"]))
            if out:
                return out
        except Exception as e:   # one mirror down is normal for Overpass
            err = e
    raise RuntimeError("ingen Overpass-server svarade: %s" % err)


def fetch(out_file, points, old=None):
    """Fetch everything assess() needs and write it to `out_file`.

    `points` maps key -> (lat, lon) or None. An object whose RegSO is already
    known keeps it: a point does not move. The statistics and the stations are
    fetched again in full, since a new year or a new station changes the
    ranks of all objects at once.
    """
    data = dict(old or {})
    data["kallor"] = SOURCES
    objects = data.setdefault("objekt", {})

    def save():
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)

    # Saved after every step: the sources fail one at a time (Overpass most
    # of all), and a failed step must not throw away the ones before it.
    for key, p in sorted(points.items()):
        if p is None:
            objects.setdefault(key, dict(lat=None, lon=None, regso=None, regsonamn=None))
            continue
        prev = objects.get(key) or {}
        if prev.get("regso") and (prev.get("lat"), prev.get("lon")) == tuple(p):
            continue
        code, name = regso_at(*p)
        time.sleep(PAUSE)
        objects[key] = dict(lat=p[0], lon=p[1], regso=code, regsonamn=name)
        print("  %-24s %s %s" % (key, code, name))
        save()
    failed = []
    for what, step in (("befolkning", lambda: data.update(fetch_population())),
                       ("tunnelbana", lambda: data.update(tunnelbana=fetch_metro()))):
        try:
            step()
            save()
        except Exception as e:
            # The previous fetch stays and its date with it: the build then
            # dates the grade by what it actually rests on.
            failed.append(what)
            print("  %s: hämtningen misslyckades (%s: %s); det förra underlaget står kvar"
                  % (what, type(e).__name__, e))
    if not failed:
        data["hamtad"] = datetime.date.today().isoformat()
    save()
    return data
