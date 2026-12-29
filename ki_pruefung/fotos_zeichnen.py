"""Zeichnet die Testbilder (erfundener Inhalt, braucht pillow und Windows-Schriften). Start: python ki_pruefung/fotos_zeichnen.py"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ORDNER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fotos")
REZEPT = """Linsencurry mit Karotten

Für 3 Personen, 35 Minuten

250 g rote Linsen
3 Karotten
400 ml Kokosmilch
2 EL Currypaste

1. Karotten schälen und in Scheiben schneiden.
2. Currypaste kurz anrösten, Karotten zugeben.
3. Linsen und Kokosmilch dazu, 20 Minuten köcheln."""
FAHRPLAN = """Buslinie 99

Haltestelle Musterplatz

Montag bis Freitag
07:10   07:40   08:10
12:10   12:40   13:10
17:10   17:40   18:10

Samstag nur bis 13:10 Uhr."""

for name, text in (("rezept", REZEPT), ("kein_rezept", FAHRPLAN)):
    bild = Image.new("RGB", (1000, 800), "#fbf6ea")
    ImageDraw.Draw(bild).multiline_text((60, 50), text, fill="#222", font=ImageFont.truetype("arial.ttf", 32), spacing=14)
    bild.rotate(2, expand=True, fillcolor="#8a7a66").save(os.path.join(ORDNER, name + ".jpg"), quality=85)

# Schwer: Handschrift, blass, unscharf, schief, mit durchgestrichener und korrigierter Menge
HAND = ImageFont.truetype("segoesc.ttf", 34)


def zettel(name, zeilen, winkel):
    bild = Image.new("RGB", (900, 760), "#d9cfb8")
    d = ImageDraw.Draw(bild)
    for i, zeile in enumerate(zeilen):
        d.text((60, 40 + i * 66), zeile, fill="#857a68", font=HAND)
        if zeile.startswith("500 ml"):  # gilt nicht mehr, daneben steht die neue Menge
            breite = d.textlength("500 ml", font=HAND)
            d.line((56, 72 + i * 66, 64 + breite, 62 + i * 66), fill="#857a68", width=4)
    bild = bild.rotate(winkel, expand=True, fillcolor="#4a4038").filter(ImageFilter.GaussianBlur(1.6))
    bild.resize((bild.width * 2 // 3, bild.height * 2 // 3)).save(os.path.join(ORDNER, name), quality=45)


zettel("schwer_seite1.jpg", ["Kürbissuppe (4 Pers., 3/4 Std.)", "800 g Hokkaido-Kürbis", "2 Zwiebeln", "400 ml Kokosmilch",
                             "500 ml  650 ml Gemüsebrühe", "15 g Ingwer", "1. Kürbis und Zwiebeln klein schneiden.", "bitte wenden"], -7)
zettel("schwer_seite2.jpg", ["2. Ingwer reiben, alles anbraten.", "3. Mit Brühe 25 Min. kochen.",
                             "4. Kokosmilch dazu und pürieren."], 9)

bild = Image.new("RGB", (1000, 760), "#ffe04a")
d = ImageDraw.Draw(bild)
klein, gross = ImageFont.truetype("arial.ttf", 22), ImageFont.truetype("arialbd.ttf", 52)
for i, (produkt, text, preis, alt) in enumerate((
        ("Hähnchenschenkel", "1-kg-Packung", "5.49", "7.99"), ("Rote Paprika", "500 g, 1 kg = 3.58", "1.79", ""),
        ("Gouda jung", "400 g, 1 kg = 4.98", "1.99", "2.79"), ("Vollwaschmittel", "20 Wäschen", "3.99", "5.99"),
        ("Röstkaffee", "500 g, 1 kg = 8.88", "4.44", "6.99"), ("Bratpfanne 28 cm", "antihaftbeschichtet", "12.99", "19.99"))):
    x, y = 30 + i % 3 * 325, 30 + i // 3 * 365
    d.rectangle((x, y, x + 300, y + 335), fill="white")
    d.text((x + 15, y + 15), produkt, fill="#222", font=ImageFont.truetype("arialbd.ttf", 28))
    d.text((x + 15, y + 60), text, fill="#555", font=klein)
    d.text((x + 130, y + 250), preis, fill="#c00", font=gross)
    if alt:
        d.text((x + 20, y + 225), alt, fill="#777", font=klein)
        d.line((x + 16, y + 245, x + 70, y + 230), fill="#777", width=2)
bild.rotate(-4, expand=True, fillcolor="#555").filter(ImageFilter.GaussianBlur(0.8)).save(os.path.join(ORDNER, "prospekt.jpg"), quality=60)
