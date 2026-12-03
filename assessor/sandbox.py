"""Provisioning & execution of assessment targets in a throwaway host virtualenv.

WARNING: this is NOT a security sandbox. Targets are cloned and pip-installed on the host,
so their install and run code executes with your user privileges. Only assess projects you
are willing to run, or run the whole assessor inside a disposable VM/container yourself
(see README). Network blocking below is best-effort proxy blackholing, not enforcement.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path


WORK_ROOT = Path("/tmp/habeas-assessor-work")


@dataclass
class ProvisionedEnv:
    slug: str
    work_dir: Path
    repo_dir: Path
    venv_dir: Path
    python_bin: Path
    commit_sha: str
    execution_mode: str
    cold_start_seconds: float
    install_log: str


def find_python_312() -> str:
    for candidate in ("/opt/homebrew/bin/python3.12", "python3.12", "python3.11", "python3"):
        if Path(candidate).exists() or shutil.which(candidate):
            return candidate
    return "python3"


def run_cmd(
    cmd: list[str],
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    timeout: int = 180,
) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        env=merged_env,
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def provision_target(
    slug: str,
    repo_url: str,
    install_mode: str,
    python_package: str | None = None,
    clean: bool = True,
) -> ProvisionedEnv:
    """Clone target repository at HEAD and provision an isolated runtime."""
    t0 = time.monotonic()
    work_dir = WORK_ROOT / slug
    if clean and work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)

    repo_dir = work_dir / "repo"
    clone_res = run_cmd(["git", "clone", "--depth", "1", repo_url, str(repo_dir)], timeout=180)
    if clone_res.returncode != 0:
        raise RuntimeError(f"git clone failed for {repo_url}: {clone_res.stderr}")

    sha_res = run_cmd(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], timeout=15)
    commit_sha = sha_res.stdout.strip() if sha_res.returncode == 0 else "unknown"

    venv_dir = work_dir / ".venv"
    py_base = find_python_312()
    uv_bin = shutil.which("uv")
    install_logs: list[str] = []

    if install_mode in ("uv", "uv_requirements"):
        if uv_bin:
            res_venv = run_cmd([uv_bin, "venv", "--python", py_base, str(venv_dir)], timeout=60)
            install_logs.append(res_venv.stdout + res_venv.stderr)
            py_bin = venv_dir / "bin" / "python"
            if install_mode == "uv_requirements":
                req_file = repo_dir / "requirements.txt"
                install_args = [uv_bin, "pip", "install", "--python", str(py_bin), "-r", str(req_file)]
            else:
                pkg_spec = python_package or str(repo_dir)
                install_args = [uv_bin, "pip", "install", "--python", str(py_bin), pkg_spec]
            res_pip = run_cmd(install_args, cwd=repo_dir, timeout=240)
            install_logs.append(res_pip.stdout + res_pip.stderr)
            if res_pip.returncode != 0:
                raise RuntimeError(f"uv pip install failed for {slug}:\n{res_pip.stderr}")
        else:
            run_cmd([py_base, "-m", "venv", str(venv_dir)], timeout=60)
            py_bin = venv_dir / "bin" / "python"
            if install_mode == "uv_requirements":
                req_file = repo_dir / "requirements.txt"
                install_args = [str(py_bin), "-m", "pip", "install", "-r", str(req_file)]
            else:
                pkg_spec = python_package or str(repo_dir)
                install_args = [str(py_bin), "-m", "pip", "install", pkg_spec]
            res_pip = run_cmd(install_args, cwd=repo_dir, timeout=240)
            install_logs.append(res_pip.stdout + res_pip.stderr)
            if res_pip.returncode != 0:
                raise RuntimeError(f"pip install failed for {slug}:\n{res_pip.stderr}")
        mode = "host-venv (not isolated)"
    elif install_mode == "repo_only":
        py_bin = Path(py_base)
        mode = "static-read-only (no install, no execution)"
    else:
        raise ValueError(f"Unsupported install_mode: {install_mode}")

    cold_start = round(time.monotonic() - t0, 2)
    return ProvisionedEnv(
        slug=slug,
        work_dir=work_dir,
        repo_dir=repo_dir,
        venv_dir=venv_dir,
        python_bin=py_bin,
        commit_sha=commit_sha,
        execution_mode=mode,
        cold_start_seconds=cold_start,
        install_log="\n".join(install_logs)[-2000:],
    )


def offline_env_vars() -> dict[str, str]:
    """Best-effort: point proxies at a dead port and blank API keys.

    Code that ignores proxy variables (raw sockets, some HTTP clients) can still reach the
    network, so a passing run shows "did not need the network in this probe", not "air-gapped".
    """
    return {
        "HTTP_PROXY": "http://127.0.0.1:9",
        "HTTPS_PROXY": "http://127.0.0.1:9",
        "ALL_PROXY": "http://127.0.0.1:9",
        "NO_PROXY": "",
        "OPENAI_API_KEY": "",
        "ANTHROPIC_API_KEY": "",
        "COURTLISTENER_API_TOKEN": "",
    }
