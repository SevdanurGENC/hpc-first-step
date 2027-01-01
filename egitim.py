"""Cicek fotograflarini siniflandiran ResNet18 modelini egitir (transfer ogrenme)."""
import time, torch, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from torch import nn
from torch.utils.data import DataLoader, Subset
from torchvision import datasets, transforms, models
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, ConfusionMatrixDisplay

torch.manual_seed(42)
EPOCH = 8
norm = transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
tf_egitim = transforms.Compose([transforms.RandomResizedCrop(224, scale=(0.6, 1.0)),
    transforms.RandomHorizontalFlip(), transforms.ToTensor(), norm])
tf_test = transforms.Compose([transforms.Resize(256), transforms.CenterCrop(224),
    transforms.ToTensor(), norm])

d_egitim = datasets.ImageFolder("flower_photos", tf_egitim)
d_test = datasets.ImageFolder("flower_photos", tf_test)
siniflar, y = d_egitim.classes, np.array(d_egitim.targets)
i_egitim, kalan = train_test_split(np.arange(len(y)), test_size=0.3, stratify=y, random_state=42)
i_dog, i_test = train_test_split(kalan, test_size=0.5, stratify=y[kalan], random_state=42)
print("Siniflar:", siniflar)
print("Egitim/dogrulama/test:", len(i_egitim), len(i_dog), len(i_test), flush=True)

egitim = DataLoader(Subset(d_egitim, i_egitim), 64, shuffle=True, num_workers=8)
dogrulama = DataLoader(Subset(d_test, i_dog), 64, num_workers=8)
test = DataLoader(Subset(d_test, i_test), 64, num_workers=8)

model = models.resnet18()
model.load_state_dict(torch.load("resnet18-f37072fd.pth", map_location="cpu"))
model.fc = nn.Linear(model.fc.in_features, len(siniflar))
model = model.cuda()
kayip_fn = nn.CrossEntropyLoss()
opt = torch.optim.AdamW(model.parameters(), lr=1e-4)

def tahmin(yukleyici):
    model.eval()
    g, t = [], []
    with torch.no_grad():
        for x, e in yukleyici:
            t.append(model(x.cuda()).argmax(1).cpu())
            g.append(e)
    return torch.cat(g).numpy(), torch.cat(t).numpy()

kayiplar, basarilar, en_iyi = [], [], 0
for ep in range(1, EPOCH + 1):
    t0, toplam = time.time(), 0
    model.train()
    for x, e in egitim:
        x, e = x.cuda(), e.cuda()
        opt.zero_grad()
        kayip = kayip_fn(model(x), e)
        kayip.backward()
        opt.step()
        toplam += kayip.item() * len(e)
    g, t = tahmin(dogrulama)
    kayiplar.append(toplam / len(i_egitim))
    basarilar.append((g == t).mean() * 100)
    if basarilar[-1] > en_iyi:
        en_iyi = basarilar[-1]
        torch.save(model.state_dict(), "en_iyi_model.pth")
    print(f"Epoch {ep}/{EPOCH} | kayip {kayiplar[-1]:.3f} | dogrulama %{basarilar[-1]:.1f} | {time.time()-t0:.0f} sn", flush=True)

model.load_state_dict(torch.load("en_iyi_model.pth"))
g, t = tahmin(test)
print(f"\nTEST BASARISI: %{(g == t).mean() * 100:.1f}\n")
print(classification_report(g, t, target_names=siniflar))

fig, ax = plt.subplots(1, 3, figsize=(18, 5))
ax[0].plot(range(1, EPOCH + 1), kayiplar, marker="o")
ax[0].set(title="Egitim kaybi", xlabel="Epoch")
ax[1].plot(range(1, EPOCH + 1), basarilar, marker="o")
ax[1].set(title="Dogrulama basarisi (%)", xlabel="Epoch")
ConfusionMatrixDisplay.from_predictions(g, t, display_labels=siniflar, ax=ax[2], cmap="Blues", colorbar=False, xticks_rotation=45)
ax[2].set(title="Test: karisiklik matrisi", xlabel="Tahmin", ylabel="Gercek")
plt.tight_layout()
plt.savefig("sonuc.png", dpi=130)
print("Bitti: sonuc.png kaydedildi")
