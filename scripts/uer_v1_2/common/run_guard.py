# -*- coding: utf-8 -*-
"""UER v1.2 common run guard: run_id, hashing, atomic write, refuse-overwrite, environment manifest.

Rules (from the v1.2 prompt PART 6 A08):
  * every production script gets a unique run_id and writes to an isolated output directory;
  * outputs are written atomically (temp file + os.replace);
  * overwriting an existing output is refused unless allow_overwrite=True is passed explicitly;
  * frozen historical evidence (08_evidence/07_* etc.) is NEVER a legal output target of v1.2 scripts.
"""
from __future__ import annotations
import hashlib, json, os, platform, subprocess, sys, tempfile, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

WS = Path(r"E:/Claude Code/electrolyte-solvent-workspace")
V12 = WS / "05_code/uer-v1.2-boundary"
EVID = WS / "08_evidence/uer_v1_2"
RUNS = WS / "07_runs/uer_v1_2"
TZ = timezone(timedelta(hours=8))

# frozen v1.1 evidence directories that v1.2 must never write into
FROZEN_PREFIXES = [WS / "08_evidence/07_分子间相互作用", WS / "07_runs/06_分子间相互作用"]


def now_iso() -> str:
    return datetime.now(TZ).strftime("%Y-%m-%dT%H:%M:%S+08:00")


def new_run_id(tag: str = "run") -> str:
    return f"{tag}-{datetime.now(TZ).strftime('%Y%m%dT%H%M%S')}-{uuid.uuid4().hex[:8]}"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _check_target(path: Path) -> None:
    p = Path(path).resolve()
    for pref in FROZEN_PREFIXES:
        if pref.resolve() in p.parents or p == pref.resolve():
            raise PermissionError(f"refusing to write into frozen v1.1 evidence area: {p}")


def atomic_write_text(path: Path, text: str, *, allow_overwrite: bool = False) -> Path:
    path = Path(path)
    _check_target(path)
    if path.exists() and not allow_overwrite:
        raise FileExistsError(f"refusing to overwrite existing output (pass allow_overwrite=True explicitly): {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-", suffix=path.suffix)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return path


def atomic_write_json(path: Path, obj, *, allow_overwrite: bool = False, indent: int = 2) -> Path:
    return atomic_write_text(path, json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", allow_overwrite=allow_overwrite)


def git_info(repo: Path = V12) -> dict:
    def run(*args):
        try:
            return subprocess.run(["git", *args], cwd=str(repo), capture_output=True, text=True, timeout=30).stdout.strip()
        except Exception as e:  # pragma: no cover
            return f"<error: {e}>"
    return {"branch": run("branch", "--show-current"), "head": run("rev-parse", "HEAD"), "head_short": run("rev-parse", "--short", "HEAD"),
            "parent": run("rev-parse", "HEAD^"), "status_short": run("status", "--short")}


def env_manifest() -> dict:
    import importlib.metadata as md
    pkgs = {}
    for name in ["numpy", "scipy", "pandas", "scikit-learn", "pyscf", "pytest", "statsmodels", "matplotlib"]:
        try:
            pkgs[name] = md.version(name)
        except Exception:
            pkgs[name] = None
    return {"python": sys.version.split()[0], "executable": sys.executable, "platform": platform.platform(), "packages": pkgs,
            "generated_at": now_iso()}
