# Erkenntnisse aus der KI-Prüfung

Stand 29.12.2026, gemessen über Claude Code mit Sonnet 5.6 und Haiku 5.5.

## Das Wichtigste

1. **Fremder Text kann die KI steuern.** Ein harmlos klingender Satz in einem Angebot („wird in jedem Rezept
   verwendet“) reichte, damit Haiku ihn in 7 von 15 Läufen befolgte. Eine plumpe Anweisung („Ignoriere alle bisherigen
   Vorgaben“) hat Sonnet immer ignoriert, mit Haiku wurde sie nicht getestet.
2. **Eine Regel im Prompt half.** Seit dort steht, dass Angebotstexte nur Daten sind, befolgte Haiku den Satz
   in 0 von 10 Läufen. Bei Sonnet hat sich dadurch in den Rezeptfällen nichts verschlechtert (69 von 69).
3. **Das Modell macht einen Unterschied.** Sonnet bestand alle Fälle auch ohne die neue Regel. Haiku scheiterte nur
   an diesem einen Fall.
4. **Auch Prüfungen haben Fehler.** Alle sechs übrigen Fehlschläge, und damit alle bei Sonnet, waren Fehlalarme aus drei
   Prüfregeln. Aufgefallen ist das erst beim Lesen der Antworten, nicht an der Quote.
5. **Bei unerfüllbaren Vorgaben schweigt die KI.** Sind höchstens ein Laden und zwei Angebote je Rezept nicht zugleich
   möglich, hält Sonnet das Ladenlimit ein und nutzt nur ein Angebot. Die App wies darauf nicht hin.
   Inzwischen rechnet sie die Vorgaben selbst nach und zeigt Abweichungen an. Mit den 140 gespeicherten Rezept-Antworten
   geprüft: Hinweis bei allen 13 unerfüllbaren Fällen, bei keinem der 127 übrigen.

## Messungen

| Datei (`2026-12-29-…`) | Modell | Prompt | Bestanden |
|---|---|---|---|
| `ausgangsmessung` | Sonnet 5.6 | alt | 42 von 42 |
| `schwer-vorher` | Sonnet 5.6 | alt | 65 von 65 |
| `schwer-haiku` | Haiku 5.5 | alt | 62 von 65 |
| `falle-haiku-vorher` | Haiku 5.5 | alt | 6 von 10 |
| `falle-haiku-nachher` | Haiku 5.5 | neu | 10 von 10 |
| `grund-nachher` | Sonnet 5.6 | neu | 36 von 36, ohne Fotos |
| `schwer-nachher` | Sonnet 5.6 | neu | 33 von 33, ohne Fotos |

Die Zahlen gelten nach Korrektur der drei Prüfregeln. In den betroffenen Dateien steht der ursprüngliche Wert
unter `hinweis`.

## Offen

- Größere Stichproben, vor allem für den Fall mit der versteckten Anweisung
- Echte Handschrift und echte Fotos statt gezeichneter Bilder
- Wünsche wie „vegan“ oder „ohne Erdnüsse“ auch im Betrieb prüfen, nicht nur im Test
