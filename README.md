# HPC'ye ilk adım: çiçek sınıflandırma

**Türkçe** · [English](README.en.md) · [Deutsch](README.de.md)

![Kodun gönderilmesinden gülün tanınmasına kadar dört adım](gorseller/kapak-tr.gif)

Süper bilgisayarı (HPC) ilk kez kullananlar için, VPN kurulumundan kendi fotoğrafınızı modele sormaya kadar adım adım bir rehber. Model beş çiçeği tanıyor: papatya, karahindiba, gül, ayçiçeği ve lale.

**Sonuç:** Daha önce görmediği 551 fotoğrafta **%94,7 doğruluk**. Eğitim, tek bir Tesla V100 üzerinde 43 saniye sürdü.

![Eğitim kaybı, doğrulama başarısı ve karışıklık matrisi](gorseller/sonuc.png)

> Bu kişisel bir rehberdir. Adımlar TRUBA'da denendi, TÜBİTAK ULAKBİM ile bağlantısı yoktur ve resmi belge değildir. Adresler, kuyruklar ve sınırlar Ocak 2027 itibarıyla yazıldı. Güncel bilgi için [docs.truba.gov.tr](https://docs.truba.gov.tr) adresine bakın.

## Başlamadan önce

- TRUBA kullanıcı adı ve şifresi
- Windows 10 veya 11 (Linux ve macOS'ta `ssh` komutları aynıdır)

**İki önemli kural**

1. Giriş sunucusunda (`arf-ui`) hesaplama çalıştırmayın, hesabınız askıya alınabilir. Her iş `sbatch` ile kuyruğa gider.
2. Şifrenizi kimseyle paylaşmayın ve ilk girişte değiştirin.

## Dosyalar

| Dosya | Ne yapar? |
|---|---|
| `test.slurm` | GPU'ya erişebildiğinizi gösterir |
| `egitim.py`, `egitim.slurm` | Modeli eğitir, grafikleri çizer |
| `tahmin.py`, `tahmin.slurm` | Kendi fotoğraflarınızı modele sorar |

Üç `.slurm` dosyasında da `KULLANICI_ADINIZ` yazan yere kendi TRUBA kullanıcı adınızı yazın.

Dosyaları indirmek için bu sayfada **Code → Download ZIP** deyin veya şunu çalıştırın:

```
git clone https://github.com/SevdanurGENC/hpc-first-step.git
```

## 1. VPN'e bağlanın

1. [OpenVPN Community](https://openvpn.net/community/) sürümünü kurun.
2. [TRUBA'nın Windows sayfasından](https://docs.truba.gov.tr/2-temel_bilgiler/openvpn_installation/windows_openvpn.html) `TRUBA-genel.ovpn` dosyasını indirin. Adı `.txt` ile bitiyorsa `.ovpn` yapın.
3. Saatin yanındaki OpenVPN simgesine sağ tıklayıp **Import file** ile dosyayı ekleyin.
4. **Connect** deyip TRUBA kullanıcı adınız ve şifrenizle girin. Simge yeşil olmalı.

## 2. TRUBA'ya girin

PowerShell'i açın:

```
ssh KULLANICI_ADINIZ@172.16.6.11
```

İlk bağlantıda sorulan soruya `yes` deyin. Şifre yazılırken ekranda hiçbir şey görünmez, bu normaldir. Girdikten sonra `passwd` ile şifrenizi değiştirin.

## 3. Proje klasörünü hazırlayın

```
mkdir -p /arf/scratch/$USER/goruntu
cd /arf/scratch/$USER/goruntu
```

Bu depodaki `.py` ve `.slurm` dosyalarını buraya kopyalayın. Fareyle taşımak için [WinSCP](https://winscp.net) kullanabilirsiniz: SFTP, sunucu `172.16.6.11`, port 22. Klasöre **Ctrl+O** ile doğrudan gidin.

`/arf/scratch` altındaki dosyalar en fazla 30 gün tutulur ve yedeklenmez.

## 4. İlk iş: GPU testi

```
sbatch test.slurm
squeue -u $USER
```

`PD` sırada bekliyor, `R` çalışıyor demektir. Liste boşalınca:

```
cat test-*.out
```

Tabloda `Tesla V100` görüyorsanız hazırsınız.

## 5. Veriyi ve hazır modeli indirin

```
wget https://storage.googleapis.com/download.tensorflow.org/example_images/flower_photos.tgz
wget https://download.pytorch.org/models/resnet18-f37072fd.pth
tar xzf flower_photos.tgz
```

Komutları tek tek çalıştırın. Fotoğrafların lisans bilgisi `flower_photos/LICENSE.txt` dosyasındadır.

## 6. Modeli eğitin

```
sbatch egitim.slurm
```

İş numarasını not edin. Başlayınca ilerlemeyi izleyin:

```
cat egitim-IS_NUMARASI.out
```

Denemede sonuç, iş gönderildikten yaklaşık 34 dakika sonra geldi. İş sıradayken bilgisayarınızı kapatabilirsiniz.

| Tur | Kayıp | Doğrulama |
|---|---|---|
| 1 | 0,509 | %91,3 |
| 2 | 0,158 | %92,9 |
| 3 | 0,085 | %93,3 |
| 4 | 0,051 | %93,5 |
| 5 | 0,038 | %93,6 |
| 6 | 0,032 | %93,3 |
| 7 | 0,019 | %93,1 |
| 8 | 0,021 | %93,6 |

Dördüncü turdan sonra kayıp düşmeye devam etti, doğrulama ise yerinde kaldı. Bu, modelin eğitim fotoğraflarını ezberlemeye başladığını gösterir. Kod bu yüzden doğrulama başarısı en yüksek olan hali saklar.

Test hatalarının 7'si gül ile lale, 6'sı papatya ile karahindiba arasındaydı.

## 7. Kendi fotoğrafınızı sorun

1. `goruntu` içinde `fotograflarim` adlı bir klasör açın.
2. JPG veya PNG fotoğraflarınızı içine koyun.
3. `sbatch tahmin.slurm` deyin.

Sonuç `tahmin.png` dosyasına çizilir:

![Gül fotoğrafı için tahmin: gül yüzde 94,2](gorseller/tahmin.png)

Model "bilmiyorum" diyemez. Çiçek olmayan bir fotoğrafta bile beş sınıftan birini seçer.

## 8. Sonuçları bilgisayarınıza alın

WinSCP ile sürükleyin veya **kendi bilgisayarınızda** açtığınız PowerShell'de:

```
scp KULLANICI_ADINIZ@172.16.6.11:/arf/scratch/KULLANICI_ADINIZ/goruntu/sonuc.png $HOME\Downloads
```

## Sık karşılaşılan sorunlar

| Belirti | Olası neden | Çözüm |
|---|---|---|
| `Connection timed out` | VPN kapalı veya kopmuş | VPN'i yeniden bağlayın |
| `No such file or directory` (`.out` dosyası için) | İş henüz başlamadı | `squeue -u $USER` ile bakın |
| İndirme `0% stalled` durumunda kalıyor | VPN büyük paketleri geçiremiyor olabilir | Aşağıdaki VPN ayarını deneyin |
| `scp` sonrası `>` çıkıyor | Komut TRUBA penceresine yapıştırıldı | Ctrl+C, sonra kendi bilgisayarınızda çalıştırın |
| WinSCP klasörde donuyor | `/arf/home/` gibi çok kalabalık bir klasör veya VPN sorunu | Ctrl+O ile kendi klasörünüze gidin |
| Aynı iş iki kez gönderildi | Komut iki kez çalıştı | `scancel IS_NUMARASI` |

**VPN ayarı:** OpenVPN simgesi → **Edit Config**. Dosyanın en başına şu satırı ekleyip yeniden bağlanın:

```
mssfix 1200
```

Denemede indirme sorununu çözdü, her bağlantıda gerekmez. Satırı silince eski haline döner.

## Kendi verinizle deneyin

Her sınıf için bir klasör açın, `egitim.py` içindeki iki `flower_photos` yazısını kendi klasörünüzün adıyla değiştirin. `tahmin.py` içindeki `SINIFLAR` listesini de klasör adlarının alfabetik sırasına göre güncelleyin.

## Lisans

Kod [MIT lisansı](LICENSE) ile paylaşılır. Çiçek veri setinin ve ResNet18 modelinin kendi lisansları vardır.

Hazırlayan: [Sevdanur Genç](https://www.sevdanurgenc.com)
