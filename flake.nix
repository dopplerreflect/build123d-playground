{
  description = "build123d development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs }:
    let
      systems = [
        "x86_64-linux"
        "aarch64-linux"
        "x86_64-darwin"
        "aarch64-darwin"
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
          ];

          # The cadquery-ocp wheel dlopens these from the host, so provide them
          # from nixpkgs instead of relying on whatever is installed system-wide.
          env = pkgs.lib.optionalAttrs pkgs.stdenv.isLinux {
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
            uv pip install git+https://github.com/gumyr/build123d ocp-viewer git+https://github.com/jdegenstein/filewatcher123d
          '';
          # shellHook = ''
          #   venv=".venv"

          #   # build123d (via cadquery-ocp) is not packaged in nixpkgs, so it is
          #   # installed from PyPI into a project-local virtualenv.
          #   if [ ! -x "$venv/bin/python" ]; then
          #     python -m venv "$venv"
          #     uv pip install --python "$venv/bin/python" build123d ocp-viewer git+https://github.com/jdegenstein/filewatcher123d basedpyright
          #   elif [ ! -f "$venv/.build123d-ready" ]; then
          #     uv pip install --python "$venv/bin/python" build123d ocp-viewer git+https://github.com/jdegenstein/filewatcher123d basedpyright
          #   fi
          #   touch "$venv/.build123d-ready"

          #   . "$venv/bin/activate"

          #   if build123d_version=$(python -c 'import build123d; print(build123d.__version__)' 2>/dev/null); then
          #     echo "build123d $build123d_version devshell (python $(python -V 2>&1 | cut -d' ' -f2))"
          #   else
          #     echo "warning: build123d failed to import, try: rm -rf $venv" >&2
          #   fi
          # '';
        };
      });
    };
}
