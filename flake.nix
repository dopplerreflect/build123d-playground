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
            uv pip install git+https://github.com/gumyr/build123d ocp-viewer git+https://github.com/jdegenstein/filewatcher123d
            alias f=fw123d
          '';
        };
      });
    };
}
