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
            (pkgs.writeShellScriptBin "f" ''exec fw123d "$@"'')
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
