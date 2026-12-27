---
name: open-robotics-ros-urdf-auditor
description: Robot description harness (ROS 2 URDF, MuJoCo MJCF) parsing real XML link-joint trees to verify positive link masses, physically valid inertia tensors (triangle inequality), acyclic kinematics, and finite joint limits.
---

# OpenRoboticsROSURDFAuditor XML Kinematics, Inertia & Joint-Limit Harness (`open-robotics-ros-urdf-auditor`)

Robot description harness (ROS 2 URDF, MuJoCo MJCF) parsing real XML link-joint trees to verify positive link masses, physically valid inertia tensors (triangle inequality), acyclic kinematics, and finite joint limits.

## Required Workflow

1. **Preflight first:** Run `harness_preflight` (or `python3 packages/universal-domain-harness/src/harness_cli.py preflight --profile open-robotics-ros-urdf-auditor --task "..."`) before writing code so breaking changes, iterated exemplars, and CC0/verified assets come from `intel.teleionlabs.com`.
2. **Grid-first synthesis:** Store tunable parameters in a declarative `*_grid.json` file.
3. **Headless verification gate (`infra_ledger_and_urdf_probe`, `policy_and_code_probe`):** Run `harness_verify` (or `python3 packages/universal-domain-harness/src/harness_cli.py verify --profile open-robotics-ros-urdf-auditor --target <path>`) and fix every reported diagnostic before finishing.
4. **Evidence receipt:** Deliver the generated receipt JSON and visual/filmstrip contact sheet with an honest 0 to 100 confidence score.

## Domain Rules

- Verify every inertial link has positive mass and diagonal inertia values obeying the physical triangle inequality.
- Verify acyclic parent-child joint trees and finite lower < upper, effort > 0, and velocity > 0 joint limits.
