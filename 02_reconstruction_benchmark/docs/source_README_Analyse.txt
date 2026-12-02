NIMBUS – JOURNAL-ANALYSE 20×5 | 25 PIPELINES | ALLE ACHT METRIKEN
====================================================================

Das Notebook wurde vollständig auf den echten Ergebnis-Exports der abgeschlossenen
100-Dateien-Studie (20 je Datensatz) ausgeführt. KEINE neuen Preprocessing-Läufe.

INHALT
- NIMBUS_Journal_Auswertung_20x5_AUSGEFUEHRT.ipynb (ausgeführter Code samt Abbildungen)
- ERGEBNISPROTOKOLL.md (Methodik, Befunde, Abbildungsindex)
- data/ (CSV-Roh-Ergebnisexporte dieser Auswertung, gzip-komprimiert)
- results/tables/ (40 statistische CSV-Tabellen, einschließlich 25-Pipeline-Profile)
- results/figures/ (58 Gesamtfiguren)
- results/figures/pipeline_profiles_25/ (25 Einzel-Steckbriefe, P01–P25)
- DATA_PROVENANCE_SHA256.json (Prüfsummen der Ausgangstabellen)

START
1. ZIP vollständig in einen eigenen Ordner entpacken.
2. Die ausgeführte .ipynb-Datei mit VS Code/Jupyter öffnen.
3. Die Ergebnisse sind bereits im Notebook sichtbar. Ein erneutes 'Run All'
   rechnet nur Statistik und Abbildungen; KEINE 25 Preprocessing-Pipelines.
4. Für erneute Ausführung benötigt: numpy, pandas, matplotlib, seaborn,
   scipy, statsmodels, IPython, nbformat und optional tabulate für Markdown-Tabellen.

WICHTIGE INTERPRETATIONSGRENZEN
- Stichprobe nicht zufällig, sondern deterministische Verteilung über Dateilisten.
- Maximal 3.000 Samples je Aufzeichnung, 100 Dateien, 5 Datensätze, 3 Masken.
- Alle 25 Pipelines für alle 8 Delta-Metriken; nur P07–P25 für Rekonstruktions-RMSE.
- RMSE (XY 2D) und (X/Y 1D) nie als absolute Zahlen mischen.
- Ausreißer 0,20 bezeichnet Amplitude, nicht 20 % kontaminierte Punkte.
- Teilnehmerabhängigkeit und Datasetversionen müssen für das Manuskript offengelegt werden.
- KL und Shannon sind in dieser Implementierung deterministisch redundant.

Diese Daten zeigen keine kausale Überlegenheit einer Pipeline und keine
kalibrationsbasierte Gaze-Accuracy. Die Auswertung ist explorativ.
