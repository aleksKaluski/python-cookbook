"""
CUDA & DEVICES IN PYTORCH — Rules, Commands, Common Errors
Standalone: runs on GPU if available, otherwise on CPU (same code).
"""

import time
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor

# =====================================================================
# 1. Theory in a nutshell
# =====================================================================

# CUDA = NVIDIA's platform for running computations on the GPU.
# Why GPUs are fast for neural nets: training is mostly matrix
# multiplications, made of thousands of independent multiply-adds.
# A CPU has a few strong cores; a GPU has thousands of simple ones that
# do these in parallel.
#
# The GPU has its OWN memory (VRAM). A tensor lives either in RAM (cpu)
# or in VRAM (cuda). Moving data between them is slow-ish, so:
#
# GOLDEN RULES
#   1. Pick the device once at the top; write code that works on both.
#   2. Model and data must be on the SAME device, or you get:
#        RuntimeError: Expected all tensors to be on the same device...
#   3. Move the model once (before creating the optimizer);
#      move each batch inside the loop.
#   4. module.to(device) moves the module in place;
#      tensor.to(device) RETURNS a new tensor -> must reassign: x = x.to(device)
#   5. NumPy / matplotlib only understand CPU tensors:
#        t.detach().cpu().numpy()
#   6. Use .item() to get a Python number out of a 1-element tensor.
#   7. Wrap evaluation in torch.no_grad() — saves memory.
#   8. Out of memory (CUDA OOM)? -> smaller batch_size, smaller model,
#      no_grad in eval, mixed precision, don't store tensors with graphs
#      in lists (use loss.item(), not loss).
#
# Colab: Runtime -> Change runtime type -> T4 GPU (then restart session).
# Terminal: `nvidia-smi` shows GPUs, memory usage, running processes.
#           `watch -n 1 nvidia-smi` to monitor live.


# =====================================================================
# 2. Choosing the device
# =====================================================================

device = "cuda" if torch.cuda.is_available() else "cpu"     # the standard idiom

# Version also covering Apple Silicon (MPS)
if torch.cuda.is_available():
    device = torch.device("cuda")
elif torch.backends.mps.is_available():
    device = torch.device("mps")
else:
    device = torch.device("cpu")
print("Using:", device)

# Note: torch.cuda.current_device() returns an INDEX (0), not a device object.
# Use torch.device("cuda") / "cuda:0" when moving tensors.


# =====================================================================
# 3. Inspecting the GPU
# =====================================================================

torch.cuda.is_available()                       # True / False
torch.cuda.device_count()                       # number of GPUs
torch.version.cuda                              # CUDA version PyTorch was built with

if torch.cuda.is_available():
    torch.cuda.get_device_name(0)               # e.g. 'Tesla T4'
    torch.cuda.memory_allocated() / 1e6         # MB used by tensors right now
    torch.cuda.memory_reserved() / 1e6          # MB reserved by PyTorch's cache
    torch.cuda.max_memory_allocated() / 1e6     # peak usage
    print(torch.cuda.memory_summary(abbreviated=True))


# =====================================================================
# 4. Moving tensors
# =====================================================================

a = torch.tensor([[0, 0, 0], [1, 2, 3]])
a.device                                        # device(type='cpu')

a = a.to(device)                                # REASSIGN — .to() is not in-place for tensors
a.device                                        # e.g. device(type='cuda', index=0)

b = torch.zeros(2, 3, device=device)            # create directly on the device (no copy)
c = torch.randn_like(b)                         # *_like keeps device and dtype of b

a_np = a.cpu().numpy()                          # GPU -> CPU -> NumPy
# a.numpy() on a cuda tensor -> TypeError
# t.numpy() on a tensor that requires grad -> use t.detach().cpu().numpy()

x = torch.tensor(3.5, device=device)
x.item()                                        # 3.5 as Python float (forces a sync)


# =====================================================================
# 5. Moving a model
# =====================================================================

model = nn.Sequential(nn.Flatten(), nn.Linear(784, 256), nn.ReLU(), nn.Linear(256, 10))
model.to(device)                                # in place for modules (also returns model)
next(model.parameters()).device                 # check where the weights are

# Create the optimizer AFTER moving the model
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
loss_fn = nn.CrossEntropyLoss()


# =====================================================================
# 6. Training loop with the device rules applied
# =====================================================================

pin = device.type == "cuda"                     # pinned RAM -> faster CPU->GPU copies
train_data = MNIST(root="./data", train=True, transform=ToTensor(), download=True)
train_loader = DataLoader(train_data, batch_size=256, shuffle=True,
                          pin_memory=pin, num_workers=0)    # num_workers>0 = parallel loading
                                                            # (on Windows needs `if __name__ == "__main__":`)

model.train()
start = time.time()
for step, (xb, yb) in enumerate(train_loader):
    xb = xb.to(device, non_blocking=pin)        # move the BATCH, every iteration
    yb = yb.to(device, non_blocking=pin)

    optimizer.zero_grad()
    loss = loss_fn(model(xb), yb)
    loss.backward()
    optimizer.step()

    if step % 100 == 0:
        print(f"step {step:4d} | loss {loss.item():.4f}")   # .item() only when logging
print(f"1 epoch on {device}: {time.time() - start:.1f}s")

# Inference: move input, no_grad, bring result back to CPU
model.eval()
with torch.no_grad():
    preds = model(xb).argmax(1).cpu()


# =====================================================================
# 7. Timing GPU code correctly
# =====================================================================

# CUDA calls are ASYNCHRONOUS: Python continues before the GPU finishes.
# Synchronise before reading the clock, otherwise timings are wrong.
M = torch.randn(2000, 2000, device=device)
if device.type == "cuda":
    torch.cuda.synchronize()
t0 = time.time()
for _ in range(10):
    M @ M
if device.type == "cuda":
    torch.cuda.synchronize()
print(f"10 matmuls 2000x2000 on {device}: {time.time() - t0:.3f}s")


# =====================================================================
# 8. Mixed precision (AMP) — faster + less memory on modern GPUs
# =====================================================================

# Runs most ops in float16/bfloat16, keeps sensitive ones in float32.
# GradScaler prevents small float16 gradients from underflowing to 0.
use_amp = device.type == "cuda"
scaler = torch.amp.GradScaler("cuda", enabled=use_amp)

for step, (xb, yb) in enumerate(train_loader):
    xb, yb = xb.to(device), yb.to(device)
    optimizer.zero_grad()
    with torch.autocast(device_type=device.type, dtype=torch.float16, enabled=use_amp):
        loss = loss_fn(model(xb), yb)
    scaler.scale(loss).backward()
    scaler.step(optimizer)
    scaler.update()
    if step == 20:                              # just a demo, stop early
        break


# =====================================================================
# 9. Memory housekeeping, reproducibility, saving
# =====================================================================

del M                                           # drop references you no longer need
if device.type == "cuda":
    torch.cuda.empty_cache()                    # return cached memory (shows in nvidia-smi)

torch.manual_seed(0)                            # seeds CPU and all GPUs
torch.backends.cudnn.benchmark = True           # faster convs when input size is fixed
# torch.backends.cudnn.deterministic = True     # reproducible, but slower

# Saving: state_dict is device-agnostic enough, but map_location lets a
# GPU-trained model load on a CPU-only machine
torch.save(model.state_dict(), "model.pt")
state = torch.load("model.pt", map_location=device)
model.load_state_dict(state)


# =====================================================================
# 10. Common errors -> fix
# =====================================================================

# "Expected all tensors to be on the same device"  -> forgot x.to(device) or model.to(device)
# "can't convert cuda:0 device type tensor to numpy" -> .cpu() before .numpy()
# "Can't call numpy() on Tensor that requires grad"  -> .detach() first
# "CUDA out of memory"                               -> lower batch_size, torch.no_grad() in eval,
#                                                       store loss.item() not loss
# "Torch not compiled with CUDA enabled"             -> CPU-only PyTorch build installed;
#                                                       reinstall from pytorch.org selector
