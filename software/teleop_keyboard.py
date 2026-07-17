"""Testing for keyboard working"""

"""
Keyboard teleop for the trained TQ1 quadruped.
Loads the EXPORTED jit policy (logs/.../exported/policy.pt) directly, so it does
NOT depend on the rsl_rl config schema at all.

Place in:  ~/IsaacLab/scripts/reinforcement_learning/rsl_rl/teleop_keyboard.py

Run:
  cd ~/IsaacLab
  ./isaaclab.sh -p scripts/reinforcement_learning/rsl_rl/teleop_keyboard.py \
      --task Isaac-Velocity-Flat-Custom-Quad-Play-v0 --num_envs 1

  # optional: point at a specific exported policy
  #   --policy logs/rsl_rl/custom_quad_flat/<run>/exported/policy.pt

Controls:
  Up / Down    : forward / backward
  Left / Right : strafe
  Z / X        : turn left / right
  Space        : stop
"""

import argparse
from isaaclab.app import AppLauncher

parser = argparse.ArgumentParser(description="Keyboard teleop (exported jit policy).")
parser.add_argument("--task", type=str, required=True)
parser.add_argument("--num_envs", type=int, default=1)
parser.add_argument("--policy", type=str, default=None,
                    help="Path to exported policy.pt. If omitted, uses newest run's exported/policy.pt.")
parser.add_argument("--experiment", type=str, default="custom_quad_flat",
                    help="Experiment folder under logs/rsl_rl/.")
parser.add_argument("--vx", type=float, default=0.35)
parser.add_argument("--vy", type=float, default=0.25)
parser.add_argument("--wz", type=float, default=0.8)
AppLauncher.add_app_launcher_args(parser)
args_cli = parser.parse_args()

args_cli.headless = False
app_launcher = AppLauncher(args_cli)
simulation_app = app_launcher.app

import gymnasium as gym
import os
import glob
import torch
import carb
import omni.appwindow

import isaaclab_tasks  # noqa: F401
from isaaclab_tasks.utils import parse_env_cfg
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper


def find_policy():
    if args_cli.policy:
        return args_cli.policy
    root = os.path.abspath(os.path.join("logs", "rsl_rl", args_cli.experiment))
    runs = sorted(d for d in glob.glob(os.path.join(root, "*")) if os.path.isdir(d))
    for run in reversed(runs):
        cand = os.path.join(run, "exported", "policy.pt")
        if os.path.isfile(cand):
            return cand
    raise FileNotFoundError(
        f"No exported/policy.pt found under {root}. Run play.py once to generate it, "
        f"or pass --policy <path>."
    )


class KeyboardCommand:
    def __init__(self, vx, vy, wz):
        self._vx, self._vy, self._wz = vx, vy, wz
        self._cmd = [0.0, 0.0, 0.0]
        aw = omni.appwindow.get_default_app_window()
        self._input = carb.input.acquire_input_interface()
        self._sub = self._input.subscribe_to_keyboard_events(aw.get_keyboard(), self._on_key)

    def _on_key(self, event, *a, **k):
        et = event.type
        key = event.input.name
        down = et in (carb.input.KeyboardEventType.KEY_PRESS, carb.input.KeyboardEventType.KEY_REPEAT)
        up = et == carb.input.KeyboardEventType.KEY_RELEASE
        if key == "UP":
            self._cmd[0] = self._vx if down else (0.0 if up else self._cmd[0])
        elif key == "DOWN":
            self._cmd[0] = -self._vx if down else (0.0 if up else self._cmd[0])
        elif key == "LEFT":
            self._cmd[1] = self._vy if down else (0.0 if up else self._cmd[1])
        elif key == "RIGHT":
            self._cmd[1] = -self._vy if down else (0.0 if up else self._cmd[1])
        elif key == "Z":
            self._cmd[2] = self._wz if down else (0.0 if up else self._cmd[2])
        elif key == "X":
            self._cmd[2] = -self._wz if down else (0.0 if up else self._cmd[2])
        elif key == "SPACE" and down:
            self._cmd = [0.0, 0.0, 0.0]
        return True

    def command(self, device):
        return torch.tensor(self._cmd, device=device, dtype=torch.float32)


def _flat_obs(obs):
    # normalize obs (TensorDict / dict / tuple) down to the flat policy tensor
    if isinstance(obs, tuple):
        obs = obs[0]
    if hasattr(obs, "keys"):
        try:
            keys = list(obs.keys())
        except Exception:
            keys = []
        if "policy" in keys:
            return obs["policy"]
        if len(keys) == 1:
            return obs[keys[0]]
    return obs


def main():
    # ---- load your exported arena (markers/scenery, robot-free) into the live
    # stage BEFORE gym.make() builds the physics view. Adding prims after that
    # point invalidates PhysX's simulation view (causes "Simulation view object
    # is invalidated" on the first env.reset()).
    ARENA_USD_PATH = "/home/nikhil/IsaacLab/source/isaaclab_tasks/isaaclab_tasks/manager_based/locomotion/velocity/config/custom_quadruped/arena.usd"
    import os as _os
    if ARENA_USD_PATH and _os.path.isfile(ARENA_USD_PATH):
        import omni.usd
        _stage = omni.usd.get_context().get_stage()
        _arena_prim = _stage.DefinePrim("/World/Arena", "Xform")
        _arena_prim.GetReferences().AddReference(ARENA_USD_PATH)
        print(f"[teleop] loaded arena: {ARENA_USD_PATH}")
    else:
        print(f"[teleop] no arena usd found at {ARENA_USD_PATH}, skipping")

    env_cfg = parse_env_cfg(args_cli.task, device=args_cli.device, num_envs=args_cli.num_envs)
    env = gym.make(args_cli.task, cfg=env_cfg)
    env = RslRlVecEnvWrapper(env)

    dev = env.unwrapped.device
    policy_path = find_policy()
    print(f"[teleop] loading exported policy: {policy_path}")
    policy = torch.jit.load(policy_path, map_location=dev)
    policy.eval()

    kb = KeyboardCommand(args_cli.vx, args_cli.vy, args_cli.wz)
    print("[teleop] Click the viewport, then: Arrows=move/strafe, Z/X=turn, Space=stop.")

    obs = _flat_obs(env.get_observations())
    cmd_term = env.unwrapped.command_manager.get_term("base_velocity")

    while simulation_app.is_running():
        with torch.inference_mode():
            c = kb.command(dev).unsqueeze(0).repeat(env.unwrapped.num_envs, 1)
            cmd_term.vel_command_b[:] = c
            actions = policy(obs)
            step_out = env.step(actions)
            obs = _flat_obs(step_out[0] if isinstance(step_out, tuple) else step_out)

    env.close()


if __name__ == "__main__":
    main()
    simulation_app.close()
