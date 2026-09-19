# -*- coding: utf-8 -*-
"""Modellens konstanter, avlasta ur underlaget vid korning.

Tidigare stod de som tal i kallkoden och som tal i rapporttexten, skattade en
gang och sedan aldrig igen. Nar slutpriserna hamtades om gled bada isar fran
underlaget utan att nagot gick sonder: rapporten pastod n = 2 559 nar poolerna
innehöll 2 662 rader, epoknivan for 1990+ stod kvar pa 0,760 nar materialets egen
median sagt 0,701, och vaningsavdraget for gatuplan angavs till 6 % nar det var
3,6 %. Ingen av siffrorna var fel nar den skrevs. Alla var fel nar den lastes.

Modulen ar darfor enda kallan till de tal som beskriver materialet - bade de
modellen raknar med och de rapporten trycker. Skattas de pa ett stalle kan de
inte langre saga olika saker pa tva.

Berakningarna cachas per process: build_report laser dem ett tiotal ganger.

Kors direkt:  python metod_tal.py
"""
import os, sys, json, statistics, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding="utf-8")

import pooler
import regression_lgh as R

HERE = os.path.dirname(os.path.abspath(__file__))
KALLA = os.path.join(HERE, "raw", "slutpriser.json")
BERIKNING = os.path.join(HERE, "raw", "berikning.json")

# Epokgranser. Buckets: <1900, 1900-29, 1930-59, 1960-89, 1990+. Normeringsbasen
# ar 1900-29, alltsa den bucket som far nivan 1,000.
EPOK_GRANSER = (1900, 1930, 1960, 1990, 9999)
EPOK_BAS = 1
EPOK_MIN_N = 20         # tunnare bucket an sa far bara granna bucketens niva

VANING_MIN_N = 30
UTRUSTNING_NYCKLAR = ("elevator", "balcony", "fireplace")

_cache = {}


def _minne(nyckel, gor):
    if nyckel not in _cache:
        _cache[nyckel] = gor()
    return _cache[nyckel]


def rader():
    """Alla poolrader, med berikningens byggar/avgift/amenities palagda.

    Egen laddning och inte varde_lgh.las_pool(): varde_lgh laser sina konstanter
    harifran, sa importen far inte ga at bada hallen.
    """
    def gor():
        with open(KALLA, encoding="utf-8") as f:
            pd = json.load(f)
        ber = {}
        if os.path.exists(BERIKNING):
            with open(BERIKNING, encoding="utf-8") as f:
                ber = json.load(f)
        ut = {}
        for k, v in pd.items():
            ut[k] = dict(v, rader=[
                dict(r,
                     # berikning.json ar ett lagrat format med svensk stavning.
                     avgift=ber.get(r.get("url") or "", {}).get("avgift"),
                     byggar=ber.get(r.get("url") or "", {}).get("byggar"),
                     amenities=ber.get(r.get("url") or "", {}).get("amenities"))
                for r in v["rader"]])
        return ut
    return _minne("pd", gor)


def _alla():
    return [r for v in rader().values() for r in v["rader"]]


# ---------------------------------------------------------------- underlaget
def underlag():
    """Storlek, spann och alder pa det material allt annat vilar pa."""
    def gor():
        alla = _alla()
        datum = sorted(r["datum"] for r in alla)
        horisont = datetime.date(*[int(x) for x in datum[-1].split("-")])
        idag = datetime.date.today()
        return dict(
            n=len(alla), pooler=len(rader()),
            aldst=datum[0], nyast=datum[-1],
            horisont=horisont, varderingsdag=idag,
            alder_man=(idag.year - horisont.year) * 12 + (idag.month - horisont.month),
            berikade=sum(1 for r in alla if r.get("amenities") is not None))
    return _minne("underlag", gor)


# ---------------------------------------------------------------- k_boa
def regr():
    """Innerstadens poolade regression, med leave-one-out over de fina poolerna."""
    def gor():
        pd = {k: v for k, v in rader().items()}
        r = R.regression(R.INNERSTAD, pd)
        loo = []
        for drop in R.INNERSTAD:
            q = R.regression([k for k in R.INNERSTAD if k != drop], pd)
            if q:
                loo.append((pd[drop]["namn"], q["n"], q["k_boa"], q["r2"]))
        k = r["k_boa"]
        varden = [x[2] for x in loo]
        return dict(r, loo=loo, loo_min=min(varden), loo_max=max(varden),
                    loo_spann_pct=100 * max(abs(v / k - 1) for v in varden))
    return _minne("regr", gor)


# ---------------------------------------------------------------- epok
def epok():
    """Medianpris per kvm och byggnadsepok, samt nivaerna normerade mot 1900-29.

    Stegvis och inte en rat linje: fallet ar monotont men ojamnt - nastan platt
    mellan 1900 och 1960, brant mellan 1930 och 1990 - sa en linje lagger pa
    varde for varje ar bakat aven inom en epok dar marknaden inte skiljer alls.
    """
    def gor():
        hinkar = {g: [] for g in EPOK_GRANSER}
        for r in _alla():
            b, boa = r.get("byggar"), r.get("boa")
            if not b or not boa:
                continue
            for g in EPOK_GRANSER:
                if b < g:
                    hinkar[g].append(r["pris"] / boa)
                    break
        med = {g: (statistics.median(v) if v else None) for g, v in hinkar.items()}
        bas = med[EPOK_GRANSER[EPOK_BAS]]
        nivaer, tunna, forra = [], [], 1.0
        for g in EPOK_GRANSER:
            n = len(hinkar[g])
            if med[g] and n >= EPOK_MIN_N:
                forra = med[g] / bas
            elif n:
                tunna.append(g)
            nivaer.append((g, forra))
        return dict(tabell=tuple(nivaer), median=med,
                    n={g: len(v) for g, v in hinkar.items()}, tunna=tunna)
    return _minne("epok", gor)


# ---------------------------------------------------------------- vaning
def vaning():
    """Medianpris per kvm och vaningsplan, samt avdragen relativt plan 2 och uppat.

    Materialet visar ett bottenvaningsavdrag och darefter en platt kurva. Det ar
    ingen premie for hojd, sa modellen prissatter inte hojd - den drar av for
    gatuplan och lamnar resten platt.
    """
    def gor():
        per = {}
        for r in _alla():
            v, boa = r.get("vaning"), r.get("boa")
            if v is None or not boa:
                continue
            per.setdefault(int(v), []).append(r["pris"] / boa)
        ovan = [x for k, v in per.items() if k >= 2 for x in v]
        bas = statistics.median(ovan)
        niva = {}
        for plan in (0, 1):
            v = per.get(plan) or []
            niva[plan] = (statistics.median(v) / bas - 1) if len(v) >= VANING_MIN_N else 0.0
        return dict(niva=niva, bas=bas,
                    median={k: statistics.median(v) for k, v in per.items()},
                    n={k: len(v) for k, v in per.items()},
                    n_tot=sum(len(v) for v in per.values()))
    return _minne("vaning", gor)


# ---------------------------------------------------------------- utrustning
def utrustning():
    """Hiss, balkong och oppen spis, skattade ur de berikade jamforelseobjekten.

    Poolad regression over innerstadens fina pooler: en konstant per pool, boarea,
    epoknivan som aldersterm och en dummy per utrustningsdel. Aldern kontrolleras
    med epoknivan och inte med artalet rakt av, sa att skattningen ar gjord i
    samma form som modellen sedan raknar i.

    Kontrasten ar ojamn - hiss finns i nastan nio av tio rader - och det ska
    lasas ut i rapporten i stallet for att gommas: en term identifierad ur ett
    fatal motexempel ar inte lika val underbyggd som de andra tva.
    """
    def gor():
        obs = [(k, r) for k, v in rader().items() if k in R.INNERSTAD
               for r in v["rader"]
               if r.get("amenities") is not None and r.get("byggar") and r.get("boa")]
        # Bara pooler som faktiskt bidrar med berikade rader far en egen konstant.
        # En pool utan observationer ger en dummykolumn som ar noll rakt igenom,
        # och da blir normalekvationerna singulara - regressionen dor med en
        # division med noll i stallet for att saga vad som saknas. Det intraffar
        # sa fort en ny fin pool laggs till innan berika.py har hunnit hamta dess
        # jamforelseobjekt, alltsa varje gang annonslistan vaxer.
        med_obs = {k for k, _ in obs}
        nycklar = [k for k in R.INNERSTAD if k in med_obs]
        if not nycklar:
            raise SystemExit("Inga berikade jamforelseobjekt - kor berika.py forst.")
        e = epok()["tabell"]

        def niva(ar):
            for grans, n in e:
                if ar < grans:
                    return n
            return e[-1][1]

        def passa(med_am):
            X, y = [], []
            for k, r in obs:
                d = [0] * len(nycklar)
                d[nycklar.index(k)] = 1
                rad = d + [r["boa"], niva(r["byggar"])]
                if med_am:
                    rad += [1 if a in (r["amenities"] or []) else 0
                            for a in UTRUSTNING_NYCKLAR]
                X.append(rad)
                y.append(r["pris"])
            b = R.ols(X, y)
            yhat = [sum(X[i][j] * b[j] for j in range(len(b))) for i in range(len(y))]
            ybar = sum(y) / len(y)
            ss_tot = sum((v - ybar) ** 2 for v in y)
            r2 = 1 - sum((y[i] - yhat[i]) ** 2 for i in range(len(y))) / ss_tot
            return b, r2

        b0, r2_utan = passa(False)
        b1, r2_med = passa(True)
        bas = len(nycklar) + 2
        koef = {a: b1[bas + i] for i, a in enumerate(UTRUSTNING_NYCKLAR)}
        finns = {a: sum(1 for _, r in obs if a in (r["amenities"] or []))
                 for a in UTRUSTNING_NYCKLAR}
        return dict(koef=koef, n=len(obs), r2_utan=r2_utan, r2_med=r2_med,
                    k_boa=b1[len(nycklar)], finns=finns, pooler=len(nycklar),
                    utan_berikning=[k for k in R.INNERSTAD if k not in med_obs],
                    svagast=min(finns, key=lambda a: min(finns[a], len(obs) - finns[a])))
    return _minne("utrustning", gor)


# ---------------------------------------------------------------- backtest
def backtest():
    """Medelfel mot de objekt som salts, raknat utan deras egen affar i poolen.

    Importen av varde_lgh ar medvetet uppskjuten: varde_lgh laser sina konstanter
    ur den har modulen, sa en import i toppen hade blivit cirkular.

    Per objekt ingar bade medianen och felet, och inte bara medelfelet. Skalet ar
    att rapporten forut raknade tabellens felkolumn sjalv, pa o["pris_med"] - det
    vill saga med bostadens egen affar kvar i poolen. Samma mening, "modellens
    median ligger i snitt X % fran det som faktiskt betalades", stod darfor med 8 %
    vid tabellen och 9,3 % i metodrutan, och lasaren hade ingen chans att se att
    det var tva olika mattstockar. En modell som far se facit innan den gissar ar
    dessutom inte ett prov, sa det var den lagre siffran som var fel.
    """
    def gor():
        import varde_lgh as VL
        import salda
        from data_objekt import ALLA
        pd = VL.las_pool()
        # ALLA och inte OBJEKT: de salda objekten ar till storsta delen sadana
        # som fallit ur annonslistan, och det ar just de som ar facit.
        sd = salda.alla([o["slug"] for o in ALLA])
        per = {}
        for slug, f in sd.items():
            if not f["sald"]:
                continue
            # Filtreringen ligger i varde_lgh.utan_egen(): rapporten behover
            # numera samma sak nar en sald bostad ska trycka en prisbedomning i
            # rangordningen, och tva kopior hade forr eller senare gett tva olika
            # tal for samma bostad utan att nagot gick sonder.
            ren = VL.utan_egen(slug, f["slutpris"], pd)
            lo, med, hi = VL.varde(slug, ren)[1:4]
            per[slug] = dict(median=med, lag=lo, hog=hi, slutpris=f["slutpris"],
                             fel=(med - f["slutpris"]) / f["slutpris"] * 100)
        fel = [abs(v["fel"]) for v in per.values()]
        return dict(n=len(fel), medelfel=(sum(fel) / len(fel)) if fel else None,
                    per=per)
    return _minne("backtest", gor)


if __name__ == "__main__":
    u = underlag()
    print("UNDERLAG   %d rader i %d pooler, %s .. %s" % (u["n"], u["pooler"], u["aldst"], u["nyast"]))
    print("           horisont %s, varderingsdag %s, alder %d man, %d berikade"
          % (u["horisont"], u["varderingsdag"], u["alder_man"], u["berikade"]))

    r = regr()
    print("\nK_BOA      %.0f kr/kvm  (n=%d, %d pooler, R2=%.3f)"
          % (r["k_boa"], r["n"], r["pooler"], r["r2"]))
    print("           leave-one-out %.0f - %.0f, alltsa +/-%.1f %%"
          % (r["loo_min"], r["loo_max"], r["loo_spann_pct"]))

    e = epok()
    print("\nEPOK")
    for g, niva in e["tabell"]:
        namn = "<%d" % g if g < 9999 else "1990+"
        print("  %-8s n=%-4d median %8.0f kr/kvm   niva %.3f"
              % (namn, e["n"][g], e["median"][g] or 0, niva))
    if e["tunna"]:
        print("  tunna buckets (bar granne): %s" % e["tunna"])

    v = vaning()
    print("\nVANING     (bas: plan 2 och uppat, %.0f kr/kvm)" % v["bas"])
    for plan in sorted(v["median"]):
        if plan > 6:
            continue
        extra = "   avdrag %+.1f %%" % (100 * v["niva"][plan]) if plan in v["niva"] else ""
        print("  plan %-3d n=%-4d median %8.0f%s" % (plan, v["n"][plan], v["median"][plan], extra))

    t = utrustning()
    print("\nUTRUSTNING n=%d  R2 %.3f -> %.3f" % (t["n"], t["r2_utan"], t["r2_med"]))
    for a, kr in t["koef"].items():
        print("  %-10s %+10.0f kr   (finns i %d av %d)" % (a, kr, t["finns"][a], t["n"]))
    print("  svagast identifierad: %s" % t["svagast"])

    b = backtest()
    print("\nBACKTEST   %.1f %% medelfel mot %d salda" % (b["medelfel"], b["n"]))
