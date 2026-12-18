import gymnasium as gym
import mani_skill.envs

env = gym.make(
    "PickCube-v1",
    num_envs=1,
    obs_mode="state",
    control_mode="pd_joint_pos",
    sim_backend="cpu",
    render_backend="none",
)

try:
    obs, info = env.reset(seed=0)
    env.action_space.seed(0)
    print("Observation", env.observation_space)
    print("Action", env.action_space)
    print("Initial state", obs.shape, obs)

    for step in range(10):
        action = env.action_space.sample()
        next_obs, reward, terminated, truncated, info = env.step(action)
        print("Step", step, "Action", action)
        print("Reward", reward, "Success", info.get("success"))
        print("End flags", terminated, truncated)
        obs = next_obs
        if terminated.any() or truncated.any():
            break
finally:
    env.close()
