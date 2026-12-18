import torch

print("PyTorch", torch.__version__, "CUDA", torch.version.cuda)
gpu = torch.cuda.is_available()
print("CUDA available", gpu)
if gpu:
    print(torch.cuda.get_device_name(0))
    memory = torch.cuda.get_device_properties(0).total_memory
    print("VRAM (GiB)", round(memory / 2**30, 2))

device = "cuda" if gpu else "cpu"
x = torch.rand(1000, 1000, device=device)
z = x @ x.T
print("Result", z.shape, z.device)
