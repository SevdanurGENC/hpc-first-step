# A first step into HPC: flower classification

[Türkçe](README.md) · **English** · [Deutsch](README.de.md)

![Four steps, from submitting the code to recognising a rose](gorseller/kapak-en.gif)

A step-by-step guide for first-time supercomputer (HPC) users, from setting up the VPN to asking the model about your own photo. The model recognises five flowers: daisy, dandelion, rose, sunflower and tulip.

**Result:** **94.7% accuracy** on 551 photos it had never seen. Training took 43 seconds on a single Tesla V100.

![Training loss, validation accuracy and confusion matrix, with Turkish labels](gorseller/sonuc.png)

> This is a personal guide. The steps were tested on TRUBA, the HPC centre of TÜBİTAK ULAKBİM in Türkiye. It is not affiliated with TÜBİTAK ULAKBİM and is not an official document. Addresses, queues and limits are as of January 2027. For current information see [docs.truba.gov.tr](https://docs.truba.gov.tr) (in Turkish).

## Before you start

- A TRUBA username and password
- Windows 10 or 11 (the `ssh` commands are the same on Linux and macOS)

**Two important rules**

1. Do not run calculations on the login server (`arf-ui`), or your account may be suspended. Every job goes to the queue with `sbatch`.
2. Never share your password, and change it the first time you log in.

## Files

| File | What does it do? |
|---|---|
| `test.slurm` | Shows that you can reach a GPU |
| `egitim.py`, `egitim.slurm` | Trains the model and draws the charts |
| `tahmin.py`, `tahmin.slurm` | Asks the model about your own photos |

In all three `.slurm` files, replace `KULLANICI_ADINIZ` with your own TRUBA username.

File names, variables and messages are in Turkish: *egitim* = training, *tahmin* = prediction, *dogrulama* = validation, *kayip* = loss, *sonuc* = result.

To get the files, choose **Code → Download ZIP** on this page or run:

```
git clone https://github.com/SevdanurGENC/hpc-first-step.git
```

## 1. Connect to the VPN

1. Install [OpenVPN Community](https://openvpn.net/community/).
2. Download `TRUBA-genel.ovpn` from [TRUBA's Windows page](https://docs.truba.gov.tr/2-temel_bilgiler/openvpn_installation/windows_openvpn.html). If its name ends in `.txt`, change it to `.ovpn`.
3. Right-click the OpenVPN icon near the clock and add the file with **Import file**.
4. Choose **Connect** and sign in with your TRUBA username and password. The icon should turn green.

## 2. Log in to TRUBA

Open PowerShell:

```
ssh YOUR_USERNAME@172.16.6.11
```

Answer `yes` to the question on your first connection. Nothing appears while you type the password, which is normal. Once you are in, change your password with `passwd`.

## 3. Prepare the project folder

```
mkdir -p /arf/scratch/$USER/goruntu
cd /arf/scratch/$USER/goruntu
```

Copy the `.py` and `.slurm` files from this repository here. To move them with the mouse, use [WinSCP](https://winscp.net): SFTP, server `172.16.6.11`, port 22. Go straight to the folder with **Ctrl+O**.

Files under `/arf/scratch` are kept for 30 days at most and are not backed up.

## 4. First job: the GPU test

```
sbatch test.slurm
squeue -u $USER
```

`PD` means waiting and `R` means running. When the list is empty:

```
cat test-*.out
```

If you see `Tesla V100` in the table, you are ready.

## 5. Download the data and the ready-made model

```
wget https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz
wget https://download.pytorch.org/models/resnet18-f37072fd.pth
tar xzf flower_photos.tgz
```

Run the commands one at a time. Licence details for the photos are in `flower_photos/LICENSE.txt`.

## 6. Train the model

```
sbatch egitim.slurm
```

Note the job number. Once the job starts, follow its progress:

```
cat egitim-JOB_NUMBER.out
```

In the test run, the result arrived about 34 minutes after the job was sent. You can switch your computer off while the job waits.

| Round | Loss | Validation |
|---|---|---|
| 1 | 0.509 | 91.3% |
| 2 | 0.158 | 92.9% |
| 3 | 0.085 | 93.3% |
| 4 | 0.051 | 93.5% |
| 5 | 0.038 | 93.6% |
| 6 | 0.032 | 93.3% |
| 7 | 0.019 | 93.1% |
| 8 | 0.021 | 93.6% |

After the fourth round the loss kept falling while validation stayed level. This shows that the model was starting to memorise the training photos, so the code keeps the version with the best validation accuracy.

Of the test mistakes, 7 were between roses and tulips and 6 between daisies and dandelions.

## 7. Ask about your own photo

1. Create a folder called `fotograflarim` ("my photos") inside `goruntu`.
2. Put your JPG or PNG photos in it.
3. Run `sbatch tahmin.slurm`.

The result is drawn in `tahmin.png`. *Gül* is Turkish for rose:

![Prediction for a rose photo: rose, 94.2 percent](gorseller/tahmin.png)

The model cannot say "I don't know". Even for a photo with no flower in it, it picks one of the five classes.

## 8. Bring the results home

Drag them over with WinSCP, or run this in a PowerShell window **on your own computer**:

```
scp YOUR_USERNAME@172.16.6.11:/arf/scratch/YOUR_USERNAME/goruntu/sonuc.png $HOME\Downloads
```

## Common problems

| Symptom | Likely cause | Fix |
|---|---|---|
| `Connection timed out` | The VPN is off or has dropped | Reconnect the VPN |
| `No such file or directory` (for the `.out` file) | The job has not started yet | Check with `squeue -u $USER` |
| A download stays at `0% stalled` | The VPN may not be passing large packets | Try the VPN setting below |
| `>` appears after `scp` | The command was pasted into the TRUBA window | Ctrl+C, then run it on your own computer |
| WinSCP freezes in a folder | A very crowded folder such as `/arf/home/`, or a VPN problem | Go to your own folder with Ctrl+O |
| The same job was sent twice | The command ran twice | `scancel JOB_NUMBER` |

**VPN setting:** OpenVPN icon → **Edit Config**. Add this line at the very top of the file and reconnect:

```
mssfix 1200
```

It solved the download problem in the test run, but not every connection needs it. Delete the line to go back.

## Try it with your own data

Create one folder per class and replace both `flower_photos` entries in `egitim.py` with the name of your own folder. Also update the `SINIFLAR` (classes) list in `tahmin.py` to follow the alphabetical order of your class folders.

## Licence

The code is shared under the [MIT licence](LICENSE). The flower dataset and the ResNet18 model have their own licences.

By [Sevdanur Genç](https://www.sevdanurgenc.com)
