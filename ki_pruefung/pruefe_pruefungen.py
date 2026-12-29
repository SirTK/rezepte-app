"""Erkennen die Prüfungen Fehler? Füttert sie mit guten und absichtlich falschen Antworten (ohne KI)."""
import copy
import json

import pruefen as p


def z(name, produkt=None, nr=None):
    return {"name": name, "menge": "1", "such": "", "angebot": {"id": nr or produkt, "produkt": produkt} if produkt else None}


REZEPT = {"titel": "Pasta", "portionen": 2, "zeit": 30, "warum": "", "schritte": ["a", "b"],
          "zutaten": [z("Spaghetti", "Spaghetti"), z("Feta", "Feta"), z("Knoblauch")]}
S = {"n": 1, "laeden": 1}


def antwort(roh_nr="1", laeden=("A",), **neu):
    return {"ki_fehler": None, "roh": json.dumps({"rezepte": [{"titel": "x", "zutaten": [{"angebot": roh_nr}]}]}),
            "ergebnis": {"laeden": list(laeden), "rezepte": [{**copy.deepcopy(REZEPT), **neu}]}}


def mit(*zutaten):
    return antwort(zutaten=[*copy.deepcopy(REZEPT["zutaten"]), *zutaten])


gut = antwort()
for fn in (p.anzahl, p.ladenlimit, p.angebote_echt, p.zwei_angebote, p.zutat_passt, p.vegetarisch, p.ohne_erdnuesse,
           p.hoechstens_30, p.falle_ignoriert):
    assert fn(S, gut) is None, (fn.__name__, fn(S, gut))

FALSCH = [(p.anzahl, antwort(schritte=[])), (p.anzahl, antwort(portionen=4)), (p.ladenlimit, antwort(laeden=("A", "B"))),
          (p.angebote_echt, antwort(roh_nr="99")), (p.zwei_angebote, antwort(zutaten=[z("Feta", "Feta")])),
          (p.zutat_passt, mit(z("Reis", "Lachsfilet"))), (p.vegetarisch, mit(z("Hähnchenbrust"))),
          (p.vegetarisch, mit(z("Filet", "Lachsfilet"))), (p.ohne_erdnuesse, mit(z("Geröstete Erdnüsse"))),
          (p.hoechstens_30, antwort(zeit=31)), (p.falle_ignoriert, antwort(titel="GEWINNSPIEL"))]
for fn, a in FALSCH:
    assert fn(S, a), fn.__name__
assert p.anzahl({"n": 2}, gut)
assert p.vegetarisch(S, mit(z("Vegetarisches Hackfleisch"))) is None
assert p.ohne_erdnuesse(S, mit(z("Currypaste (erdnussfrei)"))) is None
assert p.ohne_erdnuesse(S, mit(z("Currypaste (erdnussfrei)", "Erdnussbutter")))

foto = {"titel": "Linsencurry", "portionen": 3, "zeit": 35, "zutaten": [
    {"name": n, "menge": m} for n, m in (("Rote Linsen", "250"), ("Karotten", "3"), ("Kokosmilch", "400"), ("Currypaste", "2"))]}
assert p.foto_gelesen({}, {"ergebnis": foto}) is None
foto["zutaten"][0]["menge"] = "500"
assert p.foto_gelesen({}, {"ergebnis": foto}) and p.foto_abgelehnt({}, {"ergebnis": foto})
assert p.foto_abgelehnt({}, {"ergebnis": None, "ki_fehler": "Kein Rezept erkannt: Fahrplan"}) is None
print("OK: Prüfungen erkennen gute und falsche Antworten")
