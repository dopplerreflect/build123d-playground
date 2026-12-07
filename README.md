# build123d-playground

A place for me to create models with [build123d](https://github.com/gumyr/build123d).

For systems with nix or NixOS, it has a flake.nix that defines a devShell which installs requirements into the shell when the directory is entered.

## Python dependencies

Dependencies are declared in `pyproject.toml` and locked in `uv.lock`. The devShell
only runs `uv sync --frozen` when one of those files changes (tracked by a hash in
`.venv/.deps-hash`), so entering the shell is otherwise instant and offline.

`f model.py` runs a model in the viewer and re-runs it whenever any `.py` file in
the project changes. It replaces `fw123d`, which executed models in a separate
IPython kernel whose output nobody read, so a traceback never reached the
terminal. `watch_cad.py` imports build123d and ocp_viewer once and executes the
model in the same process, so a re-run is fast, a failing save prints its
traceback (and a desktop notification), and the viewer keeps the last model
that ran.

### Changing dependencies

- **Bump a pinned git dependency** (build123d, filewatcher123d): edit its `rev` in
  `[tool.uv.sources]` in `pyproject.toml`, run `uv lock`, then re-enter the shell.
- **Upgrade a package from PyPI** (e.g. ocp-viewer): `uv lock --upgrade-package ocp-viewer`.
- **Add or remove a dependency**: edit `dependencies` in `pyproject.toml`, run `uv lock`.

The devShell uses `--frozen`, so if `pyproject.toml` and `uv.lock` disagree it fails
on purpose instead of silently re-resolving. Running `uv lock` fixes it.
