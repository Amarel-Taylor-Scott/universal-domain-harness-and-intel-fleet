"""Git checkpoint, branch isolation, and automatic regression-rollback controller."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

from .grid_kernel import NodeGrid


class WorkspaceCheckpointManager:
    """Manages deterministic git commits and automatic rollback for iterative improvement passes."""

    def __init__(self, workspace_dir: Path, grid: NodeGrid) -> None:
        self.workspace_dir = workspace_dir
        self.grid = grid
        self.timeout_s = grid.get_int("subprocess_timeout_seconds")

    def _run_git(self, args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *args],
            cwd=str(self.workspace_dir),
            capture_output=True,
            text=True,
            timeout=self.timeout_s,
            check=check,
        )

    def ensure_git_initialized(self) -> str:
        """Initialize an isolated local git repository if not already present and commit baseline."""
        if not (self.workspace_dir / ".git").exists():
            self._run_git(["init"])
            self._run_git(["config", "user.email", "improver@local.invalid"])
            self._run_git(["config", "user.name", "OpenCode Continuous Improver"])
        status = self._run_git(["status", "--porcelain"], check=False).stdout.strip()
        head_proc = self._run_git(["rev-parse", "--verify", "HEAD"], check=False)
        if head_proc.returncode != 0 or status:
            self._run_git(["add", "-A"])
            self._run_git(["commit", "-m", "checkpoint: baseline before continuous improvement"], check=False)
        return self.current_head()

    def current_head(self) -> str:
        proc = self._run_git(["rev-parse", "--short", "HEAD"], check=False)
        return proc.stdout.strip() if proc.returncode == 0 else ""

    def has_changes(self) -> bool:
        return bool(self._run_git(["status", "--porcelain"], check=False).stdout.strip())

    def commit_checkpoint(self, message: str) -> str:
        self._run_git(["add", "-A"])
        if not self.has_changes():
            return self.current_head()
        self._run_git(["commit", "-m", message], check=False)
        return self.current_head()

    def rollback_uncommitted(self) -> dict[str, Any]:
        """Revert tracked modifications back to last verified HEAD without deleting untracked logs."""
        self._run_git(["checkout", "--", "."], check=False)
        return {"rolled_back_to": self.current_head()}
