---
name: open-robotics-physical-ai
description: Physical AI, multi-physics robotics simulation, and wet-lab automation harness (Genesis, MuJoCo MJX/Menagerie, HuggingFace LeRobot, ROS 2, PyLabRobot) enforcing empirical actuator/mass bounds, conservation invariants, and deterministic sim-to-real verification.
---

# OpenRoboticsPhysicalAI Harness (`open-robotics-physical-ai`)

Physical AI, multi-physics robotics simulation, and wet-lab automation harness (Genesis, MuJoCo MJX/Menagerie, HuggingFace LeRobot, ROS 2, PyLabRobot) enforcing empirical actuator/mass bounds, conservation invariants, and deterministic sim-to-real verification.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-robotics-physical-ai --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`numeric_kernel_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-robotics-physical-ai --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Ground joint limits, mass inertia tensors, and contact parameters in verified robot definitions (e.g., MuJoCo Menagerie URDF/MJCF) rather than arbitrary guesses.
- Verify finite numerical stability, bounded energy/contact drift, and explicit safety envelope clamping before recommending any hardware transfer.
