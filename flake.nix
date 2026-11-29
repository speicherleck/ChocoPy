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
            python314
            ruff
            uv
            direnv
          ];

          shellHook = ''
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
