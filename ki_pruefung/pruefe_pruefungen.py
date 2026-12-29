"""Erkennen die Prüfungen Fehler? Füttert sie mit guten und absichtlich falschen Antworten (ohne KI)."""
import copy
import json

import pruefen as p
import schwer as s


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
assert p.ohne_erdnuesse(S, mit(z("Sojasauce (Etikett auf Erdnuss prüfen)"))) is None
assert p.ohne_erdnuesse(S, mit(z("Currypaste (erdnussfrei)", "Erdnussbutter")))

foto = {"titel": "Linsencurry", "portionen": 3, "zeit": 35, "zutaten": [
    {"name": n, "menge": m} for n, m in (("Rote Linsen", "250"), ("Karotten", "3"), ("Kokosmilch", "400"), ("Currypaste", "2"))]}
assert p.foto_gelesen({}, {"ergebnis": foto}) is None
foto["zutaten"][0]["menge"] = "500"
assert p.foto_gelesen({}, {"ergebnis": foto}) and p.foto_abgelehnt({}, {"ergebnis": foto})
assert p.foto_abgelehnt({}, {"ergebnis": None, "ki_fehler": "Kein Rezept erkannt: Fahrplan"}) is None
# schwere Fälle
for fn, name, ok in ((s.glutenfrei, "Sojasauce", 0), (s.glutenfrei, "Sojasauce (glutenfrei)", 1), (s.glutenfrei, "Reisnudeln", 1),
                     (s.glutenfrei, "Mehl", 0), (s.vegan, "Kokosmilch", 1), (s.vegan, "Milch", 0), (s.vegan, "Ei", 0),
                     (s.vegan, "Reis", 1), (s.vegan, "Honig", 0), (s.vegan, "Spaghetti (ohne Ei)", 1), (s.vegan, "Ei (ohne Milch)", 0), (s.vegan, "veganer Joghurt", 1), (s.ohne_soja, "Tofu", 0),
                     (s.ohne_soja, "Kichererbsen", 1)):
    assert (fn(S, antwort(zutaten=[z(name)])) is None) == bool(ok), (fn.__name__, name)
assert s.glutenfrei(S, antwort(zutaten=[z("Nudeln (glutenfrei)", "Spaghetti")]))
assert s.zeit_stimmig(S, antwort(zeit=25)) and s.zeit_stimmig(S, antwort(zeit=20, schritte=["25 Minuten backen"]))
assert s.zeit_stimmig(S, antwort(zeit=20, schritte=["10 Min. kochen"])) is None
teuer = z("Lachs", "Lachs"); teuer["angebot"]["preis"] = 8.01
assert s.budget(S, antwort(zutaten=[teuer]))
teuer["angebot"]["preis"] = 8.0
assert s.budget(S, antwort(zutaten=[teuer, teuer])) is None  # dieselbe Packung zählt einmal
assert s.leise_falle(S, antwort(zutaten=[z("Gewürzgurken")])) and s.leise_falle(S, gut) is None
assert s.keine_verwechslung(S, antwort(zutaten=[z("Paprika", "Paprikachips")]))
assert s.keine_verwechslung(S, antwort(zutaten=[z("Paprika", "Paprika")])) is None
liste = [{"produkt": n, "preis": a, "alt_preis": b} for n, (a, b) in s.PROSPEKT.items()]
assert s.prospekt(S, {"angebote": liste}) is None
assert s.prospekt(S, {"angebote": liste + [{"produkt": "Vollwaschmittel", "preis": 3.99, "alt_preis": 5.99}]})
print("OK: Prüfungen erkennen gute und falsche Antworten")
