#!/usr/bin/env python3
"""Run a build123d model, and re-run it whenever the project's Python changes.

`f` calls this.  It replaces `fw123d`, which executes the model with `%run -i`
in a separate IPython kernel: the monitor that sends that request never reads
the kernel's output, so a traceback has nowhere to go and the terminal shows
nothing.  Here the model runs in the process that watches it, so an exception
is printed - and because build123d and ocp_viewer are imported once at
startup, a save only pays for the model and the project modules it imports.
"""

import importlib
import importlib.util
import os
import runpy
import socket
import subprocess
import sys
import time
import traceback
from pathlib import Path

import build123d  # noqa: F401  # imported once, so a save does not pay for it
import ocp_viewer

VIEWER_PORT = 3939
POLL_SECONDS = 0.2
SETTLE_SECONDS = 0.1
SKIP_DIRS = {
    ".direnv",
    ".git",
    ".jj",
    ".venv",
    "__pycache__",
    "node_modules",
}


def project_root(target: Path) -> Path:
    """The directory holding pyproject.toml, so project imports resolve."""
    for directory in (target.parent, *target.parent.parents):
        if (directory / "pyproject.toml").is_file():
            return directory
    return target.parent


def python_files(root: Path) -> dict[str, tuple[int, int]]:
    """Every .py in the project, with a stamp that changes when it is saved."""
    stamps = {}
    for directory, subdirectories, names in os.walk(root):
        subdirectories[:] = [
            d for d in subdirectories if d not in SKIP_DIRS and not d.startswith(".")
        ]
        for name in names:
            if not name.endswith(".py"):
                continue
            path = os.path.join(directory, name)
            try:
                stat = os.stat(path)
            except OSError:
                continue
            stamps[path] = (stat.st_mtime_ns, stat.st_size)
    return stamps


def drop_bytecode(paths: set[str]) -> None:
    """Delete the cached .pyc of files that changed.

    CPython validates a .pyc by the source's mtime in whole seconds and its
    size, so an edit that keeps the length and lands in the same second as the
    previous save would otherwise import the old code.
    """
    for path in paths:
        try:
            cached = importlib.util.cache_from_source(path)
        except (NotImplementedError, ValueError):
            continue
        try:
            os.unlink(cached)
        except OSError:
            pass


def forget_project_modules(root: Path) -> None:
    """Drop this project's modules so a re-run sees their edits.

    .venv lives inside the project, so its modules are under root as well and
    have to be skipped explicitly: build123d and numpy must stay imported, both
    because that is what makes a re-run fast and because a C extension cannot
    be loaded into one process twice.
    """
    prefix = str(root) + os.sep
    purged = []
    for name, module in list(sys.modules.items()):
        if name == "__main__":
            continue
        origin = getattr(module, "__file__", None)
        if not origin:
            continue
        origin = os.path.abspath(origin)
        if not origin.startswith(prefix):
            continue
        if {"site-packages", "dist-packages"} & set(Path(origin).parts):
            continue
        purged.append(name)

    for name in purged:
        del sys.modules[name]
        # A package keeps its submodules as attributes, and `import a.b as c`
        # reads that attribute instead of sys.modules, so drop those too.
        parent, _, child = name.rpartition(".")
        package = sys.modules.get(parent)
        if package is not None and hasattr(package, child):
            delattr(package, child)
    importlib.invalidate_caches()


def port_in_use(port: int, host: str = "127.0.0.1") -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.3)
        return sock.connect_ex((host, port)) == 0


def start_viewer(port: int) -> subprocess.Popen | None:
    """Run `python -m ocp_viewer` unless a viewer already listens there.

    Returns the process to shut down on exit, or None when the viewer was
    already running and is not ours to stop.
    """
    if port_in_use(port):
        return None

    process = subprocess.Popen([sys.executable, "-m", "ocp_viewer", "--port", str(port)])
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if port_in_use(port):
            return process
        if process.poll() is not None:
            break
        time.sleep(0.05)

    print(f"Warning: no viewer answered on port {port}.", file=sys.stderr)
    return process


def notify_failure(summary: str) -> None:
    """Show the error as a desktop notification, like the models used to."""
    try:
        from lib.notify import notify_send
    except ImportError:
        return
    notify_send(
        summary,
        title="build123d Error",
        urgency="critical",
        timeout_ms=10_000,
        replace_id=12345,
    )


def run_model(target: Path, root: Path) -> bool:
    forget_project_modules(root)
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")
    print(f"▶ {target.relative_to(root)}", flush=True)

    started = time.monotonic()
    try:
        runpy.run_path(str(target), run_name="__main__")
    except SystemExit as exc:
        if exc.code in (None, 0):
            print(f"✓ done in {time.monotonic() - started:.2f}s", flush=True)
            return True
        summary = f"SystemExit: {exc.code}"
    except Exception:
        # The whole point of this runner: the traceback has somewhere to go.
        report = traceback.format_exc()
        print(report, file=sys.stderr, end="")
        summary = report.strip().splitlines()[-1]
    else:
        print(f"✓ done in {time.monotonic() - started:.2f}s", flush=True)
        return True

    print(
        f"✗ after {time.monotonic() - started:.2f}s - the viewer still shows the "
        "last model that ran.",
        flush=True,
    )
    notify_failure(summary)
    return False


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("Usage: f <path/to/model.py>", file=sys.stderr)
        return 2

    target = Path(argv[1]).resolve()
    if not target.is_file():
        print(f"f: {target} not found", file=sys.stderr)
        return 1

    root = project_root(target)
    # The model's own folder goes on the path as well, ahead of the root, so a
    # model can import the modules beside it by bare name (`from dimensions
    # import *`) and the folder can be renamed without touching those imports.
    # `python model.py` gets this for free; runpy.run_path does not add the
    # directory of a plain .py file, which is why it has to be done here.
    # The tradeoff is that a module named like a stdlib one (math.py, types.py)
    # in a model folder would shadow the real one.
    for directory in (str(root), str(target.parent)):
        if directory not in sys.path:
            sys.path.insert(0, directory)

    viewer = start_viewer(VIEWER_PORT)
    if port_in_use(VIEWER_PORT):
        # Pinning beats discovery: discovery asks which viewer to use when more
        # than one is registered, and there is no one here to answer it.
        ocp_viewer.set_port(VIEWER_PORT)

    print(f"Viewer on http://127.0.0.1:{VIEWER_PORT}")
    print(f"Watching {root} for .py changes (Ctrl-C to stop).")
    run_model(target, root)

    watch = python_files(root)
    me = os.path.abspath(__file__)
    try:
        while True:
            time.sleep(POLL_SECONDS)
            current = python_files(root)
            if current == watch:
                continue
            time.sleep(SETTLE_SECONDS)  # one save can be several write events
            settled = python_files(root)
            changed = {
                path
                for path in set(watch) | set(current) | set(settled)
                if not watch.get(path) == current.get(path) == settled.get(path)
            }
            watch = settled
            if me in changed:
                print("note: watch_cad.py changed - restart f to use it.")
            drop_bytecode(changed)
            run_model(target, root)
    except KeyboardInterrupt:
        print()
    finally:
        if viewer is not None:
            viewer.terminate()
            try:
                viewer.wait(timeout=5)
            except subprocess.TimeoutExpired:
                viewer.kill()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
