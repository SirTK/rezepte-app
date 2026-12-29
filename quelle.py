# -*- coding: utf-8 -*-
"""Angebotsquelle mit erfundenen Beispielen.

Läden, Marken und Preise sind ausgedacht. Wer echte Angebote anbinden will, ersetzt suchen()
durch eine Quelle, deren Nutzungsbedingungen das erlauben, und liefert Treffer im selben Format.
"""
import datetime as dt
import re

LAEDEN = {"markt-nord": "Markt Nord", "markt-sued": "Markt Süd", "markt-west": "Markt West", "drogerie-eins": "Drogerie Eins"}

# Laden | Produkt | Packung | Preis | alter Preis (leer = keiner)
BEISPIELE = """
markt-nord | Hähnchenbrustfilet | je 600-g-Packung | 4.99 | 7.49
markt-nord | Spaghetti | je 500-g-Packung | 0.79 | 1.29
markt-nord | Passierte Tomaten | je 500-g-Packung | 0.59 | 0.89
markt-nord | Paprika Mix | je 500-g-Packung | 1.49 | 2.29
markt-nord | Schlagsahne | je 200-g-Becher | 0.69 | 0.99
markt-nord | Feta | je 200-g-Packung | 1.39 | 1.99
markt-nord | Kartoffeln | je 2-kg-Netz | 1.99 | 2.99
markt-nord | Haferflocken | je 500-g-Packung | 0.65 | 0.95
markt-sued | Rinderhackfleisch | je 500-g-Packung | 3.79 | 5.49
markt-sued | Mozzarella | je 125-g-Packung | 0.75 | 1.15
markt-sued | Basmatireis | je 1-kg-Packung | 1.99 | 3.29
markt-sued | Kokosmilch | je 400-ml-Dose | 0.99 | 1.69
markt-sued | Brokkoli | je 500 g | 0.99 | 1.79
markt-sued | Gnocchi | je 500-g-Packung | 0.89 | 1.49
markt-sued | Eier | 10 Stück | 1.99 | 2.49
markt-west | Lachsfilet | je 250-g-Packung | 3.99 | 5.99
markt-west | Rote Linsen | je 500-g-Packung | 1.29 | 1.99
markt-west | Champignons | je 400-g-Schale | 1.29 | 1.99
markt-west | Zucchini | je kg | 1.49 | 2.49
markt-west | Tofu | je 200-g-Packung | 1.19 | 1.79
markt-west | Kichererbsen | je 400-g-Dose | 0.59 | 0.99
markt-west | Butter | je 250-g-Packung | 1.49 | 2.19
drogerie-eins | Müllbeutel | 20 Stück | 1.25 | 1.95
drogerie-eins | Toilettenpapier | 8 Rollen | 2.95 | 3.95
drogerie-eins | Waschmittel | 20 Wäschen | 3.95 | 5.45
"""


def _treffer():
    von = dt.date.today() - dt.timedelta(days=1)
    bis = von + dt.timedelta(days=7)
    for nr, zeile in enumerate(BEISPIELE.strip().splitlines(), 1):
        laden, produkt, packung, preis, alt = (t.strip() for t in zeile.split("|"))
        yield {"id": nr, "product": {"name": produkt}, "brand": {"name": ""}, "description": packung,
               "price": float(preis), "oldPrice": float(alt) if alt else None, "categories": [],
               "validityDates": [{"from": von.isoformat(), "to": bis.isoformat()}],
               "advertisers": [{"uniqueName": laden, "name": LAEDEN[laden]}]}


def suchen(begriff, plz):  # noqa: ARG001 – eine echte Quelle würde nach der PLZ filtern
    """Treffer, in deren Produktnamen jedes Wort des Suchbegriffs vorkommt."""
    worte = re.findall(r"\w+", begriff.lower())
    return [t for t in _treffer() if worte and all(w in t["product"]["name"].lower() for w in worte)]
