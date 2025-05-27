# Group02
# 🚢 AIS-ETT Predictor: Machine Learing - gestützte Vorhersage & Analyse der Ankunftszeiten von Schiffen

Dieses Projekt nutzt Machine Learning zur Vorhersage der Estimated Time of Travel (ETT) basierend auf AIS-Daten und visualisiert die Ergebnisse sowie die verarbeiteten Daten in einer benutzerfreundlichen interaktiven Weboberfläche.

TODO: Abschnitt "Badges" mit CodeCoverage.io Badge

---

## 🧭 Inhaltsverzeichnis

* [📖 Über das Projekt](#-über-das-projekt)
* [✨ Features](#-features)
* [📋 Voraussetzungen](#-voraussetzungen)
* [🚀 Erste Schritte](#-erste-schritte)
    * [Repository klonen](#repository-klonen)
    * [Projekt starten](#projekt-starten)
* [💻 Benutzung](#-benutzung)
* [📂 Projektstruktur](#-projektstruktur)
* [🛠️ Aktueller Entwicklungsstand und nächste Schritte](#️-aktueller-entwicklungsstand-und-nächste-schritte)
* [🧑‍💻 Autoren](#-autoren)
* [📜 Lizenz](#-lizenz)
* [🐛 Fehlerbehebung](#-fehlerbehebung)

---

## 📖 Über das Projekt

Häfen weltweit brauchen zur Optimierung des täglichen Geschäftes möglichst genaue An und Abfahrtszeiten. Diese zu ermitteln erweist sich jedoch mit gängigen Methoden als sehr schwierig, da nicht immer vorhersehbare Ereignisse die Fahrten verzögern oder verschnellern können.
Deshalb wird ein Tool benötigt, welches auf Grundlage historischer AIS Daten zuverlässig eine ETT vorhersagen kann.

**Unser Lösungsansatz:**

1. **Datenbeschaffung und -bereinigung:** Wir verarbeiten rohe AIS-Datensätze, um qualitativ hochwertige Daten für das Training unserer Modelle zu gewährleisten. Dazu gehört das Entfernen von Ausreißern, das Imputieren fehlender Werte und die Feature-Konstruktion. Bereits in diesem Schritt benutzen wir mit IsolationForests Machine Learning zur Findung von Anomalien.

2. **Machine Learning zur ETT-Vorhersage:** Wir implementieren und evaluieren mindestens vier verschiedene Machine-Learning-Algorithmen (z.B. Random Forest, Gradient Boosting, LSTM, Linear Regression), um die ETT präzise vorherzusagen und den bestmöglichen Machine Learning Algorithmus zu finden.

3. **Visualisierung und Analyse:** Die Ergebnisse, einschließlich der originalen, bereinigten und verglichenen Daten, werden über eine Weboberfläche bereitgestellt.

---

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
---

## 📋 Voraussetzungen

Bevor du beginnst, stelle sicher, dass die folgende Software auf deinem System installiert ist:

* **Docker Desktop:** Erforderlich, um die Anwendung in einer containerisierten Umgebung auszuführen.
    * [Offizielle Download-Seite](https://www.docker.com/products/docker-desktop/)

* **Git:** Erforderlich, um das Repository zu klonen.
    * [Offizielle Download-Seite](https://git-scm.com/downloads)

* **Webbrowser:** Ein moderner Webbrowser wie Chrome, Firefox oder Edge, um auf die Webanwendung zuzugreifen.

* **Hardwareanforderungen (Empfohlen):**
    * RAM: Mindestens 8 GB (16 GB empfohlen für größere Datensätze)
    * CPU: Moderner Mehrkern-Prozessor
    
---

## 🚀 Erste Schritte

Folge diesen Schritten, um das Projekt lokal einzurichten und zu starten:

### Repository klonen

Öffne dein Terminal oder deine Kommandozeile und führe folgenden Befehl aus:

```bash
git clone [https://collaborating.tuhh.de/e16/courses/software-development/ss25/group02.git](https://collaborating.tuhh.de/e16/courses/software-development/ss25/group02.git)
```

### Projekt starten
Die Anwendung wird über Docker-Container ausgeführt.

#### Docker Desktop starten:
Stelle sicher, dass Docker Desktop im Hintergrund läuft und betriebsbereit ist.

#### Startmethode 1: Über die Kommandozeile: TODO ->
- Navigiere in das geklonte Projektverzeichnis:

```bash
cd DEIN_PROJEKTNAME
```

- Starte die Docker-Container (Beispiel mit docker-compose):

```bash
docker-compose up -d --build
```
- (Passe diesen Befehl an, falls du nur ein Dockerfile verwendest, z.B.:

```bash
docker build -t ais-ett-predictor .
docker run -p 8080:80 -d ais-ett-predictor
```
^
TODO

#### Startmethode 2: Über das Docker Plugin in Visual Studio Code (empfohlen):

- Öffne das Projektverzeichnis in VS Code.

- Stelle sicher, dass die Docker-Extension installiert ist.

- Drücke links auf das Ausführen und Debuggen Symbol

- Wähle daraufhin oben in der Seitenleiste bei Ausführen und Debuggen: "Python attach to Container" aus. Daraufhin startet der Docker Container automatisch

#### Wichtiger Hinweis zur Dauer des erstmaligen Starts: ⏳

Der erstmalige Aufbau des Docker-Containers, das Entpacken der Daten, die Datenverarbeitung und die Erstellung der Berichte kann zwischen 5 Minuten und 1,5 Stunden dauern, abhängig von der Datenmenge und deiner Systemleistung. Bitte habe Geduld und schließe das Terminal/VS Code nicht vorzeitig. Zukünftige Starts sind in der Regel deutlich schneller, da bereits gebaute Layer und verarbeitete Daten genutzt werden können.

### Zugriff auf die Anwendung:

Sobald der Container erfolgreich gestartet wurde und die initiale Datenverarbeitung abgeschlossen ist, wird ein Nginx-Server innerhalb des Containers gestartet. Du kannst die Webanwendung dann in deinem Browser unter folgender Adresse aufrufen:

➡️ http://localhost:8080 ⬅️

## 💻 Benutzung
Nachdem die Anwendung gestartet ist und du http://localhost:8080 in deinem Browser geöffnet hast, siehst du die erste Seite der Datenvisualisierung.

### Navigation:
Über die Kacheln auf der Startseite kannst du zu den verschiedenen verarbeiteten Berichten zu den Daten wechseln:

- Originale Daten: Zeigt relevante Informationen über die originalen AIS-Daten

- Bereinigte Daten: Zeigt genau wie bei der Ansicht davor relevante Informationen übe die bereinigten Daten. zusätzlich dazu werden hier die bereinigten Daten ins Verhältnis mit den Originalen gesetzt

- Vergleichsansicht: Stellt die originalen und bereinigten Daten gegenüber und hebt Unterschiede hervor.

### Ausblick auf die Bedienung des zukünftigen UIs:
TODO


## 📂 Projektstruktur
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
(Passe diese Struktur an dein Projekt an)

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


## 🧑‍💻 Autoren
[David Zeplin](https://collaborating.tuhh.de/cam4012)
[Marvin Heydorn](https://collaborating.tuhh.de/cma0654)
[Lennart Brandin](https://collaborating.tuhh.de/cdw7868)

## 📜 Lizenz
TODO

## 🐛 Fehlerbehebung   TODO: COmmon Fehler sammeln und Lösungen finden
### Problem: Docker Container startet nicht oder bricht mit Fehlern ab.
### Lösung:

- Überprüfe die Docker-Logs für spezifische Fehlermeldungen (docker logs <container_name_or_id>).

- Stelle sicher, dass Docker Desktop korrekt läuft und genügend Ressourcen zugewiesen hat (RAM, CPU, Speicher).

- Versuche, den Build-Cache zu löschen und neu zu bauen: docker-compose build --no-cache (falls docker-compose verwendet wird) oder docker build --no-cache -t <image_name> ..

- Radikale Lösung (Achtung!): docker system prune -a löscht alle ungenutzten Docker-Ressourcen (Container, Images, Netzwerke, Volumes). Dies kann Speicherplatz freigeben, löscht aber auch möglicherweise benötigte, aber aktuell nicht laufende Container/Images. Danach den Build-Prozess neu starten.

### Problem: http://localhost:8080 ist nicht erreichbar oder zeigt "Seite nicht gefunden".
### Lösung:

- Stelle sicher, dass der Docker-Container erfolgreich gestartet ist und läuft (docker ps).

- Überprüfe die Container-Logs (docker logs <nginx_container_name_or_id>), ob der Nginx-Server korrekt gestartet wurde und auf Port 80 lauscht (intern im Container).

- Wichtig: Stelle sicher, dass keine andere Anwendung auf deinem Host-System Port 8080 blockiert. Du kannst versuchen, den Port in der docker-compose.yml oder im docker run Befehl zu ändern (z.B. -p 8081:80) und dann http://localhost:8081 aufzurufen.

- Warte, bis der initiale Datenverarbeitungsprozess abgeschlossen ist (siehe Hinweis zur Dauer). Der Webserver startet möglicherweise erst danach vollständig.

### Problem: Die Datenverarbeitung dauert extrem lange.
### Lösung:

- Dies kann beim ersten Start normal sein, besonders bei großen Datensätzen. Siehe den Hinweis unter "Erste Schritte".

- Überprüfe die Systemauslastung (CPU, RAM, Festplatten-I/O). Ggf. Docker mehr Ressourcen zuweisen.

- Für Entwicklungszwecke: Erwäge, mit einem kleineren Subset der Daten zu arbeiten, um Iterationszeiten zu verkürzen.

### Tipp: Um zu sehen, welche Docker-Container laufen:

```bash
docker ps
```
### Tipp: Um alle Docker-Container (auch gestoppte) zu sehen:

```bash
docker ps -a
```

### Tipp: Um in einen laufenden Container hineinzuschauen (z.B. für Debugging):

```bash
docker exec -it <container_name_or_id> /bin/bash  # Oder /bin/sh
```


2. **Screenshots/GIFs einfügen:** Wo "[Kreativer Vorschlag: ... Screenshot ...]" steht, füge die entsprechenden visuellen Elemente ein. Speichere diese am besten in einem Unterordner im Repository (z.B. `docs/images/`) und verlinke sie relativ.
3. **Projektstruktur anpassen:** Überprüfe und korrigiere die `Projektstruktur`, damit sie exakt dein Projekt widerspiegelt.
4. **Befehle verifizieren:** Stelle sicher, dass die `docker`-Befehle korrekt für dein Setup sind.
5. **Inhaltliche Anpassungen:** Lies jeden Abschnitt sorgfältig durch und passe den Inhalt an die spezifischen Details und den Fortschritt deines Projekts an.
6. **Logo/Banner:** Falls gewünscht, erstelle und füge ein Logo oder Banner hinzu.
