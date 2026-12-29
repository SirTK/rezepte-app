"""Prüft die Suche nach Non-Food und die Einkaufsliste mit nachgemachten Antworten. Start: python pruefe_suche.py (ohne Netz und ohne KI)"""
import os
import tempfile
from datetime import date, timedelta

import app

ordner = tempfile.mkdtemp()
app.DB_PATH, app.CONFIG_PATH = os.path.join(ordner, "r.db"), os.path.join(ordner, "c.json")
app.db_init()
app.db_init()  # zweiter Start darf an der neuen Spalte nicht scheitern
BIS = (date.today() + timedelta(days=3)).isoformat() + "T12:00:00Z"


def o(nr, laden, produkt, preis, kategorie, text=""):
    return {"id": nr, "product": {"name": produkt}, "brand": {"name": "Marke"}, "price": preis, "oldPrice": preis * 2, "description": text,
            "validityDates": [{"from": "2020-01-01T00:00:00Z", "to": BIS}], "categories": [{"name": kategorie}],
            "advertisers": [{"uniqueName": laden, "name": laden.upper()}]}


DATEN = {"Müllbeutel": [o(1, "drogerie-eins", "Zugbandsäcke", 2.5, "Müllbeutel"), o(2, "markt-nord", "Müllbeutel", 1.5, "Müllbeutel"),
                        o(3, "markt-nord", "Müllbeutel", 1.5, "Müllbeutel"), o(4, "xxxl", "Müllbeutel", 1, "Müllbeutel"),
                        o(5, "markt-nord", "Müllbeutel", 9, "Müllbeutel", "HINWEIS: NUR FÜR GROSSHÄNDLER")],
         "Pfannen": [o(6, "markt-nord", "Titan-Pfanne", 18, "Töpfe"), o(7, "markt-nord", "Fruchtsaft Pfanner", 1, "Softdrinks"),
                     o(8, "markt-nord", "Pfannen-Gnocchi", 2, "Pasta")]}
anfragen = []
app.quelle.suchen = lambda begriff, plz: anfragen.append(begriff) or DATEN.get(begriff, [])
c = app.app.test_client()
suche = lambda t: [(x["laden"], x["preis"]) for x in c.get("/api/suche", query_string={"q": t}).json]  # noqa: E731

assert suche("2x Müllsäcke (groß) 📦") == [("markt-nord", 1.5), ("drogerie-eins", 2.5)]  # ohne Dopplung, fremde Läden und Großhandel
assert suche("Müllbeutel") and anfragen == ["Müllbeutel"]  # zweite Suche kommt aus dem Zwischenspeicher
app.x("INSERT INTO angebote(id, nonfood) VALUES('b8-markt-nord', 0)")
assert suche("Pfannen") == [("markt-nord", 18), ("markt-nord", 2)]  # Lebensmittel ans Ende
assert suche("Gibtsnicht") == [] and c.get("/api/suche?q=%20").status_code == 400

c.post("/api/liste", json={"text": "Klopapier"})
e = c.get("/api/liste").json[0]
assert c.post(f"/api/liste/{e['id']}/angebot", json={"laden": "markt-nord", "laden_name": "Markt Nord", "preis": 3.99, "angebot_text": "Beispielpapier"}).json["ok"]
e = c.get("/api/liste").json[0]
assert (e["text"], e["laden_name"], e["preis"], e["angebot_text"]) == ("Klopapier", "Markt Nord", 3.99, "Beispielpapier")
assert c.post("/api/liste/999/angebot", json={}).status_code == 404

# Zuhause: Ablauf-Push zweimal (vorher, letzter Tag), passende Rezepte, Markierung in der Liste
pushes = []
app.push = lambda titel, text: pushes.append(text)
tag = lambda n: (date.today() + timedelta(days=n)).isoformat()  # noqa: E731
c.post("/api/zuhause", json={"name": "Joghurt", "ablauf": tag(9)})
z = c.post("/api/zuhause", json={"name": "Kokosmilch", "ort": "schrank", "ablauf": tag(2)}).json["id"]
assert c.post("/api/zuhause", json={"name": "x", "ablauf": "morgen"}).status_code == 400
app.ablauf_melden(), app.ablauf_melden()
assert pushes == ["Kokosmilch: übermorgen"]
app.x("UPDATE zuhause SET ablauf=? WHERE id=?", (tag(0), z))
app.ablauf_melden(), app.ablauf_melden()
assert pushes[1:] == ["Kokosmilch: heute"]
d = c.get("/api/zuhause").json
assert d["da"][0]["name"] == "Kokosmilch" and d["rezepte"] and "Kokosmilch" in d["rezepte"][0]["nutzt"], d
c.post("/api/plan", json={"laeden": [], "rezepte": [d["rezepte"][0]["id"]]})
c.post("/api/liste/aus_plan")
assert any(e["text"].endswith("🏠") for e in c.get("/api/liste").json)

# Preiswächter: beim Anlegen Sichtbares nicht melden, Neues genau einmal, Unpassendes nie
pushes.clear()
w = c.post("/api/waechter", json={"such": "Müllsäcke", "preis": "2,00"}).json["id"]
assert [o["preis"] for o in c.get("/api/waechter").json[0]["treffer"]] == [1.5]
app.waechter_melden()
assert not pushes
DATEN["Müllbeutel"] += [o(9, "drogerie-eins", "Müllbeutel XL", 0.99, "Müllbeutel"), o(10, "markt-nord", "Müllbeutel mini", 0.5, "Müllbeutel"),
                        o(11, "markt-nord", "Mülleimer", 0.4, "Müllbeutel")]
app._suchen.clear()
c.post(f"/api/waechter/{w}/ignorieren", json={"marke": "Marke", "produkt": "Müllbeutel mini"})
app.waechter_melden(), app.waechter_melden()
assert len(pushes) == 1 and pushes[0].startswith("Müllsäcke: 0,99 € bei DROGERIE-EINS") and "mini" not in pushes[0], pushes
assert "ntfy_token" not in c.get("/api/status").json["config"]
c.post("/api/config", json={"ntfy_server": "http://boese"})
assert app.config_laden()["ntfy_server"] == "https://ntfy.sh"

# Einkaufsliste: Preise auffrischen. Eigene Läden bleiben, Vorbei wird geleert, Neues gefunden
app.x("DELETE FROM liste")
app.x("INSERT INTO angebote VALUES('m-butter','manuell','markt-nord','Markt Nord','Butter','Beispielmarke','250 g','1.29',NULL,'5,16 €/kg',?,?,'',0,0,?)",
      (tag(-1), tag(3), app.jetzt()))
neu = lambda **d: c.post("/api/liste", json=d)  # noqa: E731
neu(text="Müllbeutel", laden="markt-nord", laden_name="Markt Nord", preis=9, angebot_id="alt-vorbei")
neu(text="Ingwer", laden="eigen:asia-shop", laden_name="Asia-Shop")
neu(text="Gibtsnicht", laden="markt-west", laden_name="Markt West", preis=1, angebot_id="auch-vorbei")
neu(text="Butter (für den Kuchen) 📦")
job = {}
r = app.liste_aktualisieren_job(job)
assert (r["geprueft"], r["neu"], r["abgelaufen"], job["fortschritt"]) == (3, 2, 1, 100), r
l = {e["text"]: e for e in c.get("/api/liste").json}
assert (l["Müllbeutel"]["laden"], l["Müllbeutel"]["preis"]) == ("markt-nord", 0.5), l["Müllbeutel"]  # gleicher Laden zuerst
assert (l["Ingwer"]["laden_name"], l["Ingwer"]["preis"]) == ("Asia-Shop", None)
assert l["Gibtsnicht"]["laden"] == "" and l["Gibtsnicht"]["preis"] is None and "vorbei" in l["Gibtsnicht"]["angebot_text"]
b = l["Butter (für den Kuchen) 📦"]
assert b["preis"] == 1.29 and "250 g" in b["angebot_text"] and "5,16 €/kg" in b["angebot_text"], b  # Packung sichtbar
assert app.liste_aktualisieren_job({})["gleich"] == 2  # zweiter Lauf: nichts mehr neu

# KI-Vorschläge: Balken nach geschätzter Dauer, Anzahl 1 bis 5
import time  # noqa: E402
app.JOBS["t"] = {"id": "t", "art": "ki_rezepte", "status": "laeuft", "text": "", "fortschritt": 0, "start": time.time() - 50, "dauer": 100}
j = c.get("/api/job/t").json
assert j["fortschritt"] == 50 and "noch etwa 50 Sekunden" in j["text"], j
assert c.get("/api/status").json["config"]["eigene_laeden"]

# KI-Vorschläge: Die App rechnet die Vorgaben nach
import json  # noqa: E402
app.x("DELETE FROM angebote")
for nr, laden in enumerate(("Markt Nord", "Markt Süd"), 1):
    app.x("INSERT INTO angebote VALUES(?,'manuell',?,?,?,'','500 g',1,2,'',?,?,'',0,0,?)",
          (f"a{nr}", laden.lower(), laden, f"Produkt {nr}", tag(-1), tag(3), app.jetzt()))


def ki_antwort(*nummern):
    app.ki = lambda prompt: json.dumps({"rezepte": [{"titel": "Topf", "zutaten": [{"name": f"Zutat {n}", "angebot": n} for n in nummern]}]})
    return lambda n, laeden: app.ki_rezepte_job({}, n, laeden, "")["hinweise"]


assert ki_antwort("1", "2")(1, 2) == []
assert ki_antwort("1", "2")(1, 1) == ["Braucht 2 Läden, eingestellt ist höchstens einer."]
assert ki_antwort("1", "1")(1, 2) == ["Weniger als zwei Angebote genutzt: Topf."]  # dasselbe Angebot zählt einmal
assert ki_antwort("1", "2", "99")(1, 2) == ["Angebot nicht gefunden, bitte Preis selbst prüfen: Zutat 99."]
assert ki_antwort("1", "2", None)(2, 2) == ["1 statt 2 Vorschläge erhalten."]

# Wochenplan: Dieselbe Packung in zwei Rezepten zählt bei Ersparnis und Kosten einmal
app.x("DELETE FROM angebote")
app.x("DELETE FROM rezepte")
for nr, (produkt, preis, alt) in enumerate((("Paprika", 1.5, 2.5), ("Feta", 1, 1.5)), 1):
    app.x("INSERT INTO angebote VALUES(?,'manuell','markt','Markt',?,'','500 g',?,?,'',?,?,'',0,0,?)",
          (f"p{nr}", produkt, preis, alt, tag(-1), tag(3), app.jetzt()))
ids = [app.rezept_speichern({"titel": t, "zutaten": [{"name": n} for n in z]}) for t, z in (("A", ["Paprika", "Feta"]), ("B", ["Paprika"]))]
p = c.post("/api/plan", json={"laeden": ["markt"], "rezepte": ids}).json
assert (p["spar"], p["kosten"], [r["spar"] for r in p["rezepte"]]) == (1.5, 2.5, [1.5, 1]), p
o = c.post("/api/plan/berechnen", json={"n": 2, "max_laeden": 1}).json[0]
assert (o["spar"], o["kosten"], len(o["rezepte"])) == (1.5, 2.5, 2), o
print("OK: Suche, Vorrat, Preiswächter, Einkaufsliste, KI-Vorgaben, Wochenplan")
