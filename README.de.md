# Der erste Schritt ins HPC: Blumen erkennen

[Türkçe](README.md) · [English](README.en.md) · **Deutsch**

![Vier Schritte vom Absenden des Codes bis zur erkannten Rose, Beschriftung auf Englisch](gorseller/kapak-en.gif)

Eine Schritt-für-Schritt-Anleitung für alle, die zum ersten Mal einen Supercomputer (HPC) benutzen: von der VPN-Einrichtung bis zur Vorhersage für Ihr eigenes Foto. Das Modell erkennt fünf Blumen: Gänseblümchen, Löwenzahn, Rose, Sonnenblume und Tulpe.

**Ergebnis:** **94,7 % Genauigkeit** bei 551 Fotos, die das Modell noch nie gesehen hatte. Das Training dauerte 43 Sekunden auf einer einzigen Tesla V100.

![Trainingsverlust, Validierungsgenauigkeit und Konfusionsmatrix, Beschriftung auf Türkisch](gorseller/sonuc.png)

> Dies ist eine persönliche Anleitung. Die Schritte wurden auf TRUBA getestet, dem HPC-Zentrum von TÜBİTAK ULAKBİM in der Türkei. Es besteht keine Verbindung zu TÜBİTAK ULAKBİM, und dies ist kein offizielles Dokument. Adressen, Warteschlangen und Grenzwerte entsprechen dem Stand von Januar 2027. Aktuelle Informationen finden Sie unter [docs.truba.gov.tr](https://docs.truba.gov.tr) (auf Türkisch).

## Bevor Sie beginnen

- TRUBA-Benutzername und Passwort
- Windows 10 oder 11 (die `ssh`-Befehle sind unter Linux und macOS gleich)

**Zwei wichtige Regeln**

1. Führen Sie auf dem Login-Server (`arf-ui`) keine Berechnungen aus, sonst kann Ihr Konto gesperrt werden. Jeder Job geht mit `sbatch` in die Warteschlange.
2. Geben Sie Ihr Passwort niemals weiter und ändern Sie es bei der ersten Anmeldung.

## Dateien

| Datei | Wozu dient sie? |
|---|---|
| `test.slurm` | Zeigt, dass Sie eine GPU erreichen |
| `egitim.py`, `egitim.slurm` | Trainiert das Modell und zeichnet die Diagramme |
| `tahmin.py`, `tahmin.slurm` | Wendet das Modell auf Ihre eigenen Fotos an |

Ersetzen Sie in allen drei `.slurm`-Dateien `KULLANICI_ADINIZ` durch Ihren eigenen TRUBA-Benutzernamen.

Dateinamen, Variablen und Meldungen sind auf Türkisch: *egitim* = Training, *tahmin* = Vorhersage, *dogrulama* = Validierung, *kayip* = Verlust, *sonuc* = Ergebnis.

Um die Dateien herunterzuladen, wählen Sie auf dieser Seite **Code → Download ZIP** oder führen Sie Folgendes aus:

```
git clone https://github.com/SevdanurGENC/hpc-first-step.git
```

## 1. Mit dem VPN verbinden

1. Installieren Sie [OpenVPN Community](https://openvpn.net/community/).
2. Laden Sie `TRUBA-genel.ovpn` von der [Windows-Seite von TRUBA](https://docs.truba.gov.tr/2-temel_bilgiler/openvpn_installation/windows_openvpn.html) herunter. Endet der Name auf `.txt`, ändern Sie die Endung in `.ovpn`.
3. Klicken Sie mit der rechten Maustaste auf das OpenVPN-Symbol neben der Uhr und fügen Sie die Datei über **Import file** hinzu.
4. Wählen Sie **Connect** und melden Sie sich mit Ihrem TRUBA-Benutzernamen und Passwort an. Das Symbol sollte grün werden.

## 2. Bei TRUBA anmelden

Öffnen Sie PowerShell:

```
ssh IHR_BENUTZERNAME@172.16.6.11
```

Beantworten Sie die Frage bei der ersten Verbindung mit `yes`. Beim Eintippen des Passworts ist nichts zu sehen, das ist normal. Ändern Sie nach der Anmeldung Ihr Passwort mit `passwd`.

## 3. Projektordner vorbereiten

```
mkdir -p /arf/scratch/$USER/goruntu
cd /arf/scratch/$USER/goruntu
```

Kopieren Sie die `.py`- und `.slurm`-Dateien aus diesem Repository hierher. Mit [WinSCP](https://winscp.net) geht das per Maus: SFTP, Server `172.16.6.11`, Port 22. Mit **Strg+O** gelangen Sie direkt in den Ordner.

Dateien unter `/arf/scratch` bleiben höchstens 30 Tage erhalten und werden nicht gesichert.

## 4. Der erste Job: GPU-Test

```
sbatch test.slurm
squeue -u $USER
```

`PD` bedeutet, dass der Job wartet, `R`, dass er läuft. Sobald die Liste leer ist:

```
cat test-*.out
```

Steht `Tesla V100` in der Tabelle, sind Sie startklar.

## 5. Daten und vortrainiertes Modell herunterladen

```
wget https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz
wget https://download.pytorch.org/models/resnet18-f37072fd.pth
tar xzf flower_photos.tgz
```

Führen Sie die Befehle einzeln nacheinander aus. Die Lizenzangaben zu den Fotos stehen in `flower_photos/LICENSE.txt`.

## 6. Modell trainieren

```
sbatch egitim.slurm
```

Notieren Sie die Jobnummer. Sobald der Job läuft, können Sie den Fortschritt verfolgen:

```
cat egitim-JOBNUMMER.out
```

Im Testlauf lag das Ergebnis etwa 34 Minuten nach dem Absenden vor. Solange der Job wartet, können Sie Ihren Computer ausschalten.

| Durchgang | Verlust | Validierung |
|---|---|---|
| 1 | 0,509 | 91,3 % |
| 2 | 0,158 | 92,9 % |
| 3 | 0,085 | 93,3 % |
| 4 | 0,051 | 93,5 % |
| 5 | 0,038 | 93,6 % |
| 6 | 0,032 | 93,3 % |
| 7 | 0,019 | 93,1 % |
| 8 | 0,021 | 93,6 % |

Nach dem vierten Durchgang sank der Verlust weiter, die Validierungsgenauigkeit blieb aber nahezu gleich. Das zeigt, dass das Modell begann, die Trainingsfotos auswendig zu lernen. Der Code speichert deshalb die Version mit der besten Validierungsgenauigkeit.

Von den Testfehlern betrafen 7 Rosen und Tulpen sowie 6 Gänseblümchen und Löwenzahn.

## 7. Eigene Fotos testen

1. Legen Sie in `goruntu` einen Ordner namens `fotograflarim` („meine Fotos“) an.
2. Legen Sie Ihre JPG- oder PNG-Fotos hinein.
3. Führen Sie `sbatch tahmin.slurm` aus.

Das Ergebnis wird in `tahmin.png` gezeichnet. *Gül* ist das türkische Wort für Rose:

![Vorhersage für ein Rosenfoto: Rose, 94,2 Prozent](gorseller/tahmin.png)

Das Modell kann nicht „Ich weiß es nicht“ sagen. Selbst bei einem Foto ohne Blume wählt es eine der fünf Klassen.

## 8. Ergebnisse auf den eigenen Computer holen

Ziehen Sie die Dateien mit WinSCP herüber oder führen Sie dies in einem PowerShell-Fenster **auf Ihrem eigenen Computer** aus:

```
scp IHR_BENUTZERNAME@172.16.6.11:/arf/scratch/IHR_BENUTZERNAME/goruntu/sonuc.png $HOME\Downloads
```

## Häufige Probleme

| Symptom | Mögliche Ursache | Lösung |
|---|---|---|
| `Connection timed out` | Das VPN ist aus oder wurde getrennt | VPN neu verbinden |
| `No such file or directory` (bei der `.out`-Datei) | Der Job hat noch nicht begonnen | Mit `squeue -u $USER` nachsehen |
| Der Download bleibt bei `0% stalled` stehen | Das VPN lässt große Pakete eventuell nicht durch | Die VPN-Einstellung unten ausprobieren |
| Nach `scp` erscheint `>` | Der Befehl wurde in das TRUBA-Fenster eingefügt | Strg+C, dann auf dem eigenen Computer ausführen |
| WinSCP hängt in einem Ordner | Ein sehr voller Ordner wie `/arf/home/` oder ein VPN-Problem | Mit Strg+O in den eigenen Ordner wechseln |
| Derselbe Job wurde zweimal gesendet | Der Befehl wurde zweimal ausgeführt | `scancel JOBNUMMER` |

**VPN-Einstellung:** OpenVPN-Symbol → **Edit Config**. Fügen Sie ganz oben in der Datei diese Zeile ein und verbinden Sie sich neu:

```
mssfix 1200
```

Im Testlauf löste das das Download-Problem, es ist aber nicht bei jeder Verbindung nötig. Löschen Sie die Zeile, um die Änderung rückgängig zu machen.

## Mit eigenen Daten ausprobieren

Legen Sie für jede Klasse einen Ordner an und ersetzen Sie in `egitim.py` beide Einträge `flower_photos` durch den Namen Ihres eigenen Ordners. Passen Sie außerdem die Liste `SINIFLAR` (Klassen) in `tahmin.py` an die alphabetische Reihenfolge Ihrer Klassenordner an.

## Lizenz

Der Code steht unter der [MIT-Lizenz](LICENSE). Der Blumendatensatz und das ResNet18-Modell haben eigene Lizenzen.

Von [Sevdanur Genç](https://www.sevdanurgenc.com)
