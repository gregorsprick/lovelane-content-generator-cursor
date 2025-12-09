# Marker-Based Content Insertion - Anleitung

## Übersicht

Das System unterstützt jetzt **Marker-basierte Einfügung** von neuem Content. Das bedeutet, Sie können genau steuern, wo neuer Content in Ihren Google Sheets eingefügt wird.

## Wie funktioniert es?

### 1. Marker setzen

Öffnen Sie Ihr Google Sheet und gehen Sie zum gewünschten Sheet Tab (z.B. `csv_Talk`, `csv_LoveFact`, etc.).

**Setzen Sie den Marker:**
- Gehen Sie zur Zeile, wo Sie neuen Content einfügen möchten
- Schreiben Sie in **Spalte A** (erste Spalte) den Text: **`INSERT_HERE`**
- Das war's!

### 2. Content generieren und hochladen

Generieren und laden Sie Content wie gewohnt hoch:

```bash
python cli.py generate-set
python cli.py upload-set --yes data/staging/content_set_XXXXX_approved.json
```

### 3. Was passiert beim Upload?

Das System:
1. Sucht nach dem Marker `INSERT_HERE` in Spalte A
2. Fügt neuen Content genau an dieser Position ein
3. Der Marker wird durch den neuen Content ersetzt
4. Wenn **kein Marker** gefunden wird, wird Content wie bisher **am Ende** angehängt

## Beispiel

### Vorher:
```
Zeile 100: [Bestehender Content]
Zeile 101: [Bestehender Content]
Zeile 102: [Leer]
Zeile 103: INSERT_HERE    <-- Ihr Marker
Zeile 104: [Alter Content, der erhalten bleibt]
```

### Nach Upload (2 neue Items):
```
Zeile 100: [Bestehender Content]
Zeile 101: [Bestehender Content]
Zeile 102: [Leer]
Zeile 103: [Neuer Content 1]    <-- Eingefügt an Marker-Position
Zeile 104: [Neuer Content 2]    <-- Nächstes Item
Zeile 105: [Alter Content, der erhalten bleibt]    <-- Nach unten verschoben
```

## Wichtige Hinweise

### Vorteile:
- **Präzise Kontrolle**: Bestimmen Sie genau, wo Content eingefügt wird
- **Flexibel**: Jeder Sheet Tab kann einen eigenen Marker haben
- **Optional**: Wenn kein Marker gesetzt ist, funktioniert alles wie bisher
- **Einfach**: Nur ein Wort in Spalte A schreiben

### Zu beachten:
- Der Marker muss **exakt** `INSERT_HERE` heißen (Groß-/Kleinschreibung beachten)
- Der Marker muss in **Spalte A** stehen (erste Spalte "Use for csv export")
- Der Marker wird beim Einfügen **überschrieben**
- Für mehrere Uploads an derselben Stelle: Marker nach jedem Upload neu setzen

## Marker deaktivieren

Wenn Sie die Marker-Funktion temporär deaktivieren möchten:

```python
# In Ihrem Code:
client.append_rows(content_type, rows, use_marker=False)
```

Oder ändern Sie `SHEET_INSERT_MARKER` in `config/settings.py`.

## Marker in allen Sheets setzen

Sie können in jedem Sheet einen Marker setzen:
- `csv_Talk` → Marker bei Zeile X
- `csv_LoveFact` → Marker bei Zeile Y
- `csv_Challenges` → Marker bei Zeile Z
- `csv_Quiz` → Marker bei Zeile W
- `csv_CardDeck` → Marker bei Zeile V

Jeder Marker funktioniert unabhängig!

## Test

Ein Test-Script ist verfügbar:
```bash
python3 test_marker_insertion.py
```

Dieses Script:
1. Setzt einen Marker im csv_Talk Sheet
2. Lädt Test-Content hoch
3. Verifiziert, dass Content an der richtigen Position eingefügt wurde

---

**Tipp:** Markieren Sie die Marker-Zeile mit einer auffälligen Hintergrundfarbe (z.B. Gelb oder Grün), damit Sie sie leicht wiederfinden!
