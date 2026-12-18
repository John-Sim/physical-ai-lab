"""Validate ManiSkill state trajectories before behavior cloning."""
import argparse
from pathlib import Path

import h5py
import numpy as np


def inspect_file(path):
    rows = []
    with h5py.File(path, "r") as data:
        for key in sorted(data):
            if not key.startswith("traj_"):
                continue
            group = data[key]
            for name in ("obs", "actions"):
                if not isinstance(group.get(name), h5py.Dataset):
                    raise ValueError(f"{key}: expected a dataset for {name}")
            obs, actions = group["obs"][:], group["actions"][:]
            if any(x.ndim != 2 or x.size == 0 for x in (obs, actions)):
                raise ValueError(f"{key}: expected nonempty matrices")
            if len(obs) != len(actions) + 1:
                raise ValueError(f"{key}: expected T+1 observations")
            if not (np.isfinite(obs).all() and np.isfinite(actions).all()):
                raise ValueError(f"{key}: nonfinite values")
            rows.append((key, obs.shape, actions.shape))
    if not rows:
        raise ValueError("No traj_ groups")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    root = parser.parse_args().path
    paths = [root] if root.is_file() else sorted(root.rglob("*.h5"))
    if not paths:
        parser.error("No .h5 files found")
    for path in paths:
        try:
            for key, obs, actions in inspect_file(path):
                print(f"{path.name} {key} obs={obs} actions={actions} pairs={actions[0]}")
        except (OSError, ValueError, TypeError) as exc:
            parser.error(f"{path.name}: {exc}")
