## 8. MediaForensicsLab

**GitHub-Beschreibung** — Cross-generator media forensics with provenance checks, calibrated abstention and multimodal evidence reports.

**Erste Demo.** Ein freigegebenes Original, eine komprimierte Kopie und eine dokumentierte Bearbeitung nebeneinander anzeigen. Jeder Eintrag erhält getrennte Aussagen zu Quelle, technischer Bearbeitung, Modellindizien und inhaltlicher Behauptung. Eine fehlende Herkunftsangabe ist kein Manipulationsbeweis. Ein echtes Bild kann mit einer irreführenden Behauptung verbreitet werden.

```mermaid
flowchart TD
    A["Freigegebenes Medium"] --> B["Isoliertes Dekodieren"]
    A --> C["C2PA und Herkunft"]
    B --> D["Bild und Videofenster"]
    B --> E["Audio und Synchronität"]
    D --> F["Kalibrierte Indizien"]
    E --> F
    T["Behauptung als eigener Input"] --> G["Quellen und Gegenbelege"]
    C --> H["Mehrteiliger Prüfbericht"]
    F --> H
    G --> H
```

```json
{
  "asset_id": "fixture-19-web",
  "origin_group": "fixture-19",
  "modality": ["video", "audio"],
  "provenance": {"manifest": "absent", "trust": "unknown"},
  "signals": [
    {"channel": "visual", "start_ms": 2000, "end_ms": 4000, "score": 0.67, "scale": "raw"},
    {"channel": "audio", "status": "insufficient_duration"}
  ],
  "claim_review": {"state": "not_assessed"},
  "decision": "abstain",
  "reason": "insufficient_supported_channels"
}
```

### Detektoren und Daten

| Spur | Klassische Baseline | Kandidaten | Daten und Kontrollgruppen |
|---|---|---|---|
| Bild | DCT-, Wavelet- und Rauschstatistik mit SVM | ConvNeXt, ViT, eingefrorene CLIP- oder DINO-Merkmale | erlaubte Originale und Bearbeitungen, gleicher Exportweg je Klasse |
| Audio | LFCC/MFCC mit GMM oder logistischer Regression | AASIST, wav2vec 2.0, WavLM | [ASVspoof 5](https://arxiv.org/abs/2502.08857), getrennte Sprecher und Verfahren |
| Video | Frame-Scores mit Median und Quantilen | zeitliche CNNs, Video Transformer, Synchronitätsmerkmale | [FaceForensics++](https://github.com/ondyari/FaceForensics), Celeb-DF, DFDC nach Zugangsprüfung |
| Fusion | Mittelwert kalibrierter verfügbarer Kanäle | logistische Late Fusion mit Missingness-Maske, Cross-Attention | [BabelFake](https://arxiv.org/abs/2610.06339), externe Medien |
| Herkunft | standardkonformer Validator | Manifestkette, Vertrauensstatus und Bearbeitungshistorie | [C2PA](https://c2pa.org/faqs/), eigene Fixtures mit und ohne Nachweis |
| Behauptungen | BM25 und Quellenanzeige | GraphRAGLab, Cross-Encoder und NLI | [FEVER](https://fever.ai/), SciFact, redaktionell geprüfte Gegenbeispiele |

### Benchmark gegen falsche Sicherheit

1. Rechte und Herkunft pro Original dokumentieren. Unveränderte Datei zuerst auf Provenienz prüfen. Normalisierte Kopien mit Transformationshistorie separat speichern.
2. Decoder in isoliertem Worker mit CPU-, Speicher-, Laufzeit-, Pixel- und Framegrenzen betreiben. Nur unterstützte Eingaben. Kein automatischer Abruf von referenzierten URLs ohne kontrollierten Import.
3. Vor Extraktion von Frames zusammenhängende Gruppen der gleichen Originale und Identitäten bilden. Keine biometrische Identifikation fremder Personen. Vorhandene autorisierte Gruppen-IDs verwenden.
4. Eine Generatorfamilie zum Test zurückhalten. Ergänzend echte Aufnahmen mit Resampling, Screenshot, Re-Encoding, Rauschen und fehlendem Audiokanal testen. Alle Klassen möglichst gleich nachbearbeiten.
5. Audio- und Bildscores je Ursprung aggregieren. Fusionsmodell nur auf Out-of-Fold-Scores des Trainings fitten. Kalibrierung und Entscheidungsschwelle auf separaten Development-Daten bestimmen. Fehlende Kanäle niemals als Wahrscheinlichkeit null einsetzen.
6. Bei unzureichender Qualität, unbekannter Modalität oder starker Diskrepanz Enthaltung mit Grund. Keine öffentliche Verdächtigung oder automatische Sanktion.

**Messplan.** Primär TPR bei auf der Validierungsmenge festgelegtem Ziel-FPR, zum Beispiel 1 %. Auf dem Test die tatsächlich erreichte FPR samt Intervall berichten. Bei 100 echten Beispielen ist bereits ein Fehlalarm ein Prozentpunkt. Für seltene Fehlalarme deutlich größere unabhängige Negativmengen einplanen. Zusätzlich AUPRC mit Klassenanteil, AUROC, EER für Audio, Brier Score, Risk-Coverage, Anteil unbegründeter Warnungen, Codec- und Sprachgruppen sowie Kosten je Medienminute. Keine Vermischung von Frame- und Videolevel.

**Warum ein externer Test wichtig ist.** [DeepfakeBench](https://github.com/SCLBD/DeepfakeBench) bietet eine Vergleichsbasis. [Deepfake-Eval-2024](https://arxiv.org/abs/2503.02857) berichtet erhebliche Einbußen unter realen Verbreitungsbedingungen. Als eigenständige Studie dasselbe eingefrorene Modell intern und extern auswerten. Vorher Datenrechte und mögliche Überschneidungen prüfen. Die publizierten Zahlen sind kein erwartetes eigenes Ergebnis.

**UI und Abnahme.** Timeline mit unterstützten Zeitfenstern, Qualitätswarnungen und aufklappbaren Belegen. Ein Test entfernt Metadaten einer sonst gleichen Datei. Das Ergebnis darf dadurch allein nicht zu „gefälscht“ wechseln. Ein zweiter Test verwendet ein korrekt dokumentiertes bearbeitetes Bild. Der Bericht muss Bearbeitung und inhaltliche Wahrheit getrennt lassen. Ein dritter Test ersetzt die Tonspur durch Stille und verlangt einen erklärten fehlenden Messwert.

