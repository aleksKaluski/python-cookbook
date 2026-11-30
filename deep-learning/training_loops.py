"""
TRAINING LOOPS IN PYTORCH — Loss, Optimizers, Schedulers, Regularisation
Standalone: downloads FashionMNIST into ./data on first run.
"""

import copy
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, random_split
from torchvision.datasets import FashionMNIST
from torchvision.transforms import ToTensor
import matplotlib.pyplot as plt

device = "cuda" if torch.cuda.is_available() else "cpu"
torch.manual_seed(0)

# =====================================================================
# 1. Theory in a nutshell
# =====================================================================

# Three ingredients of training:
#   data       -> the model's only reference of the task (garbage in, garbage out)
#   loss       -> a number saying how far the output is from the target
#   optimizer  -> uses gradients of the loss to update parameters
#
# Gradient descent:   θ_new = θ_old − η · ∇J(θ)
#   ∇J(θ) points to the fastest INCREASE of the loss, so we step against it.
#   η = learning rate (step size).
#
# Backpropagation computes ∇J(θ) with the chain rule, layer by layer,
# from the loss back to the first layer. In PyTorch: loss.backward().
#
# Vocabulary:
#   batch  -> a chunk of samples processed together (one parameter update)
#   epoch  -> one full pass over the training set
#   SGD    -> gradient estimated on a mini-batch, not the whole dataset
#
# The 5 steps inside EVERY training iteration:
#   1. optimizer.zero_grad()   clear old gradients (PyTorch ACCUMULATES them)
#   2. out = model(x)          forward pass
#   3. loss = loss_fn(out, y)  measure the error
#   4. loss.backward()         backprop: fill p.grad for every parameter
#   5. optimizer.step()        update parameters using p.grad
#
# Data splits:
#   train      -> compute loss, gradients, update weights
#   validation -> monitor during training, tune hyperparams, early stopping
#   test       -> touched ONCE at the end, the "publishable" number


# =====================================================================
# 2. Loss functions — cheat sheet
# =====================================================================

nn.MSELoss()            # regression, autoencoders: mean (y - ŷ)²
nn.L1Loss()             # regression (MAE): mean |y - ŷ|, robust to outliers
nn.CrossEntropyLoss()   # multi-class classification
                        #   input: RAW LOGITS (B, C) — do NOT add Softmax before it
                        #   target: class indices (B,) of dtype long
nn.BCEWithLogitsLoss()  # binary / multi-label; input: raw logits (Sigmoid inside)
nn.BCELoss()            # same but expects probabilities (after Sigmoid)
nn.HingeEmbeddingLoss() # hinge-style, targets in {-1, 1}

# Example: CrossEntropy takes logits + integer labels
logits = torch.tensor([[2.0, 0.5, -1.0]])       # 1 sample, 3 classes
target = torch.tensor([0])                      # correct class = 0
nn.CrossEntropyLoss()(logits, target)           # small loss, class 0 has top logit


# =====================================================================
# 3. Optimizers — cheat sheet
# =====================================================================

_params = [nn.Parameter(torch.randn(3))]        # dummy params for the examples

# SGD: plain gradient step. Fast start, slow end; slow on flat areas,
# struggles with saddle points.
torch.optim.SGD(_params, lr=0.1)

# SGD + momentum: keeps a "velocity" v = μ·v + g, steps with v.
# Smooths the zig-zag, rolls through flat regions.
torch.optim.SGD(_params, lr=0.1, momentum=0.9)

# Nesterov (NAG): momentum with a look-ahead (gradient at the predicted spot)
torch.optim.SGD(_params, lr=0.1, momentum=0.9, nesterov=True)

# AdaGrad: per-parameter LR, divided by sqrt(sum of ALL past g²).
# LR only shrinks -> can stop learning too early.
torch.optim.Adagrad(_params, lr=0.01)

# RMSprop: like AdaGrad but uses a moving AVERAGE of g² (forgets old gradients).
# Speeds up on flat areas, slows down on steep ones.
torch.optim.RMSprop(_params, lr=1e-3)

# AdaDelta: RMSprop extension, no explicit learning rate needed (lr=1.0 default)
torch.optim.Adadelta(_params)

# Adam: momentum (1st moment) + RMSprop (2nd moment) + bias correction.
# Default go-to. Typical lr = 1e-3. Can settle in sharp minima.
torch.optim.Adam(_params, lr=1e-3)

# AdamW: Adam with weight decay done properly (decoupled). Preferred over
# Adam(weight_decay=...) when you want L2-like regularisation.
torch.optim.AdamW(_params, lr=1e-3, weight_decay=1e-2)

# In practice: SGD+momentum and Adam(W) are the two you'll actually use.


# =====================================================================
# 4. Learning-rate schedulers — cheat sheet
# =====================================================================

# Idea: big LR early (fast progress), small LR late (no overshooting).
# Call scheduler.step() once per EPOCH (after optimizer.step()), unless noted.

_opt = torch.optim.SGD(_params, lr=0.1)
torch.optim.lr_scheduler.StepLR(_opt, step_size=10, gamma=0.1)     # ×0.1 every 10 epochs
torch.optim.lr_scheduler.ExponentialLR(_opt, gamma=0.95)           # ×0.95 every epoch
torch.optim.lr_scheduler.CosineAnnealingLR(_opt, T_max=50)         # cosine curve to ~0
torch.optim.lr_scheduler.CyclicLR(_opt, base_lr=1e-4, max_lr=1e-2) # oscillates; step() per BATCH
torch.optim.lr_scheduler.ReduceLROnPlateau(_opt, factor=0.5, patience=2)  # step(val_loss)

_opt.param_groups[0]["lr"]                      # read the current LR


# =====================================================================
# 5. Regularisation — fighting overfitting (high variance)
# =====================================================================

# Underfitting = high bias  -> train AND val loss high  -> bigger model / train longer
# Overfitting  = high variance -> train loss low, val loss rising -> regularise
#
# L2 (ridge / weight decay): adds λ·Σw² -> shrinks weights, smooth solutions
#     -> optimizer argument: weight_decay=1e-4
# L1 (lasso): adds λ·Σ|w| -> pushes weights to exactly 0 (sparsity)
#     -> add manually to the loss (see train loop below)
# Dropout: randomly zeroes neurons during training (p = 0.2–0.5)
#     -> nn.Dropout(p); active only in model.train()
# Batch norm: normalises each mini-batch (mean 0, var 1) + learnable scale/shift
#     -> nn.BatchNorm1d(n_features); stabilises and speeds up training
# Early stopping: stop when val loss stops improving, keep the best weights


# =====================================================================
# 6. Data with train / validation / test split
# =====================================================================

full_train = FashionMNIST(root="./data", train=True, transform=ToTensor(), download=True)
test_data = FashionMNIST(root="./data", train=False, transform=ToTensor(), download=True)

train_data, val_data = random_split(
    full_train, [50_000, 10_000],
    generator=torch.Generator().manual_seed(0),  # reproducible split
)

train_loader = DataLoader(train_data, batch_size=128, shuffle=True)   # shuffle train only
val_loader = DataLoader(val_data, batch_size=512, shuffle=False)
test_loader = DataLoader(test_data, batch_size=512, shuffle=False)


# =====================================================================
# 7. Model (with dropout + batch norm)
# =====================================================================

model = nn.Sequential(
    nn.Flatten(),                   # (B, 1, 28, 28) -> (B, 784)
    nn.Linear(784, 256),
    nn.BatchNorm1d(256),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(256, 128),
    nn.ReLU(),
    nn.Dropout(0.3),
    nn.Linear(128, 10),             # raw logits — CrossEntropyLoss handles softmax
).to(device)


# =====================================================================
# 8. Reusable train / evaluate functions
# =====================================================================

def train_one_epoch(model, loader, loss_fn, optimizer, l1_lambda=0.0):
    model.train()                               # dropout ON, batchnorm uses batch stats
    losses = []
    for x, y in loader:
        x, y = x.to(device), y.to(device)       # data on the same device as the model

        optimizer.zero_grad()                   # 1. clear gradients
        logits = model(x)                       # 2. forward
        loss = loss_fn(logits, y)               # 3. loss
        if l1_lambda > 0:                       #    optional L1 penalty
            loss = loss + l1_lambda * sum(p.abs().sum() for p in model.parameters())
        loss.backward()                         # 4. backprop
        optimizer.step()                        # 5. update

        losses.append(loss.item())              # .item(): tensor -> Python float
    return np.mean(losses)


@torch.no_grad()                                # no graph building -> faster, less memory
def evaluate(model, loader, loss_fn):
    model.eval()                                # dropout OFF, batchnorm uses running stats
    total_loss, correct, n = 0.0, 0, 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        logits = model(x)
        total_loss += loss_fn(logits, y).item() * x.size(0)
        correct += (logits.argmax(dim=1) == y).sum().item()
        n += x.size(0)
    return total_loss / n, correct / n


# =====================================================================
# 9. Full loop: scheduler + early stopping + best checkpoint
# =====================================================================

loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=3, gamma=0.5)

n_epochs = 8
patience = 3                                    # epochs without improvement before stopping
best_val_loss = float("inf")
best_state = None
bad_epochs = 0
history = {"train_loss": [], "val_loss": [], "val_acc": []}

for epoch in range(n_epochs):
    train_loss = train_one_epoch(model, train_loader, loss_fn, optimizer)
    val_loss, val_acc = evaluate(model, val_loader, loss_fn)
    scheduler.step()                            # once per epoch

    history["train_loss"].append(train_loss)
    history["val_loss"].append(val_loss)
    history["val_acc"].append(val_acc)

    print(f"Epoch {epoch+1:2d} | train {train_loss:.4f} | val {val_loss:.4f} "
          f"| val acc {val_acc:.4f} | lr {optimizer.param_groups[0]['lr']:.1e}")

    # Early stopping
    if val_loss < best_val_loss:
        best_val_loss = val_loss
        best_state = copy.deepcopy(model.state_dict())   # deepcopy! not a reference
        bad_epochs = 0
    else:
        bad_epochs += 1
        if bad_epochs >= patience:
            print(f"Early stopping at epoch {epoch+1}")
            break

model.load_state_dict(best_state)               # restore the best weights
test_loss, test_acc = evaluate(model, test_loader, loss_fn)   # test set: ONCE, at the end
print(f"Test acc: {test_acc:.4f}")

# Plot learning curves
plt.plot(history["train_loss"], label="train")
plt.plot(history["val_loss"], label="val")
plt.xlabel("epoch"); plt.ylabel("loss"); plt.legend()
plt.title("Train vs validation loss (gap = overfitting)")
plt.show()


# =====================================================================
# 10. Unsupervised variant (autoencoder): the target is the input
# =====================================================================

# for x, _ in loader:
#     x = x.view(x.size(0), -1).to(device)
#     optimizer.zero_grad()
#     _, x_hat = ae(x)
#     loss = loss_fn(x_hat, x)        # MSELoss(output, INPUT)
#     loss.backward()
#     optimizer.step()


# =====================================================================
# 11. Inspecting gradients (vanishing / exploding)
# =====================================================================

# After loss.backward(), every parameter has .grad
for name, p in model.named_parameters():
    if p.grad is not None:
        p.grad.norm().item()                    # tiny in early layers -> vanishing

# Gradient clipping: cap the total gradient norm (against exploding gradients)
# Put between loss.backward() and optimizer.step():
torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
