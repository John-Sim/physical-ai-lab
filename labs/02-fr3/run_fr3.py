"""Simulated FR3 only. Run the state check before trying the planner."""
import argparse
import time
from prepare_fr3 import MODEL

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--vis", action="store_true")
parser.add_argument("--auto-close", action="store_true",
                    help="Exit after the last step instead of inspecting the scene")
parser.add_argument("--solve", action="store_true")
parser.add_argument("--save", help="New HDF5 path for a successful --solve run")
parser.add_argument("--seed", type=int, default=0)
args = parser.parse_args()
if args.save and not args.solve:
    parser.error("--save requires --solve")
if not MODEL.is_file():
    parser.error("First run prepare_fr3.py with the franka_description checkout")

from importlib.metadata import version
import numpy as np

if args.solve and version("mplib") == "0.1.1" and int(np.__version__.split(".")[0]) >= 2:
    parser.error(
        f"MPlib 0.1.1 can segfault with NumPy {np.__version__} in ArticulatedModel. "
        "Run --solve with NumPy 1.26.4. See labs/02-fr3/README.md."
    )

import gymnasium as gym
import sapien
from mani_skill.agents.robots.panda.panda import Panda
from mani_skill.agents.registration import register_agent
from mani_skill.envs.tasks.tabletop.pick_cube import PickCubeEnv
from mani_skill.utils.registration import register_env


@register_agent()
class FR3Hand(Panda):
    uid = "lab_fr3_hand"
    urdf_path = str(MODEL)
    arm_joint_names = [f"fr3_joint{i}" for i in range(1, 8)]


@register_env("LabFR3PickCube-v1", max_episode_steps=300)
class FR3PickCube(PickCubeEnv):
    SUPPORTED_ROBOTS = [FR3Hand.uid]

    def render_human(self):
        # Never render a SAPIEN window again after it has been destroyed.
        if self._viewer is not None and self._viewer.closed:
            return self._viewer
        return super().render_human()

    def _initialize_episode(self, env_idx, options):
        super()._initialize_episode(env_idx, options)
        self.agent.reset(self.agent.keyframes["rest"].qpos.copy())
        self.agent.robot.set_pose(sapien.Pose([-0.615, 0, 0]))


def solve(env, seed, vis):
    """Plan one stage at a time. Stop before closing on a failed approach."""
    from mani_skill.examples.motionplanning.panda.motionplanner import (
        PandaArmMotionPlanningSolver,
    )
    from mani_skill.examples.motionplanning.base_motionplanner.utils import (
        compute_grasp_info_by_obb, get_actor_obb,
    )

    env.reset(seed=seed)
    sim = env.unwrapped
    arm = sim.agent
    solver = PandaArmMotionPlanningSolver(
        env, base_pose=arm.robot.pose, vis=vis,
        visualize_target_grasp_pose=vis, print_env_info=False,
    )

    def check_pose(stage):
        q = arm.robot.get_qpos()[0].cpu().numpy().copy()
        hits = solver.planner.check_for_self_collision(qpos=q)
        pairs = sorted({(hit.link_name1, hit.link_name2) for hit in hits})
        print(f"[{stage}] self-collisions: {pairs}", flush=True)
        if pairs:
            raise RuntimeError(f"{stage}: self-collision at current pose: {pairs}")

    def move(stage, pose):
        check_pose(stage)
        print(f"[{stage}] target xyz: {pose.p}", flush=True)
        path = solver.move_to_pose_with_screw(pose, dry_run=True)
        if not isinstance(path, dict) or path.get("status") != "Success":
            raise RuntimeError(f"{stage}: screw planning failed before execution")
        return solver.follow_path(path)

    try:
        axis = arm.tcp.pose.to_transformation_matrix()[0, :3, 1].cpu().numpy()
        down = np.array([0., 0., -1.])
        grasp = compute_grasp_info_by_obb(
            get_actor_obb(sim.cube), approaching=down, target_closing=axis, depth=0.025,
        )
        target = arm.build_grasp_pose(down, grasp["closing"], sim.cube.pose.sp.p)
        move("approach", target * sapien.Pose([0, 0, -0.05]))
        move("grasp", target)
        solver.close_gripper()
        return move("transfer", sapien.Pose(sim.goal_site.pose.sp.p, target.q))
    finally:
        solver.close()


def inspect_scene(sim):
    """Process viewer events without stepping physics or extending the recording."""
    viewer = sim.render_human()
    if viewer.closed:
        return
    print("Inspecting final pose. Close the viewer or press Ctrl+C to exit.", flush=True)
    while not viewer.closed:
        time.sleep(1 / 30)
        viewer = sim.render_human()


env = gym.make("LabFR3PickCube-v1", robot_uids=FR3Hand.uid, num_envs=1,
               obs_mode="state", control_mode="pd_joint_pos", sim_backend="cpu",
               render_backend="gpu" if args.vis else "none")
try:
    obs, _ = env.reset(seed=args.seed)
    robot = env.unwrapped.agent.robot
    joints = [j.get_name() for j in robot.get_active_joints()]
    print("Model", MODEL, "joints", joints)
    print("Observation", obs.shape, "Action", env.action_space)
    if joints != FR3Hand.arm_joint_names + FR3Hand.gripper_joint_names:
        raise RuntimeError("Unexpected model or joint order")
    if args.solve:
        # The solver reads the active agent's URDF and uses its hand TCP.

        class Capture(gym.Wrapper):
            def reset(self, **kwargs):
                state, info = self.env.reset(**kwargs)
                self.states = [state[0].cpu().numpy().copy()]
                self.actions = []
                return state, info

            def step(self, action):
                command = np.asarray(action, dtype=np.float32).reshape(-1).copy()
                output = self.env.step(action)
                self.actions.append(command)
                self.states.append(output[0][0].cpu().numpy().copy())
                return output

        capture = Capture(env)
        from planner_assets import planner_assets
        with planner_assets(env.unwrapped.agent):
            result = solve(capture, seed=args.seed, vis=args.vis)
        if not isinstance(result, tuple) or len(result) != 5:
            raise RuntimeError("No completed trajectory from motion planner")
        success = bool(result[-1]["success"].item())
        print("Final success", success, "steps", len(capture.actions))
        if args.save:
            from record_demo import save_demo
            saved = save_demo(args.save, capture.states, capture.actions, args.seed, success)
            print("Saved" if saved else "Skipped unsuccessful run", args.save)
    else:
        hold = np.r_[robot.get_qpos()[0, :7].cpu().numpy(), 1.0].astype(np.float32)
        for _ in range(100 if args.vis else 1):
            obs, reward, done, timeout, info = env.step(hold)
            if args.vis and env.unwrapped.render_human().closed:
                break
            if done.any() or timeout.any():
                break
        print("Hold step", obs.shape, "TCP", env.unwrapped.agent.tcp_pose.p)
    if args.vis and not args.auto_close:
        inspect_scene(env.unwrapped)
except KeyboardInterrupt:
    print("Stopped.")
finally:
    env.close()
