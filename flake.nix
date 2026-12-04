{
  description = "ChocoPy compiler development environment";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    {
      nixpkgs,
      self,
    }:
    let
      systems = [ "x86_64-linux" ];

      forAllSystems = f: nixpkgs.lib.genAttrs systems (s: f nixpkgs.legacyPackages.${s});
    in
    {
      devShells = forAllSystems (p: {
        default = p.mkShell {
          packages = with p; [
            direnv
            python314
            ruff
            stdenv.cc.cc.lib
            uv
            zlib
          ];

          shellHook = ''
            export LD_LIBRARY_PATH="${p.stdenv.cc.cc.lib}/lib:${p.zlib}/lib''${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

            if [ -f .venv/bin/activate ]; then
              source .venv/bin/activate

              echo "Virtual environment activated: $(python --version) ($(which python))"
            else
              echo "No virtual environment found"
            fi
          '';
        };
      });

      formatter = forAllSystems (p: p.nixfmt-tree);
    };
}
