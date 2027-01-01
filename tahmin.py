"""fotograflarim klasorundeki fotograflara bakip cicegin turunu tahmin eder."""
from pathlib import Path
import torch
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageOps
from torch import nn
from torchvision import models, transforms

# Sira, egitimdeki klasor sirasiyla ayni olmali
SINIFLAR = ["Papatya", "Karahindiba", "Gül", "Ayçiçeği", "Lale"]
KLASOR = Path("fotograflarim")
UZANTILAR = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
EN_FAZLA = 12

cihaz = "cuda" if torch.cuda.is_available() else "cpu"
model = models.resnet18()
model.fc = nn.Linear(model.fc.in_features, len(SINIFLAR))
model.load_state_dict(torch.load("en_iyi_model.pth", map_location="cpu"))
model = model.to(cihaz).eval()

hazirla = transforms.Compose([
    transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])

if not KLASOR.is_dir():
    raise SystemExit("HATA: 'fotograflarim' klasoru yok. WinSCP ile olusturup fotograflari icine koyun.")

sonuclar = []
for yol in sorted(KLASOR.iterdir()):
    if not yol.is_file():
        continue
    if yol.suffix.lower() not in UZANTILAR:
        print(f"ATLANDI: {yol.name} (JPG veya PNG olmali)")
        continue
    try:
        resim = ImageOps.exif_transpose(Image.open(yol)).convert("RGB")
    except Exception as hata:
        print(f"ACILAMADI: {yol.name} ({type(hata).__name__})")
        continue
    with torch.no_grad():
        olasilik = model(hazirla(resim).unsqueeze(0).to(cihaz)).softmax(1)[0].cpu() * 100
    en_iyi = int(olasilik.argmax())
    print(f"\n{yol.name}  ->  {SINIFLAR[en_iyi].upper()} (%{olasilik[en_iyi]:.1f})")
    for i in olasilik.argsort(descending=True).tolist():
        print(f"   {SINIFLAR[i]:<12} %{olasilik[i]:5.1f}")
    resim.thumbnail((600, 600))
    sonuclar.append((yol.name, resim, olasilik.tolist(), en_iyi))

if not sonuclar:
    raise SystemExit("HATA: 'fotograflarim' klasorunde okunabilen JPG veya PNG yok.")

goster = sonuclar[:EN_FAZLA]
fig, eksen = plt.subplots(len(goster), 2, figsize=(11, 4 * len(goster)), squeeze=False)
for (ad, resim, olasilik, en_iyi), (sol, sag) in zip(goster, eksen):
    sol.imshow(resim)
    sol.axis("off")
    sol.set_title(ad if len(ad) < 40 else ad[:37] + "...", fontsize=10)
    renk = ["#2e7d32" if i == en_iyi else "#c5cfc6" for i in range(len(SINIFLAR))]
    cubuk = sag.barh(SINIFLAR, olasilik, color=renk)
    sag.bar_label(cubuk, fmt="%%%.1f", padding=4)
    sag.set_xlim(0, 115)
    sag.set_xticks([])
    sag.invert_yaxis()
    sag.spines[["top", "right", "bottom"]].set_visible(False)
    sag.set_title(f"Tahmin: {SINIFLAR[en_iyi]}", fontweight="bold")
plt.tight_layout()
plt.savefig("tahmin.png", dpi=110)
if len(sonuclar) > EN_FAZLA:
    print(f"\nNot: resimde ilk {EN_FAZLA} fotograf var, hepsi yukarida yaziyor.")
print("\nBitti: tahmin.png kaydedildi")
