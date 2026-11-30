"""
DIMENSIONALITY REDUCTION — PCA, t-SNE, Autoencoder latent space
Standalone: downloads MNIST into ./data on first run.
"""

import numpy as np
import torch
from torch import nn
from torchvision.datasets import MNIST
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0)

# =====================================================================
# 1. Theory in a nutshell
# =====================================================================

# Goal: map high-dim data (MNIST image = 784 numbers) to few dimensions
# while keeping the structure that matters.
#
# Why:
#   - visualisation (2D/3D plots of embeddings, checking if classes separate)
#   - compression / denoising / faster downstream models
#   - curse of dimensionality: in high dims distances become less informative
#
# PCA (Principal Component Analysis) — LINEAR
#   - finds orthogonal directions (principal components) of max VARIANCE
#   - = eigenvectors of the data's covariance matrix, sorted by eigenvalue
#   - explained_variance_ratio_: share of total variance kept per component
#   - fast, deterministic, preserves GLOBAL structure, invertible
#     (inverse_transform), can transform new data (.transform)
#   - sensitive to feature scale -> standardise features with different units
#
# t-SNE (t-distributed Stochastic Neighbor Embedding) — NON-LINEAR
#   - keeps LOCAL neighbourhoods: points close in high-dim stay close in 2D
#   - perplexity (~5–50) ≈ how many neighbours each point "looks at"
#   - slow (use a few thousand points), stochastic (fix random_state)
#   - for VISUALISATION only: cluster sizes and distances BETWEEN clusters
#     are not meaningful; no .transform for new points
#   - common trick: PCA to ~50 dims first, then t-SNE (faster, less noise)
#
# Autoencoder — NON-LINEAR, learned
#   - the bottleneck z is a learned low-dim representation
#   - a linear AE with MSE loss learns the same subspace as PCA;
#     non-linear activations let it capture curved structure
#   - can encode new data, can decode back (generative-ish)
#
# UMAP (pip install umap-learn): non-linear like t-SNE, faster, keeps more
# global structure, has .transform for new data.


# =====================================================================
# 2. Data: MNIST as a plain (N, 784) matrix
# =====================================================================

mnist = MNIST(root="./data", train=True, download=True)
N = 3000                                        # subset — t-SNE is slow
X = mnist.data[:N].view(N, -1).float().numpy() / 255.0   # (3000, 784) in [0, 1]
y = mnist.targets[:N].numpy()                   # (3000,) labels, ONLY for colouring


def scatter_2d(coords, labels, title):
    plt.figure(figsize=(6, 5))
    sc = plt.scatter(coords[:, 0], coords[:, 1], c=labels, cmap="tab10", s=5, alpha=0.7)
    plt.colorbar(sc, ticks=range(10), label="digit")
    plt.title(title)
    plt.show()


# =====================================================================
# 3. PCA
# =====================================================================

pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)                    # fit on data, return (N, 2)

pca.explained_variance_ratio_                   # e.g. [0.10, 0.07] -> 2D keeps ~17%
pca.components_.shape                           # (2, 784): each row is a direction
print("PCA 2D explained variance:", pca.explained_variance_ratio_.sum().round(3))

scatter_2d(X_pca, y, "PCA (2 components)")

# How many components to keep 95% of variance?
pca95 = PCA(n_components=0.95)                  # float in (0,1) -> variance target
X_95 = pca95.fit_transform(X)
print("Components for 95% variance:", pca95.n_components_)

# Scree plot: cumulative explained variance
pca_full = PCA().fit(X)
plt.plot(np.cumsum(pca_full.explained_variance_ratio_))
plt.xlabel("number of components"); plt.ylabel("cumulative explained variance")
plt.axhline(0.95, ls="--", c="gray")
plt.title("PCA scree plot")
plt.show()

# Reconstruction from k components (lossy compression)
pca_k = PCA(n_components=30).fit(X)
X_rec = pca_k.inverse_transform(pca_k.transform(X[:5]))   # back to 784 dims

fig, axes = plt.subplots(2, 5, figsize=(8, 3))
for i in range(5):
    axes[0, i].imshow(X[i].reshape(28, 28), cmap="gray"); axes[0, i].axis("off")
    axes[1, i].imshow(X_rec[i].reshape(28, 28), cmap="gray"); axes[1, i].axis("off")
plt.suptitle("Original vs PCA reconstruction (30 components)")
plt.show()

# Standardisation (needed when features have different scales/units)
X_std = StandardScaler().fit_transform(X)       # each feature: mean 0, std 1
# For pixels (same unit, same range) plain [0,1] scaling is usually enough.

# PCA directly in PyTorch (works on GPU tensors too)
Xt = torch.from_numpy(X)
U, S, V = torch.pca_lowrank(Xt, q=2)            # centers the data by default
X_pca_torch = (Xt - Xt.mean(0)) @ V[:, :2]      # project onto 2 components


# =====================================================================
# 4. t-SNE
# =====================================================================

X_50 = PCA(n_components=50).fit_transform(X)    # PCA first: speed + denoise
tsne = TSNE(n_components=2, perplexity=30, random_state=0, init="pca")
X_tsne = tsne.fit_transform(X_50)               # (N, 2); no .transform() for new data

scatter_2d(X_tsne, y, "t-SNE (perplexity=30)")
# Try perplexity 5 vs 50: the picture changes — don't over-read cluster distances.


# =====================================================================
# 5. Autoencoder latent space as dimensionality reduction
# =====================================================================

encoder = nn.Sequential(nn.Linear(784, 128), nn.ReLU(), nn.Linear(128, 2))     # z in 2D
decoder = nn.Sequential(nn.Linear(2, 128), nn.ReLU(), nn.Linear(128, 784), nn.Sigmoid())
ae = nn.Sequential(encoder, decoder).to(device)

optimizer = torch.optim.Adam(ae.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()
X_dev = torch.from_numpy(X).to(device)          # small dataset -> keep it all on device

for epoch in range(30):                         # full-batch-ish training on 3000 points
    perm = torch.randperm(N, device=device)
    for i in range(0, N, 128):
        xb = X_dev[perm[i:i + 128]]
        optimizer.zero_grad()
        loss = loss_fn(ae(xb), xb)
        loss.backward()
        optimizer.step()

with torch.no_grad():
    Z = encoder(X_dev).cpu().numpy()            # (N, 2) learned coordinates

scatter_2d(Z, y, "Autoencoder latent space (latent_dim=2)")

# With latent_dim > 2: encode to z, then run PCA / t-SNE on z to plot it
# (this is what the lab's make_plot() does).


# =====================================================================
# 6. Quick comparison
# =====================================================================

#              | linear | new data  | keeps            | speed
# PCA          | yes    | transform | global variance  | fast
# t-SNE        | no     | no        | local neighbours | slow
# UMAP         | no     | transform | local + some glob| medium
# Autoencoder  | no     | encode    | what helps recon.| needs training
