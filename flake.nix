{
  description = "build123d development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
      ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f nixpkgs.legacyPackages.${system});
    in
    {
      devShells = forAllSystems (pkgs: {
        default = pkgs.mkShell {

          packages = [
            pkgs.basedpyright
            pkgs.libnotify
            pkgs.python313
            pkgs.uv

            # `f <model.py>` runs a model and re-runs it on every save. The
            # engine is watch_cad.py at the top of the project, deliberately
            # outside the store so editing it takes effect without re-entering
            # the shell.
            (pkgs.writeShellScriptBin "f" ''
              set -euo pipefail
              if [ $# -lt 1 ]; then
                echo "Usage: f <path/to/model.py>" >&2
                exit 1
              fi
              if [ $# -gt 1 ]; then
                echo "f: unexpected arguments: ''${*:2}" >&2
                exit 1
              fi

              target="$(realpath -m "$1")"
              dir="$(dirname "$target")"
              while [ "$dir" != "/" ]; do
                if [ -f "$dir/watch_cad.py" ]; then
                  python="$(command -v python || command -v python3)"
                  exec "$python" "$dir/watch_cad.py" "$target"
                fi
                dir="$(dirname "$dir")"
              done

              echo "f: no watch_cad.py found at or above $target" >&2
              exit 1
            '')
          ];

          # The cadquery-ocp wheel dlopens these from the host, so provide them
          # from nixpkgs instead of relying on whatever is installed system-wide.
          env = pkgs.lib.optionalAttrs pkgs.stdenv.hostPlatform.isLinux {
            LD_LIBRARY_PATH = pkgs.lib.makeLibraryPath [
              pkgs.stdenv.cc.cc.lib
              pkgs.libGL
              pkgs.libx11
              pkgs.zlib
              pkgs.expat
            ];
          };

          shellHook = ''
            if [ ! -d .venv ]; then
              uv venv .venv
            fi
            source .venv/bin/activate

            # Only sync when the dependency spec changed, so entering the shell
            # is a no-op instead of a network round trip.
            deps_hash=$(sha256sum pyproject.toml uv.lock | sha256sum | cut -d' ' -f1)
            if [ "$(cat .venv/.deps-hash 2>/dev/null)" != "$deps_hash" ]; then
              uv sync --frozen --quiet
              echo "$deps_hash" > .venv/.deps-hash
            fi
          '';
        };
      });
    };
}
