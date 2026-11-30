"""
AUTOENCODERS — Structure, Training, Using the Latent Space
Standalone: downloads MNIST into ./data on first run.
"""

import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor
import matplotlib.pyplot as plt

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0)

# =====================================================================
# 1. Theory in a nutshell
# =====================================================================

# An autoencoder (AE) is a network trained to output its own input:  x -> x̂ ≈ x
# It is UNSUPERVISED: no labels, the target is the input itself.
#
#   x (784) -> [ENCODER] -> z (latent_dim) -> [DECODER] -> x̂ (784)
#
# Encoder     : compresses the input into a small vector z (the "code")
# Latent space: the space of all z vectors; latent_dim is the BOTTLENECK
# Decoder     : tries to rebuild x from z alone
#
# Why it works: the bottleneck is narrower than the input, so the net
# cannot just copy pixels. It must learn the most informative features
# (stroke thickness, slant, digit shape...) to reconstruct well.
#
# Loss: reconstruction error between x and x̂
#   MSELoss  -> standard choice for real-valued inputs
#   BCELoss  -> also common for pixels in [0, 1] (needs Sigmoid output)
#
# Typical uses:
#   - non-linear dimensionality reduction (z instead of 784 pixels)
#   - pretraining for semi-supervised learning: train AE on lots of
#     unlabeled data, then train a small classifier on z with few labels
#   - denoising (input = noisy x, target = clean x)
#   - anomaly detection (high reconstruction error = unusual sample)
#
# Activations at the END of each half:
#   - end of encoder: usually NONE (linear) -> z can take any real value
#   - end of decoder: match the input range. ToTensor() gives pixels in
#     [0, 1] -> Sigmoid fits. If inputs are standardized -> no activation.
#
# Bottleneck size trade-off:
#   too small -> blurry reconstructions (underfitting / high bias)
#   too big   -> near-identity mapping, latent space less meaningful


# =====================================================================
# 2. Minimal working autoencoder (fully connected)
# =====================================================================

class AutoEncoder(nn.Module):
    def __init__(self, latent_dim=10):
        super().__init__()
        self.latent_dim = latent_dim            # size of the bottleneck

        self.encoder = nn.Sequential(
            nn.Linear(784, 128),
            nn.ReLU(),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Linear(64, latent_dim),          # no activation: z is unconstrained
        )

        self.decoder = nn.Sequential(           # usually mirrors the encoder
            nn.Linear(latent_dim, 64),
            nn.ReLU(),
            nn.Linear(64, 128),
            nn.ReLU(),
            nn.Linear(128, 784),
            nn.Sigmoid(),                       # output in [0, 1] like the input
        )

    def encode(self, x):
        return self.encoder(x)

    def decode(self, z):
        return self.decoder(z)

    def forward(self, x):
        z = self.encode(x)                      # NOTE: self.encode, not encode
        x_hat = self.decode(z)
        return z, x_hat


# Quick shape check — always worth doing before training
_ae = AutoEncoder(latent_dim=10)
_x = torch.rand(4, 784)                         # batch of 4 fake images
_z, _x_hat = _ae(_x)
_z.shape                                        # torch.Size([4, 10])
_x_hat.shape                                    # torch.Size([4, 784])


# =====================================================================
# 3. Data
# =====================================================================

# ToTensor(): PIL image (0-255) -> float tensor (1, 28, 28) in [0, 1]
train_data = MNIST(root="./data", train=True, transform=ToTensor(), download=True)
test_data = MNIST(root="./data", train=False, transform=ToTensor(), download=True)

train_loader = DataLoader(train_data, batch_size=128, shuffle=True)
test_loader = DataLoader(test_data, batch_size=512, shuffle=False)


# =====================================================================
# 4. Training (target = input, labels are ignored)
# =====================================================================

model = AutoEncoder(latent_dim=10).to(device)
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.MSELoss()
n_epochs = 5

for epoch in range(n_epochs):
    model.train()
    running = 0.0
    for x, _ in train_loader:                   # "_" -> we don't need labels
        x = x.view(x.size(0), -1).to(device)    # (B, 1, 28, 28) -> (B, 784)

        optimizer.zero_grad()
        _, x_hat = model(x)
        loss = loss_fn(x_hat, x)                # compare output with INPUT
        loss.backward()
        optimizer.step()

        running += loss.item() * x.size(0)

    print(f"Epoch {epoch+1:2d} | recon. loss {running / len(train_loader.dataset):.4f}")


# =====================================================================
# 5. Reconstructions: top row original, bottom row x̂
# =====================================================================

model.eval()
x, _ = next(iter(test_loader))
with torch.no_grad():                           # no gradients needed for inference
    _, x_hat = model(x[:8].view(8, -1).to(device))
x_hat = x_hat.cpu().view(-1, 28, 28)            # back to CPU before plotting

fig, axes = plt.subplots(2, 8, figsize=(12, 3))
for i in range(8):
    axes[0, i].imshow(x[i, 0], cmap="gray")
    axes[1, i].imshow(x_hat[i], cmap="gray")
    axes[0, i].axis("off")
    axes[1, i].axis("off")
plt.suptitle("Original (top) vs reconstruction (bottom)")
plt.show()


# =====================================================================
# 6. Using the latent space
# =====================================================================

# Encode a whole dataset into z vectors (e.g. as features for a classifier)
@torch.no_grad()
def encode_dataset(model, loader):
    model.eval()
    zs, ys = [], []
    for x, y in loader:
        z = model.encode(x.view(x.size(0), -1).to(device))
        zs.append(z.cpu())
        ys.append(y)
    return torch.cat(zs), torch.cat(ys)

Z_test, y_test = encode_dataset(model, test_loader)
Z_test.shape                                    # torch.Size([10000, 10])

# Generate from the latent space: decode a vector "between" two digits
z_a, z_b = Z_test[0], Z_test[1]
steps = torch.linspace(0, 1, 8).unsqueeze(1)    # (8, 1)
z_interp = (1 - steps) * z_a + steps * z_b      # linear interpolation, (8, 10)
with torch.no_grad():
    imgs = model.decode(z_interp.to(device)).cpu().view(-1, 28, 28)

fig, axes = plt.subplots(1, 8, figsize=(12, 2))
for i in range(8):
    axes[i].imshow(imgs[i], cmap="gray")
    axes[i].axis("off")
plt.suptitle("Latent interpolation")
plt.show()

# Freezing the encoder (for semi-supervised setups: only the classifier head learns)
for p in model.encoder.parameters():
    p.requires_grad = False                     # encoder weights won't update
# ...then pass only the head's parameters to the optimizer:
# optimizer = torch.optim.Adam(head.parameters(), lr=1e-3)


# =====================================================================
# 7. Variants (one-liners to remember)
# =====================================================================

# Denoising AE: corrupt the input, reconstruct the clean one
#   noisy = (x + 0.3 * torch.randn_like(x)).clamp(0, 1)
#   _, x_hat = model(noisy);  loss = loss_fn(x_hat, x)
#
# Convolutional AE: Conv2d / MaxPool2d in encoder, ConvTranspose2d in decoder
#   (keeps the 2D structure of images, better reconstructions)
#
# Variational AE (VAE): encoder outputs mean and variance of a distribution
#   over z; loss = reconstruction + KL divergence. Gives a smooth latent space
#   you can sample from to generate new images.

# Save / load weights
torch.save(model.state_dict(), "autoencoder.pt")
# model = AutoEncoder(latent_dim=10); model.load_state_dict(torch.load("autoencoder.pt"))
