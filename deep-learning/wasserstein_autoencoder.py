"""
WASSERSTEIN AUTOENCODER (WAE-MMD) — Theory, MMD loss, Training, Sampling
Standalone: downloads FashionMNIST into ./data on first run.

Paper: Tolstikhin, Bousquet, Gelly, Schölkopf, "Wasserstein Auto-Encoders", ICLR 2018
       https://arxiv.org/abs/1711.01558
"""

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.datasets import FashionMNIST
from torchvision.transforms import ToTensor
import matplotlib.pyplot as plt

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0)

# =====================================================================
# 1. Theory in a nutshell
# =====================================================================

# Problem with a plain AE as a GENERATIVE model:
#   the latent codes z can end up anywhere, in any shape. If you sample a
#   random z, it probably lands in an "empty" region -> decoder outputs garbage.
#
# Fix: pick a PRIOR P_Z you can sample from (usually N(0, I)) and force the
# codes to follow it. Then:  z ~ N(0, I)  ->  decoder(z)  =  new image.
#
# VAE does this per sample: KL term pushes EVERY q(z|x) towards N(0, I).
#   -> codes of different inputs overlap, the decoder can't tell them apart
#      well, reconstructions/samples tend to be blurry.
#
# WAE does it on AGGREGATE: only the distribution of ALL encoded training
# codes, Q_Z, must match P_Z. Individual codes stay separate and the encoder
# can be deterministic (a plain encoder, like a normal AE).
#
#   WAE loss  =  reconstruction cost  +  λ · D(Q_Z, P_Z)
#                ||x − decoder(encoder(x))||²     distance between "cloud of
#                                                 encoded z" and "cloud of prior z"
#
# Why "Wasserstein": the paper derives this objective as a relaxed form of
# the optimal-transport (Wasserstein) distance between the data distribution
# and the model's distribution. You don't compute a Wasserstein distance
# anywhere in the code — the name comes from where the loss comes from.
#
# Two choices for D(Q_Z, P_Z):
#   WAE-MMD -> Maximum Mean Discrepancy, kernel-based, no extra network (this file)
#   WAE-GAN -> a discriminator in latent space (adversarial; = adversarial AE)


# =====================================================================
# 2. MMD — comparing two clouds of points
# =====================================================================

# Given samples Z_q (encoded batch) and Z_p (drawn from the prior):
#
#   MMD² = mean k(z_q, z_q')  +  mean k(z_p, z_p')  −  2 · mean k(z_q, z_p)
#          "q-points similar      "p-points similar      "q and p similar
#           to each other"         to each other"         to each other"
#
# k(a, b) is a kernel = similarity score (1 when a == b, -> 0 when far apart).
# If both clouds come from the same distribution, the three terms cancel -> ~0.
#
# Kernel from the paper — inverse multiquadratics (IMQ):
#   k(a, b) = C / (C + ||a − b||²),   with  C = 2 · latent_dim · σ_z²
#   (σ_z² = prior variance, 1 for N(0, I)). Heavy tails -> still gives
#   gradients when the clouds are far apart (an RBF kernel would vanish).
#
# Unbiased estimator: in the within-cloud terms skip the diagonal (a point
# compared with itself always gives k = 1, which tells nothing). Because of
# that, the estimate can be slightly NEGATIVE — that's fine.


def pairwise_sq_dists(a, b):
    # (n, d), (m, d) -> (n, m) matrix of ||a_i − b_j||²
    # (explicit broadcasting; torch.cdist can give NaN gradients at distance 0)
    return (a.unsqueeze(1) - b.unsqueeze(0)).pow(2).sum(-1)


def mmd_imq(z_q, z_p, prior_var=1.0):
    n, d = z_q.shape
    C = 2.0 * d * prior_var
    k_qq = C / (C + pairwise_sq_dists(z_q, z_q))
    k_pp = C / (C + pairwise_sq_dists(z_p, z_p))
    k_qp = C / (C + pairwise_sq_dists(z_q, z_p))

    off_diag = 1.0 - torch.eye(n, device=z_q.device)     # mask out i == j
    within_q = (k_qq * off_diag).sum() / (n * (n - 1))
    within_p = (k_pp * off_diag).sum() / (n * (n - 1))
    cross = k_qp.mean()
    return within_q + within_p - 2 * cross


# Sanity check: same distribution -> ~0, shifted distribution -> clearly > 0
a = torch.randn(500, 8)
b = torch.randn(500, 8)
c = torch.randn(500, 8) + 1.5                   # shifted by 1.5 in every dim
print(f"MMD same dist   : {mmd_imq(a, b).item():.4f}")   # ≈ 0.00
print(f"MMD shifted dist: {mmd_imq(a, c).item():.4f}")   # noticeably larger


# =====================================================================
# 3. Model — a normal (deterministic) autoencoder
# =====================================================================

# Architecture is the same as a plain AE. Everything "Wasserstein" lives in
# the loss. No activation at the encoder's end: z must be able to cover
# the whole real line, like samples from N(0, I).

class WAE(nn.Module):
    def __init__(self, latent_dim=8):
        super().__init__()
        self.latent_dim = latent_dim
        self.encoder = nn.Sequential(
            nn.Linear(784, 256), nn.ReLU(),
            nn.Linear(256, 128), nn.ReLU(),
            nn.Linear(128, latent_dim),         # linear output
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 128), nn.ReLU(),
            nn.Linear(128, 256), nn.ReLU(),
            nn.Linear(256, 784), nn.Sigmoid(),  # pixels in [0, 1]
        )

    def encode(self, x):
        return self.encoder(x)

    def decode(self, z):
        return self.decoder(z)

    def forward(self, x):
        z = self.encode(x)
        return z, self.decode(z)

    @torch.no_grad()
    def sample(self, n):
        z = torch.randn(n, self.latent_dim, device=next(self.parameters()).device)
        return self.decode(z)                   # generation = decode prior samples


# =====================================================================
# 4. Data
# =====================================================================

train_data = FashionMNIST(root="./data", train=True, transform=ToTensor(), download=True)
test_data = FashionMNIST(root="./data", train=False, transform=ToTensor(), download=True)
class_names = train_data.classes                # ['T-shirt/top', 'Trouser', ...]

# MMD is estimated per batch -> batch size matters (too small = noisy MMD)
train_loader = DataLoader(train_data, batch_size=256, shuffle=True, drop_last=True)
test_loader = DataLoader(test_data, batch_size=512, shuffle=False)


# =====================================================================
# 5. Training
# =====================================================================

latent_dim = 8
lam = 10.0                                      # λ: weight of the MMD penalty (paper: 10 on MNIST)
n_epochs = 10

model = WAE(latent_dim).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)


def reconstruction_loss(x_hat, x):
    # Squared L2 per image (SUM over pixels), averaged over the batch.
    # nn.MSELoss() would AVERAGE over pixels too, i.e. divide by 784 —
    # that silently makes λ 784× stronger relative to reconstruction.
    return (x_hat - x).pow(2).sum(dim=1).mean()


for epoch in range(n_epochs):
    model.train()
    rec_hist, mmd_hist = [], []
    for x, _ in train_loader:
        x = x.view(x.size(0), -1).to(device)

        optimizer.zero_grad()
        z, x_hat = model(x)
        z_prior = torch.randn_like(z)           # fresh prior samples every step

        rec = reconstruction_loss(x_hat, x)
        mmd = mmd_imq(z, z_prior)
        loss = rec + lam * mmd

        loss.backward()
        optimizer.step()

        rec_hist.append(rec.item())
        mmd_hist.append(mmd.item())

    # Log the two parts SEPARATELY — the total alone hides which term dominates
    print(f"Epoch {epoch+1:2d} | rec {np.mean(rec_hist):7.3f} | mmd {np.mean(mmd_hist):.4f}")


# =====================================================================
# 6. Did the latent space match the prior?
# =====================================================================

@torch.no_grad()
def encode_all(model, loader):
    model.eval()
    zs, ys = [], []
    for x, y in loader:
        zs.append(model.encode(x.view(x.size(0), -1).to(device)).cpu())
        ys.append(y)
    return torch.cat(zs), torch.cat(ys)

Z, y = encode_all(model, test_loader)
print("latent mean per dim:", Z.mean(0).numpy().round(2))   # want ≈ 0
print("latent std  per dim:", Z.std(0).numpy().round(2))    # want ≈ 1

# Histogram of one latent dim vs the N(0,1) density
plt.hist(Z[:, 0].numpy(), bins=60, density=True, alpha=0.6, label="encoded z[0]")
grid = np.linspace(-4, 4, 200)
plt.plot(grid, np.exp(-grid**2 / 2) / np.sqrt(2 * np.pi), label="N(0, 1)")
plt.legend(); plt.title("Latent dim 0 vs prior")
plt.show()

# 2D view: first two latent dims, coloured by class (labels only for plotting)
plt.figure(figsize=(6, 5))
sc = plt.scatter(Z[:3000, 0], Z[:3000, 1], c=y[:3000], cmap="tab10", s=4, alpha=0.6)
plt.colorbar(sc, ticks=range(10))
plt.title("WAE latent space (dims 0, 1)")
plt.show()
# (for all 8 dims at once: PCA / t-SNE on Z — see dimensionality_reduction.py)


# =====================================================================
# 7. Reconstructions and NEW samples from the prior
# =====================================================================

model.eval()
x, labels = next(iter(test_loader))
with torch.no_grad():
    _, x_hat = model(x[:8].view(8, -1).to(device))
x_hat = x_hat.cpu().view(-1, 28, 28)

fig, axes = plt.subplots(2, 8, figsize=(12, 3))
for i in range(8):
    axes[0, i].imshow(x[i, 0], cmap="gray"); axes[0, i].axis("off")
    axes[0, i].set_title(class_names[labels[i]], fontsize=7)
    axes[1, i].imshow(x_hat[i], cmap="gray"); axes[1, i].axis("off")
plt.suptitle("Original (top) vs reconstruction (bottom)")
plt.show()

samples = model.sample(20).cpu().view(-1, 28, 28)   # z ~ N(0, I) -> decoder
fig, axes = plt.subplots(2, 10, figsize=(15, 3))
for img, ax in zip(samples, axes.reshape(-1)):
    ax.imshow(img, cmap="gray"); ax.axis("off")
plt.suptitle("Generated from random z ~ N(0, I)")
plt.show()

# Interpolation between two real items (smooth if the latent space is well-shaped)
z_a, z_b = Z[0], Z[1]
t = torch.linspace(0, 1, 10).unsqueeze(1)
with torch.no_grad():
    imgs = model.decode(((1 - t) * z_a + t * z_b).to(device)).cpu().view(-1, 28, 28)
fig, axes = plt.subplots(1, 10, figsize=(15, 2))
for img, ax in zip(imgs, axes):
    ax.imshow(img, cmap="gray"); ax.axis("off")
plt.suptitle(f"{class_names[y[0]]} -> {class_names[y[1]]}")
plt.show()


# =====================================================================
# 8. Tuning knobs and what they do
# =====================================================================

# λ too small  -> behaves like a plain AE: sharp reconstructions, but Q_Z
#                 doesn't match the prior -> random samples look broken
# λ too large  -> codes match N(0, I) but carry less information about x
#                 -> blurry reconstructions and samples
# latent_dim   -> too small: blurry; too large: hard to fill N(0, I) evenly
#                 with a finite dataset (paper: 8 for MNIST, 64 for CelebA)
# kernel C     -> scale at which the kernel "sees" differences; the paper's
#                 C = 2·d·σ² ties it to the prior's spread
# batch size   -> MMD is a per-batch estimate; bigger batch = less noisy
#
# The balance rec vs λ·MMD depends on HOW rec is reduced (sum vs mean
# over pixels) — always check the scale of both terms in the logs.
#
# Adam note: multiplying the whole loss by a constant barely changes
# Adam's updates (it divides by the running gradient magnitude), and adding
# a constant changes no gradient at all. So `(C + rec + mmd) / C` trains
# almost exactly like `rec + mmd`. Only the RELATIVE weight λ matters.


# =====================================================================
# 9. AE vs VAE vs WAE — quick comparison
# =====================================================================

#              | encoder        | latent regulariser          | sample new data?
# AE           | deterministic  | none                        | not reliably
# VAE          | stochastic     | KL(q(z|x) || p(z)) per x    | yes (often blurry)
# WAE-MMD      | deterministic  | MMD(Q_Z, P_Z) on aggregate  | yes
# WAE-GAN      | deterministic  | adversarial on aggregate    | yes (harder to train)

torch.save(model.state_dict(), "wae.pt")
