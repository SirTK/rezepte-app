"""Zeichnet die beiden Testbilder (erfundener Inhalt, braucht pillow). Start: python ki_pruefung/fotos_zeichnen.py"""
import os

from PIL import Image, ImageDraw, ImageFont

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
