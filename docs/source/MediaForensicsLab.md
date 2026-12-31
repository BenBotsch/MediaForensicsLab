# MediaForensicsLab · Forschungs- und Implementierungsleitfaden

**Welche Detektoren halten ihre Fehlalarmrate auf unbekannten Quellen und Generatoren?**

GitHub-Portfolio von Ben Botsch · Stand 31. Dezember 2026 · Technischer Entwurf für ein eigenständiges Repository

Die Python-Beispiele in Lesereihenfolge in eine gemeinsame Datei `demo.py` übernehmen und mit `python demo.py` unter Python 3.12 ausführen. Die Assertions prüfen kleine konstruierte Fälle. Die vollständige Anwendung und die wissenschaftlichen Vergleiche sind geplant. Messwerte in Rechenbeispielen sind keine Projektergebnisse. Quellen und Paper sind bei den jeweiligen Methoden verlinkt.

1. [Ziel und Fachverfahren](#1-ziel-und-fachverfahren)
2. [Vertiefung und Referenztests](#2-vertiefung-und-referenztests)
3. [Architektur und Module](#3-architektur-und-module)
4. [Datenverträge und API](#4-datenverträge-und-api)
5. [Benchmark und Aktualisierung](#5-benchmark-und-aktualisierung)
6. [Betrieb und Sicherheit](#6-betrieb-und-sicherheit)
7. [Umsetzungsplan und Abnahme](#7-umsetzungsplan-und-abnahme)

## 1. Ziel und Fachverfahren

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

## 2. Vertiefung und Referenztests

### Studie zur Übertragbarkeit

[Deepfake Detection that Generalizes Across Benchmarks](https://arxiv.org/abs/2508.06248) beschreibt eine Evaluation über 13 Benchmarks. [Lightweight Audio Deepfake Detection](https://arxiv.org/abs/2612.41698) untersucht den Transfer kleiner Audiodetektoren. Die beiden Arbeiten motivieren einen Test, der die Herkunft des Datensatzes und die Erzeugungsmethode getrennt variiert. Modellgröße ist dabei eine zu messende Kostenkomponente.

```mermaid
flowchart TD
    O["Original mit Rechtevermerk"] --> G["Ursprungsgruppe bilden"]
    G --> A["Originalfassung"]
    G --> B["Zulässige Bearbeitung"]
    A --> C["Einheitlicher Exportweg"]
    B --> C
    C --> D["Fenster mit Zeitbezug"]
    D --> E["Aggregation pro Medium"]
    E --> F["Fehlerrate je Quelle und Generator"]
```

| Objekt | Felder | Invariante |
|---|---|---|
| Asset | sha256, source, rights_ref, parent_ids, origin_cluster, duration_ms | alle Ableitungen bleiben in derselben Partition |
| Window | asset_id, channel, start_ms, end_ms, sample_rate, decode_revision | Grenzen innerhalb der dekodierten Länge, halboffen |
| Signal | window_id, detector_rev, raw_score, quality, abstention_reason | nicht auswertbar ist ein eigener Zustand |
| Calibration | channel_set, dev_split, calibrator_digest, frozen_threshold | keine Anpassung auf Testquellen |
| ProvenanceCheck | manifest_state, validation, trust_policy, validator_version | fehlend, ungültig und nicht vertrauenswürdig getrennt |
| Report | supported_channels, timestamps, decision, claim_review, reviewer | keine automatische Aussage über Identität oder Absicht |

### Fehlerursachen isolieren

| Experiment | Geändert | Konstant | Erkenntnis |
|---|---|---|---|
| M0 | Metadaten allein | gleicher Split | Erkennt eine triviale Baseline nur den Exportweg? |
| M1 | bekannte vs. unbekannte Generatoren | Quellpopulation soweit möglich | Wie stark ist der Generatorwechsel? |
| M2 | externe Quelle | bekannte Methode, gleiche Bearbeitung | Welche Rolle spielt die Aufnahmeumgebung? |
| M3 | Kompression auf beiden Klassen | identisches Originalpaar | Wie verschiebt sich der Score? |
| M4 | fehlender Ton, Stille oder zu kurze Sequenz | unveränderte Bildspur | Wird der Kanal korrekt ausgeschlossen? |
| M5 | kalibrierte Fusion vs. stärkster Einzelkanal | gleiche auswertbare Medien | Liefert Fusion Mehrwert bei gleichem Fehlalarmbudget? |

Wenn Generator und Quelle nicht unabhängig vorkommen, sind die Effekte nicht identifizierbar. Fehlende Zellen im Bericht zeigen. Bei M5 sowohl die gemeinsame Teilmenge als auch die End-to-End-Abdeckung über alle angeforderten Medien angeben.

### Von Rohwerten zum Betriebspunkt

Bei verfügbaren, separat kalibrierten Kanälen $m$ mit Gewicht $w_m\geq0$, Indikator $a_m$ und Score $s_m$ dient die gewichtete Fusion als Baseline.

$$
s=\frac{\sum_m a_mw_ms_m}{\sum_m a_mw_m},\qquad TPR=\frac{TP}{TP+FN},\qquad FPR=\frac{FP}{FP+TN}.
$$

Nur vorher unterstützte Kanalmuster zulassen. Ein fusionierter Wert ist ohne weitere Prüfung keine kalibrierte Wahrscheinlichkeit. Verbleibende Modalitäten können andere Schwellen benötigen. Bei Nenner null Enthaltung. Die Schwelle auf Development-Daten als niedrigste zulässige Schwelle innerhalb des Fehlalarmbudgets wählen. Bei Bindungen feste Vergleichsregel verwenden.

**Beispiel zur Grundrate.** Bei 10.000 Medien, davon 100 manipuliert, 90 % TPR und 1 % FPR entstehen 90 korrekte und 99 falsche Warnungen. Nur rund 47,6 % der Warnungen wären in diesem konstruierten Beispiel Treffer. Deshalb zusätzlich Precision und angenommene Prävalenz zeigen.

```python
from math import isfinite, nextafter, inf

def fit_threshold(negative_dev, budget):
    xs = list(negative_dev)
    if not xs or not 0 <= budget < 1 or not all(isfinite(x) and 0 <= x <= 1 for x in xs):
        raise ValueError("invalid calibration")
    allowed = int(len(xs) * budget)
    pivot = sorted(xs, reverse=True)[allowed]
    return nextafter(pivot, inf)

def report(labels, scores, threshold):
    if not labels or len(labels) != len(scores) or set(labels) != {0, 1}:
        raise ValueError("need both classes and paired rows")
    if not isfinite(threshold) or not all(isfinite(x) and 0 <= x <= 1 for x in scores):
        raise ValueError("invalid score")
    def rate(c):
        hits = [s >= threshold for y, s in zip(labels, scores) if y == c]
        return sum(hits) / len(hits)
    return {"fpr": rate(0), "tpr": rate(1)}

tau = fit_threshold([0.2, 0.3, 0.3, 0.9], 0.25)
assert report([0, 0, 1, 1], [0.2, 0.4, 0.8, 0.3], tau) == {"fpr": 0.5, "tpr": 0.5}
```

Der Test zeigt bewusst eine höhere Fehlalarmrate auf neuen Daten. Die Funktion verarbeitet ausschließlich auswertbare Medien mit vollständigen Labels. Abgelehnte und technisch fehlgeschlagene Dateien zusätzlich im Gesamtreport zählen. Schwelle mit voller Genauigkeit speichern. Abrundung des Grenzwerts kann bei identischen Scores das Ergebnis ändern.

**Grenze des Produkts.** Für eine öffentliche Demo nur eigene oder ausdrücklich autorisierte Beispiele bereitstellen. Keine neuen personenbezogenen Deepfakes als Testmaterial erzeugen. Das System zeigt Hinweise zu einem konkreten Artefakt. Eine fehlende oder ungültige Inhaltsbescheinigung kann auch durch eine Plattformtransformation entstehen.

## 3. Architektur und Module

### Grenzen des Repositories

RemoteSensingVQA motiviert eine Kontrolle ohne Bildinhalt, GraphRAGLab die separate Prüfung von Textbehauptungen. Keine Medien in zentrale Telemetrie übertragen. Die Anwendung startet als modularer Monolith. Die Domäne bleibt unabhängig von UI, Datenbanken, Modellanbietern und Netzwerk. ResearchKit ist das im Portfolio vorgeschlagene gemeinsame Repository. Die Namen der Pakete und Schnittstellen sind Planungsentscheidungen.

```mermaid
flowchart TD
    UI["React oder CLI"] --> UC["Anwendungsfälle"]
    UC --> DOM["MediaForensicsLab Fachlogik"]
    UC --> PORT["Fachliche Ports"]
    IMP["Adapter und Strategien"] --> PORT
    BOOT["Composition Root"] --> IMP
    BOOT --> UC
    UC --> RK["ResearchKit Verträge"]
    RUN["Benchmark Runner"] --> UC
    RUN --> SC["Separater Scorer mit Referenzen"]
```

Die Pfeile zeigen Abhängigkeiten. Konkrete Adapter implementieren die Ports. Der Runner übergibt dem Scorer erst nach dem Abschluss unveränderliche Vorhersagen. Der Modellprozess erhält keinen Zugriff auf die versteckten Referenzen.

```text
MediaForensicsLab/
  apps/{cli/,api/,web/}
  src/mediaforensicslab/
    domain/{asset/,signal_window/,provenance/,fusion/}
    application/{run_case.py,compare.py,export_report.py}
    ports/
    adapters/{ffmpeg/,c2pa_sdk/,audio_encoder/,vision_encoder/}
    bootstrap/
  protocols/forensics.transfer/v1/{protocol.yaml,metrics.yaml,splits.json}
  data/{manifests/,fixtures/}
  research/{papers/,hypotheses/,ablations/,findings/}
  tests/{unit/,contracts/,integration/,regression/,e2e/}
  reports/{figures/,tables/,limitations.md}
  docs/{architecture/,adr/,examples/,backlog/}
  .github/workflows/{ci.yml,benchmark.yml,release.yml}
  pyproject.toml · uv.lock · README.md · AGENTS.md
  MODEL_CARD.md · DATA_CARD.md · CITATION.cff · SECURITY.md · LICENSE
```

| Fachmodul | Schnittstelle | Erster Vertragstest |
|---|---|---|
| `asset` | `Decoder.windows` | Fehlerhafte Datei isolieren |
| `signal_window` | `Detector.score` | Keine Zeitspanne außerhalb der Quelle |
| `provenance` | `ProvenancePort.verify` | Fehlendes Manifest ergibt unbekannten Status |
| `fusion` | `Fusion.combine` | Kanal ohne Daten erhält keinen Nullscore |

**UI.** Eine Medienzeitleiste verknüpft Audio- und Bildfenster. Herkunft, Modellindizien und inhaltliche Belegbarkeit erhalten getrennte Ansichten.

**ResearchKit.** Zuerst `bb-research-contracts`, `bb-research-bench` und `bb-research-testkit` als schmale Pakete. Optionale Bausteine für dieses Projekt sind artifacts, evidence, uncertainty. Eigene Lockdatei im Fachrepo, veröffentlichte Wheels statt relativer Pfade. Gemeinsame Schnittstellen als Protocols mit typisierten Eingaben und Ergebnissen. Eine neue Strategie bekommt einen freigegebenen [Entry Point](https://packaging.python.org/en/latest/specifications/entry-points/), eine unveränderliche ID, eine Version und einen Vertragstest. Keine Imports aus beliebigem Nutzertext. Änderungen vor Freigabe mit einem Mini-Lauf in jedem betroffenen Consumer testen. Der gemeinsame [uv-Workspace](https://docs.astral.sh/uv/concepts/workspaces/) bleibt auf die zentralen Pakete beschränkt.

### Design Patterns als konkrete Entscheidungen

| Problem | Muster | Umsetzung und Abnahmetest |
|---|---|---|
| Modell oder Datenbank wechseln | Ports & Adapters, Dependency Inversion | Domäne importiert keine Anbieter-SDKs. Derselbe Test läuft mit Fake und echtem Adapter |
| Algorithmen vergleichen | Strategy | Konfiguration wählt registrierte Strategie, gleiche Eingaben für alle |
| Objekte zusammensetzen | Composition Root und Factory | Nur `bootstrap/` erzeugt konkrete Clients. Keine global editierbare Registry |
| Teure Schritte wiederholen | Pipeline mit unveränderlichen Zwischenprodukten | Nach Parserwechsel werden nur abhängige Indizes und Ausgaben neu berechnet |
| Fachliche Fallzustände | State Machine | Ungültiger Übergang von Entwurf zu Veröffentlichung schlägt fehl |
| Lange Jobs | Command und idempotente Verarbeitung | Doppelte Jobzustellung erzeugt genau eine gültige Publikation |
| Seiteneffekte bei DB-Schreibvorgängen | Transactional Outbox bei asynchronem Betrieb | Status und Ereignis in gleicher Transaktion, Consumer dedupliziert |
| Externe Formate ändern sich | Anti-Corruption Layer | FHIR, DICOM, Gesetzes-XML und Simulatorformate an der Grenze übersetzen |
| Metriken und Limits | Decorator | Zeit und Speicher messen, ohne Modellcode zu ändern |
| Neue Algorithmen erproben | Shadow Mode und Feature Flag | Kandidat schreibt eigenen Ergebnissatz, keine Auswirkung auf Referenzentscheidungen |

Für lokale Experimente reicht ein Prozess mit CLI. Erst GPU-Auslastung, fehleranfällige Decoder oder besondere Datenrechte rechtfertigen getrennte Worker. Bei nicht vertrauenswürdigen Medien ist Prozessisolation von Beginn an einzuplanen.

## 4. Datenverträge und API

### Gemeinsames Datenmodell

```mermaid
erDiagram
    DATASET ||--o{ SPLIT : defines
    SPLIT ||--o{ RUN : supplies
    PROTOCOL ||--o{ RUN : governs
    COMPONENT ||--o{ RUN : implements
    RUN ||--o{ PREDICTION : produces
    RUN ||--o{ ARTIFACT : writes
    PREDICTION ||--o{ EVIDENCE : cites
    RUN ||--o{ SCORE : measures
    SCORE }o--|| METRIC : uses
    RUN ||--o{ REVIEW : receives
```

Das Diagramm zeigt die primäre Komponente eines Runs. Weitere Modelle, Promptversionen, Indizes und Simulatoren werden in einer Zuordnung `run_components(run_id, role, component_id, digest)` gespeichert. Eine Prediction kann mehrere Belege referenzieren. Den Katalog gemeinsam genutzter Belege über eine Zuordnungstabelle anbinden.

| Objekt | Pflichtfelder und Typen | Invarianten |
|---|---|---|
| DatasetManifest | id, revision, sha256, source_uri, license_ref, allowed_uses[], sensitivity, group_key, schema_rev | Herkunft und erlaubte Nutzung müssen geklärt sein |
| SplitManifest | id, dataset_digest, method, seed, partitions, exclusions, digest | Keine Gruppe in verschiedenen Partitionen |
| ComponentSpec | id, version, kind, entrypoint, digest, params, capabilities[], license_ref | Aufgelöste Konfiguration archivieren |
| Protocol | id, version, task, input_schema, label_schema, metric_specs[], budget, stop_rules | Keine nachträgliche Änderung beim Ergebnisvergleich |
| RunSpec | id, study_id, protocol_ref, components[], seed, split_ref, environment_ref, config_digest | ID für Ausführung, Fingerprint für Inhalt |
| Prediction | run_id, case_id, status, value, confidence, evidence_ids[], reason_code | Abstention hat leeren Wert und Grund, Erfolg hat wohldefinierten Wert |
| Evidence | id, source_snapshot, locator, extracted_at, valid_from, valid_to, relation | Locator verweist auf konkrete Passage, Region oder Zeitspanne |
| MetricSpec | name, version, unit, direction, population, aggregation, missing_policy | Grenzfälle und Nenner dokumentieren |
| Score | run_id, metric_ref, stratum, estimate, n, lower, upper, method | Fehlender Wert mit Grund, keine stillen Nullen |
| Artifact | id, uri, media_type, size_bytes, digest, access_class, retention | Vertraulichkeit des Ausgangsmaterials vererben |
| Review | artifact_digest, reviewer_role, decision, rationale, reviewed_at | Änderung am Dokument hebt Freigabe auf |

UTC-Zeitstempel in RFC 3339, lokale Rechtsdaten als Kalendertag mit Zuständigkeitsbereich, physikalische Größen immer mit Einheit. Konfidenz nur als Wahrscheinlichkeit kennzeichnen, wenn Ereignis, Referenzpopulation und Kalibrierung definiert sind. Geld in Minor Units oder Decimal, kein gerundeter Displaywert als Recheneingabe. Rohdaten, abgeleitete Tabellen und veröffentlichbare Zusammenfassungen getrennt speichern.

### Studienplan für dieses Repository

```json
{
  "schema_version": "1.0",
  "study_id": "mf-pilot-001",
  "protocol": "forensics.transfer@1",
  "dataset": "mediaforensicslab-fixtures@1",
  "split": "origin_cluster@1",
  "group_key": "origin_cluster",
  "variants": [
    {
      "id": "visual",
      "revision": "1"
    },
    {
      "id": "late_fusion",
      "revision": "1"
    }
  ],
  "primary": "tpr_at_frozen_threshold@1",
  "direction": "max",
  "seeds": [
    17,
    29,
    43
  ],
  "network": "disabled",
  "fixed": {
    "target_dev_fpr": 0.01,
    "threshold_source": "dev",
    "unit": "asset"
  }
}
```

Das Beispiel ist eine Konfigurationsvorlage. Vor Ausführung alle symbolischen IDs auf reale Versionen, Rechte und Hashes auflösen. Fixtures prüfen die Mechanik. Für aussagekräftige Messungen eigene Entwicklungs- und Testmanifeste einfrieren.

### Maschinenlesbares Minimalformat für Metriken

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "additionalProperties": false,
  "required": ["run_id", "metric", "n", "estimate", "status"],
  "properties": {
    "run_id": {"type": "string", "minLength": 1},
    "metric": {"type": "string", "pattern": "^[a-z_]+@[1-9][0-9]*$"},
    "n": {"type": "integer", "minimum": 0},
    "estimate": {"type": ["number", "null"]},
    "status": {"enum": ["ok", "undefined", "failed"]}
  },
  "if": {"properties": {"status": {"const": "ok"}}},
  "then": {"properties": {"estimate": {"type": "number"}, "n": {"minimum": 1}}},
  "else": {"properties": {"estimate": {"type": "null"}}}
}
```

Die vollständige Schemafamilie braucht zusätzlich Wertebereiche je Metrik, Strata, Intervallmethode und Fehlergründe. Zwischen `undefined` etwa bei fehlenden Positivfällen und einem technischen Fehler unterscheiden. Ein Importer validiert erst das Schema, dann Fremdschlüssel und domänenübergreifende Invarianten.

### Schnitte für API, CLI und MCP

| Operation | Schnittstelle | Semantik |
|---|---|---|
| Studie prüfen | `POST /v1/studies/validate` | Verweist auf bekannte Ressourcen, keine Trainingsausführung |
| Run starten | `POST /v1/runs` | Idempotency-Key pro Benutzer und Inhalt, 202 und Run-ID |
| Fortschritt | `GET /v1/runs/{id}/events` | SSE mit monotoner Sequenznummer und Resume |
| Unterbrechen | `POST /v1/runs/{id}/cancel` | Kooperativer Abbruch, keine Veröffentlichung halber Artefakte |
| Vergleichen | `POST /v1/comparisons` | Bei unpassenden Protokollen 409 mit Differenzliste |
| Freigeben | `POST /v1/reviews` | Digest, Rollenprüfung, Begründung und erwartete Revision |
| Bericht | `GET /v1/reports/{id}` | Nur autorisierte redigierte Ansicht, keine freien Dateipfade |

Die CLI ruft lokal dieselben Use Cases auf. Vorschlag für spätere Befehle ist `research validate study.json`, `research run study.json --offline` und `research compare A B`. MCP zunächst auf `list_protocols`, `get_run_summary` und `compare_runs` beschränken. Keine beliebigen Shell-Befehle, Datenbankabfragen oder Übergabe freier Server-URLs.

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Validated
    Validated --> Queued
    Queued --> Running
    Running --> Scored
    Running --> Failed
    Running --> Cancelled
    Scored --> Reviewed
    Reviewed --> Published
    Reviewed --> Rejected
    Failed --> [*]
    Cancelled --> [*]
    Published --> [*]
    Rejected --> [*]
```

Ein Retry ist ein neuer Versuch mit `parent_run_id`. Pro Versuch gelten eigene Artefaktpfade. Beim Wiederaufnehmen müssen Eingaben, Checkpointversion und Zustände der Zufallsgeneratoren passen. Für teure Jobs einen Lease mit Ablaufzeit und Heartbeat nutzen.

### Datenbankkern für ein lokales Experiment

```sql
CREATE TABLE runs (
  run_id TEXT PRIMARY KEY,
  study_id TEXT NOT NULL,
  protocol_digest TEXT NOT NULL,
  split_digest TEXT NOT NULL,
  component_digest TEXT NOT NULL,
  seed INTEGER NOT NULL,
  attempt INTEGER NOT NULL CHECK (attempt > 0),
  state TEXT NOT NULL,
  UNIQUE(study_id, protocol_digest, split_digest, component_digest, seed, attempt)
);
CREATE TABLE predictions (
  run_id TEXT NOT NULL REFERENCES runs(run_id),
  case_id TEXT NOT NULL,
  group_id TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('ok','abstain','failed')),
  value_json TEXT,
  reason_code TEXT,
  PRIMARY KEY(run_id, case_id),
  CHECK ((status = 'ok' AND value_json IS NOT NULL)
      OR (status <> 'ok' AND value_json IS NULL AND reason_code IS NOT NULL))
);
```

Für diesen Ausschnitt umfasst `component_digest` die aufgelöste Strategie einschließlich Konfiguration und Umgebung. Bei SQLite Fremdschlüssel pro Verbindung aktivieren. Vor Freigabe mit dem Splitmanifest abgleichen, ob alle erwarteten Fälle genau einmal vorliegen. Das SQL erzwingt keine gültige JSON-Struktur. Diese Prüfung übernimmt die Vertragsschicht.

## 5. Benchmark und Aktualisierung

### Was ein fairer Vergleich verlangt

Vor dem ersten Ergebnis die Hypothese, den Anwendungsbereich, Ausschlüsse, Mindestverbesserung, Primärmetrik und maximal akzeptablen Schaden festlegen. Protokolländerungen im Git-Verlauf begründen. Es gibt keinen fachübergreifenden Gesamtscore, der juristische Fehler gegen niedrigere GPU-Kosten verrechnet.

```mermaid
flowchart TD
    H["Hypothese und Budget einfrieren"] --> D["Datenrechte und Gruppen prüfen"]
    D --> V["Train und Entwicklung"]
    V --> K["Kandidat und Schwelle fixieren"]
    K --> T["Versiegelter Test mit Baseline"]
    T --> P["Paarweiser Vergleich und Fehleranalyse"]
    P --> G{"Kriterien erfüllt?"}
    G -->|Ja| R["Review und versionierter Bericht"]
    G -->|Nein| N["Negatives Ergebnis dokumentieren"]
    N --> H
```

| Suite | Zweck | Daten | Ausführung |
|---|---|---|---|
| smoke | Installation und Vertragsprüfung | kleine künstliche Grenzfälle | jeder PR, CPU, offline |
| regression | bekannte Fehler reproduzieren | öffentliche versionierte Fixtures | PR mit betroffenen Komponenten |
| development | Modellwahl und Ablationen | train/dev, beliebig oft, Tests protokolliert | manuell oder geplant |
| release | finale Aussage | zuvor unberührter Holdout | kontrollierter Releasejob |
| external | Übertragbarkeit | andere Quelle, Zeit, Einrichtung, Generator oder Klima | vor weitergehenden Aussagen |

Ein öffentlicher Test mit veröffentlichten Labels ist eine Regressionssuite. Für neue wissenschaftliche Aussagen jeweils frische oder extern verwaltete Testfälle vorsehen. Nach Sichtung fehlerhafter Testfälle betroffene Fälle ins Entwicklungsset der nächsten Generation überführen und die historische Auswertung erhalten.

### Einheit des Vergleichs

| Labor | Trenneinheit beim Split | Auswertung | Belastungstest |
|---|---|---|---|
| MediaForensicsLab | zusammenhängende Gruppen aus Original, Identität und Ableitungen | Ursprung bzw. Identitätscluster | neuer Codec, unbekannter Generator |

Fälle mit mehreren Gruppenbezügen über verbundene Komponenten zusammenführen. Wenn eine Komponente fast den gesamten Datensatz umfasst, Aufgabe oder Datengrundlage ändern und die Einschränkung dokumentieren. Eine höhere Zahl an Einzelbildern ersetzt keine unabhängigen Ursprünge.

### Statistische Auswertung

Für gepaarte Scores $s$ pro unabhängiger Einheit $i$:

$$
\Delta=\frac{1}{n}\sum_{i=1}^{n}(s_{B,i}-s_{A,i}).
$$

Bei Kostenmetriken die gewünschte Richtung im Bericht ausdrücklich markieren. Beim Bootstrap dieselben gezogenen Gruppen für A und B verwenden. Nichtadditive Metriken wie PR-AUC auf den gezogenen Rohvorhersagen jeweils vollständig neu berechnen. Für zeitliche Abhängigkeiten Block-Bootstrap, für gepaarte binäre Ergebnisse bei unabhängigen Paaren McNemar, für viele bestätigende Vergleiche beispielsweise Holm-Korrektur verwenden. Konfidenzintervalle, Effektgröße und Fallanzahl ausweisen. Bei wenigen Gruppen Einzelergebnisse und Unsicherheit offenlegen.

- **Fehlerquoten.** Geplante Fälle bleiben im Nenner. Technische Abbrüche, fachliche Enthaltung und falsche Antworten getrennt ausweisen. Bedingte Qualität immer neben Coverage berichten.
- **Kalibrierung.** Brier Score als Mittel von $(p_i-y_i)^2$, Reliability Diagram und ECE mit vorab definierten Bin-Grenzen. Kalibrator auf separater Validierungsmenge fitten. Temperature Scaling, Platt Scaling und Isotonic Regression gegeneinander prüfen.
- **Unsicherheit.** Ensembles, MC Dropout und konforme Vorhersagemengen als optionale Strategien. Garantien konformer Verfahren hängen u. a. von der Austauschbarkeit der Daten ab. Bei Verteilungswechsel Abdeckung erneut messen.
- **Leistung.** Kaltstart separat, Warm-up fest, gleiche Parallelität und Batchgröße, GPU vor Zeitmessung synchronisieren. p50/p95, Durchsatz, Peak RAM/VRAM, Token, Modellgröße und Kosten pro erfolgreichem Fall berichten.
- **Stochastik.** Pilot mit mehreren Seeds, danach Stichprobenumfang nach beobachteter Streuung und kleinster relevanter Differenz planen. Bei RL zusätzlich Interquartilsmittel und Leistungsprofile nach [Agarwal et al.](https://arxiv.org/abs/2108.13264) prüfen.

### Ein neues Verfahren hinzufügen

1. Paper, Lizenz, behauptete Verbesserung, erwartete Fehler und Rechenbudget in `research/papers/` erfassen.
2. Eigenen Adapter mit stabiler ID schreiben. Trainingszugriff über separaten Fit-Port, Inferenz ohne Zugriff auf Labels.
3. Testfälle für leere Eingabe, falsche Version, Timeout, beschädigtes Artefakt und reproduzierbare Ausgabe ergänzen.
4. Identische Daten und Einstellungen auf der Entwicklungssuite wiedergeben. Erst nur eine Komponente wechseln.
5. Zwei Modi unterscheiden. Gleiche Ressourcen beantworten die Effizienzfrage. Gleiches Tuningbudget je Modell beantwortet die Frage nach bestmöglicher Leistung.
6. Schwellenwerte vor dem finalen Test sperren. Baseline und Kandidat im selben Laufkontext ausführen.
7. Ergebnis, Negativbefunde, Kosten, bekannte Grenzen und Migration dokumentieren. Erst nach fachlichem Review in die Referenzkonfiguration übernehmen.
8. Alte Gewichte, Container-Digests und Konfigurationen weiter referenzierbar halten, soweit die Lizenz es zulässt.

Bei einem Versionswechsel von Daten und Modell ein 2×2-Experiment mit altem und neuem Modell auf altem und neuem Korpus durchführen, sofern alle Kombinationen zulässig sind. Damit wird sichtbar, ob das Ergebnis auf bessere Daten oder einen Modellwechsel zurückgeht.

### Aktualisierung ohne Verlust historischer Vergleichbarkeit

Monatlich neue Arbeiten aus arXiv, ACL Anthology, OpenReview, Fachzeitschriften, Modellkarten und offiziellen Projektreleases sichten. Geänderte Gesetzesquellen bei einem späteren Aktualitätsversprechen häufiger auf erlaubtem Weg prüfen. Jeder Bericht nennt den letzten erfolgreich verifizierten Quellenstand. Eine fehlgeschlagene Synchronisation sichtbar markieren. Kein automatisches Umschalten auf einen neuen Stand.

| Registerfeld | Beispiel oder Regel |
|---|---|
| paper_id, revision, URL | stabile DOI oder arXiv-ID samt tatsächlich geprüfter Version |
| status | Preprint, begutachtete Veröffentlichung, offizielle Dokumentation, eigener Versuch |
| claim und task | konkrete widerlegbare Aussage für genau eine Aufgabe |
| code, weights, data | getrennte Verfügbarkeit, Herkunft, Lizenz, Zugang und Hash |
| protocol_match | gleiche Population, Splits, Informationslage, Metrik und Budget? |
| reproduction | ausstehend, teilweise, reproduziert, widersprüchlich oder blockiert |
| decision | übernehmen, als Alternative behalten, erneut prüfen oder verwerfen |
| revisit | Auslöser wie neue Gewichte, neuer Datensatz, Fehlerkorrektur oder Lizenzänderung |

Die in den Fachkapiteln verlinkten arXiv-Einträge sind Forschungsbeiträge. Veröffentlichungsstatus und Reproduzierbarkeit einzeln bewerten. Eine Publikation allein garantiert weder offene Gewichte noch weiterverteilbare Daten. Alle Links sind Rechercheeinstiege. Vor einer automatisierten Pipeline Zugänglichkeit, aktuelle Nutzungsrechte und konkrete Revision je Quelle fixieren.

## 6. Betrieb und Sicherheit

### Betriebsprofile

| Profil | Bestandteile | Zweck |
|---|---|---|
| CPU lokal | Python 3.12, uv, JSONL oder SQLite, kleine Fixtures, pytest | Jede Demo ohne externe Dienste |
| Einzelne GPU | PyTorch, optional llama.cpp oder Ollama, Modellcache, lokale Messung | Forschung auf der vorhandenen 8-GB-Karte |
| Team | FastAPI, PostgreSQL, Artefaktspeicher, MLflow, OpenTelemetry, React | parallele Studien mit Rollen |
| Skalierung bei Bedarf | isolierte Worker, Queue, Object Storage, Prometheus/Grafana, später Kubernetes | unabhängige Rechen- oder Vertrauensgrenzen |

Die vorhandene Quadro RTX 4000 und RTX 3050 einzeln profilieren. VRAM nicht als automatisch gemeinsamen Speicher planen. Mit CPU-Baselines, kleinen Embeddings, 4B-Quantisierung, kurzem Kontext und Batchgröße eins beginnen. Gewichte, KV-Cache, Aktivierungen und Treiber benötigen gemeinsam Platz. Keine generelle Zusicherung, dass eine bestimmte Variante auf 8 GB läuft. Kleine 2D-Datensätze, eingefrorene Encoder, LoRA/QLoRA und Gradient Accumulation priorisieren. Größere Diffusions- und Videoläufe optional. Ein OOM bleibt im Ergebnis als Ressourcenfehler sichtbar.

**Windows und Linux.** Plattformneutrale Pfade mit pathlib, UTF-8, UTC, reproduzierbare Pfadauflösung über Konfiguration. WSL2-Daten im Linux-Dateisystem halten, wenn viele kleine Dateien gelesen werden. CPU-Vertragstests unter Windows und Ubuntu. GPU-Performance nur innerhalb einer festen Rechnerklasse vergleichen. C++20, CMake, Conan und ONNX nur bei nachweisbarem Inferenzbedarf. Bei nativer Portierung Vorverarbeitung, Eingabe- und Ausgabetensoren mit dokumentierter Toleranz vergleichen.

### Datenfluss und Bedrohungsmodell

| Risiko | Kontrolle | Nachweis |
|---|---|---|
| Datenabfluss über Traces | Positivliste für Felder, keine Rohprompts, personenbezogenen Objekte oder Medien in Telemetrie | künstliche Marker dürfen in Logs und Reports nicht auftauchen |
| Anweisungen in Quellen | Quellen als Daten, getrennte Systemregeln, keine Werkzeugrechte im Extraktor | Dokument mit fremder Handlungsanweisung ändert keine Berechtigung |
| Unsichere Modellartefakte | versionierte erlaubte Quellen, Hash und Herkunft prüfen, bevorzugt Safetensors, keine unkontrollierte Codeausführung | beschädigter Download beendet Import vor Modellstart |
| Paketverwechslung | eindeutige Paketquelle, Lockfile, freigegebene Wheels, Abhängigkeitsprüfung | unbekannter Paketlieferant wird abgelehnt |
| Fremde Medien und Archive | isolierter Decoder, keine Netzrechte, Limits für Größe, Pfade, Auflösung und Rechenzeit | defekte Datei führt zu kontrolliertem Fehler |
| Zugriff auf fremde Fälle | objektbezogene Autorisierung je Abruf, getrennte Stores, minimale Rechte | zweite Testidentität kann Fall und Artefakt nicht lesen |
| Doppelte Ausführung | eindeutiger Schlüssel, atomisches Commit, idempotenter Consumer | wiederholte Zustellung hinterlässt ein finales Ergebnis |
| Vergifteter Cache | Schlüssel enthält Schema, Daten, Rechtebereich, Modell, Code und Parameter | Rollenwechsel oder neues Modell erzwingt getrennten Eintrag |
| Testdaten im Training | isoliertes Testvolume, Hash- und Gruppenprüfung, Zugriff nur im Scorer | absichtlich überlappende ID blockiert Run |
| Fehlerhafte Freigabe | Review mit Artefaktdigest, Audit-Ereignis, unveränderliches Release | nach Änderung ist neue Freigabe nötig |

Datenklassen `public`, `synthetic-reviewed`, `restricted` und `sensitive` explizit setzen. Unbekannte Herkunft bleibt gesperrt. Sensible Verarbeitung standardmäßig deaktiviert. Für eventuelle reale Anwendungen Datenminimierung, Rechtsgrundlage, Löschkonzept, Berechtigungen, Aufbewahrung, Backup-Löschung und ggf. Datenschutz-Folgenabschätzung vorab klären. Ein pseudonymisierter Datensatz kann weiterhin personenbezogen sein. Löschbare Inhalte von unveränderlichen technischen Ereignissen trennen. Keine identifizierenden Werte in einem dauerhaften Audit-Log.

### CI/CD mit geringem Minutenverbrauch

1. **Pull Request.** Nur betroffene Pakete und deren abhängige Consumer-Suites wählen. Erst Formatting, Lint, Typen, Schema- und Importgrenzen. Dann Unit- und Property-Tests. Für gemeinsame Verträge immer alle fünf Mini-Suiten. Keine GPU, keine echten Fälle, keine externen Modellabfragen.
2. **Merge.** Wheels bauen, in frischer Umgebung installieren, CLI und API testen, Docker-Image falls relevant bauen, SBOM erzeugen und Abhängigkeiten prüfen. Ein gesonderter Job testet, dass kein lokaler Workspace-Import ein fehlendes Wheel verdeckt.
3. **Geplanter Dev-Lauf.** Auf kontrolliertem Runner bei neuen Eingaben oder Komponenten Benchmarks mit freigegebenen Entwicklungsdaten starten. Unveränderte teure Features über validierte Caches wiederverwenden. Keine unüberprüften externen Pull Requests auf privaten Runnern.
4. **Release.** Expliziter manueller Start für geschützte Holdouts, Ergebnisreview, Artefakt-Attestierung, Changelog, reproduzierbare Berichtsgenerierung. Kein automatischer Push vertraulicher Dateien. Kosten- und Laufzeitlimit setzen.
5. **Nach Release.** Rollback auf vorherige Artefaktversion testen. Geänderte Quellen und Softwarestände als neue Kandidaten behandeln. Ein geplanter Aktualisierungslauf öffnet bei Bedarf einen überprüfbaren Änderungsvorschlag.

[GitHub empfiehlt das Fixieren von Actions auf vollständige Commit-SHAs](https://docs.github.com/en/actions/reference/security/secure-use). Standardberechtigung `contents: read`, Schreib- und OIDC-Rechte nur in benötigten Releasejobs. Reusable Workflows ebenfalls unveränderlich referenzieren. Keine lang lebenden Veröffentlichungstoken in den Repos. [MLflow Dataset Tracking](https://mlflow.org/docs/latest/dataset) für Datensatzbezug nutzen, die kanonischen Manifeste dennoch im portablen Format behalten.

### Beobachtbarkeit und Wiederherstellung

Ein Trace spannt `resolve → load → preprocess → infer → score → publish` auf. Attribute sind Run-ID, Komponenten-ID, Dauer, Größenklasse und Fehlercode. Keine Falltexte in Span-Namen. Prometheus-Metriken für Queue-Länge, Versuche, Fehlerquoten, Ressourcen und Latenz, keine Fall-IDs als Labels. Im UI zwischen Datenfehler, Modellfehler, Richtlinienabbruch und Infrastrukturfehler unterscheiden.

Nur vorübergehende Netzwerkfehler mit begrenztem Backoff und Jitter erneut versuchen. Fehlerhafte Eingaben und unzulässige Operationen sofort beenden. Ist ein Modell nicht verfügbar, keinen stillen Ersatz im laufenden Benchmark verwenden. Ein expliziter Fallback ist eine eigene Variante. Wiederherstellung monatlich mit Mini-Studie aus Datenmanifest und Artefaktarchiv testen.

## 7. Umsetzungsplan und Abnahme

### Aufbau der ersten vier Epics

RK-01 bezeichnet das gemeinsame Manifest und die Ergebnisverträge. RK-02 ist der Offline-Runner mit gepaarter Auswertung. RK-04 ist die gemeinsame Interviewlogik mit fachlichen Policies. Diese Bausteine sind geplant. Bis zu ihrem Release die Verträge mit lokalen Testdoubles erproben und die Schnittstellen für beide Implementierungen prüfen.

| Epic | Voraussetzung | Liefergegenstand | Abnahme |
|---|---|---|---|
| MF-01 | RK-02 | Herkunftsgruppen und isolierter Import | Ableitungen nie in anderem Split, beschädigter Input kontrolliert beendet |
| MF-02 | MF-01 | Bild- und Audiobaselines | Fehler je Quelle, Codec und Sprache mit Nennern |
| MF-03 | MF-02 | Fusion, Abstention und C2PA | fehlende Provenienz ergibt allein kein Fake-Urteil |
| MF-04 | MF-03 | externe Übertragung und Claim-Check | unbekannte Generatorfamilie und unabhängige Inhaltsbewertung |

### Erster Issue-Vorschlag

```yaml
id: MF-01-01
title: "Validate source groups and decoder failure states"
labels: [type:feature, scope:mediaforensicslab, priority:high]
module: asset
tests:
  - shared_origin
  - corrupt_asset
  - missing_manifest
evidence: [test_report, fixture_manifest, limitations]
```

**Arbeitsanweisung für Coding-Agenten.** Zuerst die Fachverträge, das jeweilige Epic und die lokalen Projektregeln lesen. Einen fehlschlagenden Grenzfall schreiben, dann den kleinsten betroffenen Adapter oder Use Case ändern. Keine Referenzlabels oder Entscheidungsschwellen zur Verbesserung eines Testresultats bearbeiten. Geänderte Dateien, ausgeführte Tests, verbleibende Grenzen und Auswirkungen auf ResearchKit im Pull Request festhalten. Fachliche Annahmen als Architecture Decision Record versionieren.

### Definition of Done

- [ ] Frischer Clone startet eine dokumentierte CPU-Demo ohne privaten Schlüssel.
- [ ] Code, Modell, Daten, Split, Umgebung und Konfiguration sind versioniert.
- [ ] Baseline und Kandidat verwenden gleiche zulässige Informationen.
- [ ] Negativfälle, Abbruch, Speichergrenze und Versionsfehler sind getestet.
- [ ] Ergebnis mit Fallzahl, Streuung, Ausfällen, Hardware und Grenzen veröffentlicht oder als noch ungemessen markiert.
- [ ] Quellrechte, Modellbedingungen, Datenschutz und Freigabe der Beispieldaten dokumentiert.
- [ ] CI installiert das gebaute Paket und prüft Windows und Linux entsprechend der Unterstützungsmatrix.
- [ ] Migration und Rückfall auf die letzte funktionierende Version nachvollziehbar.
- [ ] Englisches README, Architekturdiagramm, kurze Demo, Datenkarte, Modellkarte und CITATION.cff aktuell.

### Releasebericht als Vorlage

| Variante | Protokoll und Split | n Gruppen | Primärwert und 95-%-Intervall | Δ zur Referenz | Abdeckung | p95 und VRAM | Entscheidung |
|---|---|---:|---|---|---|---|---|
| Referenz | einzutragen | – | ungemessen | – | – | – | offen |
| Kandidat | einzutragen | – | ungemessen | – | – | – | offen |

Keine erfundenen Beispielwerte als Projektergebnisse übernehmen. Für jedes veröffentlichte Ergebnis einen reproduzierbaren Aufruf und eine Ergebnisdatei verlinken.
