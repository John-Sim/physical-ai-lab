"""Single-environment state demonstration writer. Never overwrite a previous run."""
from pathlib import Path
import h5py
import numpy as np


def save_demo(path, observations, actions, seed, success):
    if not success:
        return False
    obs, act = np.asarray(observations), np.asarray(actions)
    if (obs.ndim != 2 or act.ndim != 2 or act.shape[1] != 8 or not act.size
            or len(obs) != len(act) + 1 or not obs.shape[1]
            or not np.isfinite(obs).all() or not np.isfinite(act).all()):
        raise ValueError("Invalid trajectory")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with h5py.File(path, "x") as f:
        g = f.create_group("traj_0")
        g.attrs.update(seed=seed, success=True, robot="fr3_hand", control="pd_joint_pos")
        g.create_dataset("obs", data=obs)
        g.create_dataset("actions", data=act)
    return True
