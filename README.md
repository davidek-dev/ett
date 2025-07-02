# Group02
# 🚢 AIS-ETT Predictor: Machine Learing - gestützte Vorhersage & Analyse der Ankunftszeiten von Schiffen

Dieses Projekt nutzt Machine Learning zur Vorhersage der Estimated Time of Travel (ETT) basierend auf AIS-Daten und visualisiert die Ergebnisse sowie die verarbeiteten Daten in einer benutzerfreundlichen interaktiven Weboberfläche.

für die testreise.csv : darin ist eine reise von bremerhaven nach hamburg, die eine gesamte reisezeit von 9 Stunden und 30 Minuten haben sollte (Containerschiff mit 15.2 Knoten)
WICHTIG: vor der Entwicklung muss einmalig ausgeführt werden:

für frontend componenten: https://ui.shadcn.com/docs/

cd frontend

->

npm install




danach kann wieder 

cd .. 

in das directory davor gesprungen werden und mithilfe von start.ps1 auf windows bzw. start.sh auf linux und mac die app gelauncht werden.


TODO: Abschnitt "Badges" mit CodeCoverage.io Badge

---

## 🧭 Inhaltsverzeichnis

* [📋 Voraussetzungen](#-voraussetzungen)
* [🚀 Quickstart ](#-quickstart)
* [💻 Benutzung](#-benutzung)
* [📖 Über das Projekt](#-über-das-projekt)
* [✨ Features](#-features)
* [ Projektstruktur](#-projektstruktur)
* [🛠️ Aktueller Entwicklungsstand und nächste Schritte](#️-aktueller-entwicklungsstand-und-nächste-schritte)
* [ Fehlerbehebung](#-common-issues)

---

## 📋 Voraussetzungen

- Docker (Desktop) bzw. Docker Compose für die Containerisierung der Anwendung.
- Git zum Klonen des Repositories.
- Browser (z.B. Chrome, Firefox) zur Anzeige der Webanwendung.
- **Stadia Maps API Key** für die Kartendarstellung (kostenlos registrierbar)

## 🚀 Quickstart

**Wichtig: Vor dem ersten Start müssen die Umgebungsvariablen konfiguriert werden:**

### 1. Umgebungsvariablen einrichten:
```bash
# Kopiere die Beispiel-Konfiguration
cp frontend/.env.example frontend/.env.local

# Bearbeite die .env.local Datei und trage deinen Stadia Maps API Key ein
# Registrierung kostenlos unter: https://stadiamaps.com/
```

### 2. Frontend Dependencies installieren (einmalig):
```bash
cd frontend
npm install
cd ..
```

Der erste Docker build dauert je nach Hardware 2-10 Minuten.
Die erste Report-Erstellung benötigt je nach Hardware 5-25 Minuten. (45 auf einem Raspberry Pi 4)

### 3. Anwendung starten:

#### Linux/MacOS:
```bash
git clone https://collaborating.tuhh.de/e16/courses/software-development/ss25/group02.git
cd group02
./start.sh # Build and run docker container
```
#### Windows:
Docker Desktop (im Hintergrund offen) und Git müssen installiert sein. Danach kann das Projekt über die PowerShell gestartet werden:
```bash
git clone https://collaborating.tuhh.de/e16/courses/software-development/ss25/group02.git
cd group02
.\start.ps1
```

## 💻 Benutzung

### Daten Berichte
Eine Übersicht der Originalen, bereinigten und Vergleichsansichten der Daten ist auf der Startseite der [Webanwendung](http://localhost:8080) (nach ausführung des Programmes), oder in dem Ordner [`reports/data-analysis`](./reports/data-analysis).

### Navigation:
Über die Kacheln auf der Startseite kannst du zu den verschiedenen verarbeiteten Berichten zu den Daten wechseln:

- Originale Daten: Zeigt relevante Informationen über die originalen AIS-Daten

- Bereinigte Daten: Zeigt genau wie bei der Ansicht davor relevante Informationen übe die bereinigten Daten. zusätzlich dazu werden hier die bereinigten Daten ins Verhältnis mit den Originalen gesetzt

- Vergleichsansicht: Stellt die originalen und bereinigten Daten gegenüber und hebt Unterschiede hervor.

### Team Dokumentation
Die Team-Dokumentation und weitere Berichte sind im Ordner [`reports`](./reports) zu finden. Diese enthalten:
- [**Branching**](./reports/SCRUM-Branching-140525-111047.pdf): Dokumentation des Branching-Modells und der Arbeitsweise im Team.
- [**Datenbereinigung & Feature-Analyse**](./reports/SCRUM-Datenbereinigung%20&%20Feature-Analyse%20(AIS-Daten)-140525-110958.pdf): Übersicht Datenbereinigungs tools
- [**Features Bedeutung**](./reports/SCRUM-Features%20Bedeutung-140525-110912.pdf): Erläuterung AIS Features.
- [**Project Information**](./reports/SCRUM-Project%20Information-140525-111230.pdf): Allgemeine Informationen zum Projekt, Zielen und Vorgehensweise.
- [**ML Algorithms & Feature selection**](./reports/SCRUM-Projektübersicht_%20ETA-Vorhersage%20mit%20Machine%20Learning%20aus%20AIS-Daten-030625-104908.pdf): Übersicht möglicher ML-Algorithmen, gewählte Features und abgeleitete Features.

Dies sind exports aus Confluence und können dadurch export Fehler enthalten.

## 📖 Über das Projekt

Häfen weltweit brauchen zur Optimierung des täglichen Geschäftes möglichst genaue An und Abfahrtszeiten. Diese zu ermitteln erweist sich jedoch mit gängigen Methoden als sehr schwierig, da nicht immer vorhersehbare Ereignisse die Fahrten verzögern oder verschnellern können.
Deshalb wird ein Tool benötigt, welches auf Grundlage historischer AIS Daten zuverlässig eine ETT vorhersagen kann.

**Unser Lösungsansatz:**

1. **Datenbeschaffung und -bereinigung:** Wir verarbeiten rohe AIS-Datensätze, um qualitativ hochwertige Daten für das Training unserer Modelle zu gewährleisten. Dazu gehört das Entfernen von Ausreißern, das Imputieren fehlender Werte und die Feature-Konstruktion. Bereits in diesem Schritt benutzen wir mit IsolationForests Machine Learning zur Findung von Anomalien.

2. **Machine Learning zur ETT-Vorhersage:** Wir implementieren und evaluieren mindestens vier verschiedene Machine-Learning-Algorithmen (z.B. Random Forest, Gradient Boosting, LSTM, Linear Regression), um die ETT präzise vorherzusagen und den bestmöglichen Machine Learning Algorithmus zu finden.

3. **Visualisierung und Analyse:** Die Ergebnisse, einschließlich der originalen, bereinigten und verglichenen Daten, werden über eine Weboberfläche bereitgestellt.

## ✨ Features

* **Datenbereinigung und -management:**
    * 🔎 Ansicht der originalen AIS-Datensätze.
    * 🧼 Ansicht der bereinigten AIS-Datensätze.
    * ⚖️ Direkter Vergleich zwischen originalen und bereinigten Daten 

* **Machine Learning zur ETT-Vorhersage:**
    * 🤖 Implementierung und Anwendung von mindestens vier verschiedenen ML-Algorithmen:
        * *Algorithmus 1 (z.B. Random Forest Regressor)*
        * *Algorithmus 2 (z.B. Gradient Boosting Regressor)*
        * *Algorithmus 3 (z.B. LSTM Neural Network)*
        * *Algorithmus 4 (z.B. Linear Regression)*
        * *(Platzhalter)*
    * 🎯 Fokus auf die Vorhersage der Estimated Time of Travel (ETT).

* **Datenvisualisierung (Aktueller Stand):**
    * 🌐 Bereitstellung einer Weboberfläche (via Nginx auf `http://localhost:8080`) zur Anzeige der:
        * Originalen Daten.
        * Bereinigten Daten.
        * Vergleichsansicht der Daten.

* **Zukünftiges Feature: xyz:**
    * 🔮 

## 📂 Projektstruktur
```
.
├── reports/
│   ├── data-analysis/ 
│   ├── bremerhaven_hamburg_cleaned.html
│   ├── bremerhaven_hamburg_comparison.html
│   ├── bremerhaven_hamburg_original.html
│   ├──felixstowe_rotterdam_cleaned.html
│   ├──felixstowe_rotterdam_original.html
│   ├── SCRUM-Branching.pdf
│   ├── SCRUM-Datenbereinigung & Feature-Analyse.pdf
│   ├── SCRUM-Features Bedeutung.pdf
│   └── SCRUM-Project Information.pdf
├── styles/
│   └── index.css
├── tests/ 
│   └── test_cleandata.py
├── utils/ 
│   ├── dataclean.py
│   └── log.py
├── .dockerignore # Spezifiziert Dateien, die nicht in den Docker-Context sollen
├── .gitignore
├── bremerhaven_hamburg.zip
├── compose.yaml # Definiert und konfiguriert die Docker-Dienste 
├── Dockerfile # Definiert das Docker Image für die Anwendung
├── felixstowe_rotterdam.zip
├── index.html
├── main.py # Hauptskript zum Ausführen des Programmes 
├── README.md # Diese Datei
├── requirements.txt # Python-Abhängigkeiten
├── run_tests.sh
├── start.ps1
├── start.sh
└── README.md            # Diese Datei
```
## 🛠️ Aktueller Entwicklungsstand und nächste Schritte
### Aktueller Stand:

✅ Datenpipeline zur Einlesung und initialen Verarbeitung von AIS-Rohdaten implementiert.
✅ Algorithmen zur Datenbereinigung entwickelt und integriert.
✅ Web-Interface (via Nginx) zur Anzeige der originalen, bereinigten Daten und deren Vergleich ist funktionsfähig.
✅ Grundgerüst für die Implementierung der Machine-Learning-Modelle ist vorbereitet.
✅ Docker-Setup für einfache Bereitstellung und Ausführung ist implementiert.

### Nächste große Schritte:

🚀 Implementierung des UIs (HUD): Entwicklung einer Interaktiven WebUI die mittels API zwischen Frontend und Backend kommunizieren kann und bereits die Struktur für die Impementierung von ML-Modellen liefert
🧠 Training und Evaluierung der ML-Modelle: Finalisierung der Auswahl und Implementierung der vier (oder mehr) ML-Algorithmen zur ETT-Vorhersage.
📊 Integration der ML-Vorhersagen: Anbindung der ML-Modelle an das Backend, sodass die Vorhersagen im zukünftigen UI angezeigt werden können.
📈 Performance-Optimierung: Weitere Optimierung der Datenverarbeitung und Modellinferenzzeiten.

### Geplante Features/Verbesserungen:

- Visuelle verbesserungen, Light/Dark Toggle
- Erweiterte Analysemöglichkeiten im Web-Interface.
- Detailliertere Dokumentation der einzelnen Module.
- TODO


## 🐛 Common issues

### Problem: Docker Container startet nicht oder bricht mit Fehlern ab.

- Überprüfe die Docker-Logs für spezifische Fehlermeldungen (docker logs <container_name_or_id>).

- Stelle sicher, dass Docker Desktop korrekt läuft und genügend Ressourcen zugewiesen hat (RAM, CPU, Speicher).

- Versuche, den Build-Cache zu löschen und neu zu bauen: docker-compose build --no-cache (falls docker-compose verwendet wird) oder docker build --no-cache -t <image_name> ..

- Radikale Lösung (Achtung!): docker system prune -a löscht alle ungenutzten Docker-Ressourcen (Container, Images, Netzwerke, Volumes). Dies kann Speicherplatz freigeben, löscht aber auch möglicherweise benötigte, aber aktuell nicht laufende Container/Images. Danach den Build-Prozess neu starten.

### Problem: http://localhost:8080 ist nicht erreichbar oder zeigt "Seite nicht gefunden".

- Stelle sicher, dass der Docker-Container erfolgreich gestartet ist und läuft (docker ps).

- Überprüfe die Container-Logs (docker logs <nginx_container_name_or_id>), ob der Nginx-Server korrekt gestartet wurde und auf Port 80 lauscht (intern im Container).

- Wichtig: Stelle sicher, dass keine andere Anwendung auf deinem Host-System Port 8080 blockiert. Du kannst versuchen, den Port in der docker-compose.yml oder im docker run Befehl zu ändern (z.B. -p 8081:80) und dann http://localhost:8081 aufzurufen.

- Warte, bis der initiale Datenverarbeitungsprozess abgeschlossen ist (siehe Hinweis zur Dauer). Der Webserver startet möglicherweise erst danach vollständig.

### Problem: Die Datenverarbeitung dauert extrem lange.

- Dies kann beim ersten Start normal sein, besonders bei großen Datensätzen. Siehe den Hinweis unter "Erste Schritte".

- Überprüfe die Systemauslastung (CPU, RAM, Festplatten-I/O). Ggf. Docker mehr Ressourcen zuweisen.

- Für Entwicklungszwecke: Erwäge, mit einem kleineren Subset der Daten zu arbeiten, um Iterationszeiten zu verkürzen.

### Problem: "VITE_STADIA_API_KEY ist nicht definiert" oder Karten werden nicht angezeigt

- Stelle sicher, dass die `.env.local` Datei im `frontend/` Ordner existiert und einen gültigen API Key enthält.
- Überprüfe, dass der API Key von Stadia Maps korrekt kopiert wurde (keine Leerzeichen am Anfang/Ende).
- Registriere dich kostenlos unter https://stadiamaps.com/ falls noch nicht geschehen.
- Starte den Docker Container nach Änderungen an der `.env.local` neu.

## 🏗️ Backend-Architektur

### Machine Learning Pipeline

Unser ETT-System verwendet eine fortschrittliche Machine Learning Pipeline mit Ensemble-Methoden:

#### 1. **Datenverarbeitung & Feature Engineering**
```
CSV-Daten → Datenbereinigung → Feature-Extraktion → ML-Features
```

- **Datenbereinigung** (`utils/dataclean.py`): Konvertierung von Datentypen, Behandlung fehlender Werte
- **Feature Engineering** (`utils/features.py`): 
  - Geografische Features (Distanz, Richtung)
  - Zeitbasierte Features (Stunde, Wochentag, Saison)
  - Schiffsspezifische Features (Geschwindigkeit, Kurs)
  - **Journey Progress**: Berechnung des Fahrtfortschritts basierend auf Position

#### 2. **Multi-Model Ensemble mit automatischer Gewichtsoptimierung**

Das System trainiert **5 verschiedene ML-Algorithmen** parallel:

```python
# Ensemble aus fünf Algorithmen:
- XGBoost Regressor (Gradient Boosting)
- Random Forest Regressor (Bagging)
- K-Nearest Neighbors (KNN) mit Skalierung
- Support Vector Regression (SVR)
- Linear Regression (Baseline)
```

**Automatische Ensemble-Optimierung** (`find_best_ensemble_weights`):
- **Grid Search**: Systematische Suche nach optimalen Gewichten
- **Schrittweite**: 0.1 (10% Schritte)
- **Gewichtsbeschränkungen**: 
  - Minimum: 0% (Modell kann komplett ausgeschlossen werden falls nicht hilfreich oder fehlerhaft)
  - Maximum: 40% (verhindert Dominanz eines einzelnen Modells)
- **Optimierungsziel**: Minimierung des Mean Absolute Error (MAE)
- **Validierung**: Automatische Gewichtsfindung auf Testdaten

```python
# Beispiel automatisch gefundener Gewichte:
# XGBoost: 35% (beste Einzelperformance)
# Random Forest: 25% (robuste Vorhersagen)
# KNN: 20% (lokale Muster)
# SVR: 15% (non-lineare Beziehungen)
# Linear Regression: 5% (Baseline-Korrektur)
```


#### 3. **Training Pipeline** (`utils/train.py`)

```
Rohdaten → Feature Engineering → Model Training → Ensemble → Evaluation → Speicherung
```

**Automatisches Training**:
- Training wird beim Server-Start ausgeführt
- Models werden als `.pkl` Dateien im `artefacts/` Ordner gespeichert
- Separate Models für verschiedene Routen (z.B. `bremerhaven_hamburg`)

#### 4. **Vorhersage-Engine**

**Zwei-Stufen-Vorhersage**:
1. **Gesamtfahrzeit**: ML-Ensemble schätzt komplette Reisezeit
2. **Restfahrzeit**: `Restzeit = Gesamtzeit × (1 - journey_progress)`

```python
# Beispiel-Vorhersage:
journey_progress = 0.3  # 30% der Route absolviert
total_time = 180 min    # Geschätzte Gesamtfahrzeit
remaining_time = 180 × (1 - 0.3) = 126 min  # Verbleibende Zeit
```

#### 5. **API-Endpoints**

| Endpoint | Methode | Beschreibung |
|----------|---------|--------------|
| `/predict` | POST | CSV-Upload → ETT-Vorhersage |
| `/retrain` | POST | Manuelles Model-Retraining |
| `/health` | GET | API-Gesundheitsstatus |

#### 6. **Model Persistence & Loading**

```python
# Beim Server-Start:
1. Lade existierende Models aus artefacts/
2. Falls keine Models vorhanden sind → Automatisches Training
3. Models werden in ml_models Dictionary gespeichert
4. API ist bereit für Vorhersagen
```

**Artefakte-Struktur**:
```
artefacts/
├── bremerhaven_hamburg_ensemble_data.pkl  # Ensemble Models
├── bremerhaven_hamburg_knn_scaler.pkl     # KNN Feature Scaler
└── [route]_[model].pkl                    # Weitere Routen
```

#### 7. **Evaluation & Monitoring** (`utils/evaluate.py`)

- **Metriken**: MAE (Mean Absolute Error), RMSE, R²-Score
- **Cross-Validation**: 5-fold für robuste Evaluation
- **Model-Vergleich**: Performance der einzelnen Algorithmen
- **Logging**: Detaillierte Logs über Training und Vorhersagen

### Technische Details

**Framework**: FastAPI (Python)
**ML-Libraries**: 
- XGBoost (Gradient Boosting)
- scikit-learn (KNN, Linear Regression, Preprocessing)
- pandas (Datenverarbeitung)
- numpy (Numerische Operationen)

**Performance-Optimierungen**:
- Model-Caching im Arbeitsspeicher
- Asynchrone API-Endpoints
- Batch-Vorhersagen möglich
- Background-Training ohne API-Downtime

**Skalierbarkeit**:
- Modulares Design für neue Routen
- Einfache Integration neuer ML-Algorithmen
- Containerisiert mit Docker
- Horizontal skalierbar