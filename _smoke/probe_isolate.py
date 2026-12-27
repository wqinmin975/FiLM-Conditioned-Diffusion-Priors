"""Isolation probe: does the task head learn on encoder z vs receiver z_hat?

Two linear heads on the same encoder features, same batches:
  head_z   : trained on encoder latent z (bypasses receiver)
  head_hat : trained on receiver reconstruction z_hat (full pipeline)
If head_z learns but head_hat does not, the bottleneck is the receiver/channel
path; if neither learns, the encoder/data path is the problem.
"""
import sys, time, statistics
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.config import load_configs
from lawn_semantic.env import LAWNEnv
from lawn_semantic.data import make_batch

cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
env = LAWNEnv(cfgs["scenario_uav"], cfgs["channel"], cfgs["diffusion"],
              cfgs["reward"], cfgs["drl"], method="Ours")
num_classes = env.num_classes
print("num_classes:", num_classes, "multilabel:", env.multilabel)

head_z = nn.Linear(env.latent_dim, num_classes)
head_hat = nn.Linear(env.latent_dim, num_classes)
opt_enc = torch.optim.Adam(env.encoder.parameters(), lr=1e-3)
opt_z = torch.optim.Adam(list(head_z.parameters()), lr=1e-3)
opt_hat = torch.optim.Adam(list(head_hat.parameters()) + list(env.receiver.parameters()), lr=1e-3)

def step_batch():
    batch = make_batch(env.batch_size, env.mod_dims, num_classes, datasets=env.datasets)
    z = env.encoder(batch)
    quality = torch.sigmoid(torch.randn(env.scenario["n_modality"]))
    link_state = torch.stack([torch.ones_like(quality), quality], dim=-1)
    ceilings = env.mpc.plan(link_state, env.budget)
    from lawn_semantic.channel import condition_vector, sample_gain
    h = sample_gain(env.batch_size, "rician", env.channel_cfg["rician_k"])
    y, h_hat, info = __import__("lawn_semantic.channel", fromlist=["transmit"]).transmit(
        z, h, 10.0, env.channel_cfg["csi_error_std"])
    c = condition_vector(h_hat, 10.0, info["sigma2"], "rician", h_hat - h)
    z_hat = env.receiver.reconstruct(y[:, :env.receiver.decomposer.rank], c, 10.0)
    return batch, z, z_hat

N = 200
for i in range(N):
    batch, z, z_hat = step_batch()
    label = batch["label"]
    # head_z path
    opt_enc.zero_grad(); opt_z.zero_grad()
    lz = F.cross_entropy(head_z(z), label)
    lz.backward(); opt_enc.step(); opt_z.step()
    # head_hat path: receiver output treated as a static representation (detached)
    opt_hat.zero_grad()
    lh = F.cross_entropy(head_hat(z_hat.detach()), label)
    lh.backward(); opt_hat.step()

    if i % 25 == 0 or i == N-1:
        with torch.no_grad():
            az = (head_z(z).argmax(-1) == label).float().mean()
            ah = (head_hat(z_hat).argmax(-1) == label).float().mean()
        print(f"step {i:3d}  acc_z={az:.3f}  acc_hat={ah:.3f}  loss_z={lz:.3f}  loss_hat={lh:.3f}")
