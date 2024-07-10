# Copyright 2024 Efabless Corporation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
{
  inputs = {
    openlane2.url = github:efabless/openlane2/dev;
    cargo2nix = {
      url = "github:cargo2nix/cargo2nix/release-0.11.0";
      inputs.nixpkgs.follows = "openlane2/nix-eda/nixpkgs";
    };
  };

  outputs = {
    self,
    openlane2,
    cargo2nix,
    ...
  }: let
    nix-eda = openlane2.inputs.nix-eda;
  in {
    packages =
      nix-eda.forAllSystems {
        current = self;
        withInputs = [openlane2];
        overlays = [cargo2nix.overlays.default];
      } (util:
        with util; let
          self = {
            # Shared Source
            ieda-src = callPackage ./nix/ieda-src.nix {};

            # Crates
            ieda-iir = callPackage ./nix/iir/default.nix {};
            ieda-sdf_parse = callPackage ./nix/sdf_parse/default.nix {};
            ieda-spef-parser = callPackage ./nix/spef-parser/default.nix {};
            ieda-vcd-parser = callPackage ./nix/vcd_parser/default.nix {};
            ieda-verilog-parser = callPackage ./nix/verilog-parser/default.nix {};
            ieda-liberty-parser = callPackage ./nix/liberty-parser/default.nix {};

            # iEDA
            ieda = callPackage ./nix/ieda.nix {};

            # Plugin
            openlane-plugin-ieda = callPythonPackage ./default.nix {};
            default = self.openlane-plugin-ieda;
          };
        in
          self);

    devShells = nix-eda.forAllSystems {withInputs = [openlane2 self];} (utils:
      with utils; {
        default = callPackage (openlane2.createOpenLaneShell {
          openlane-plugins = [
            pkgs.openlane-plugin-ieda
          ];
        }) {};
      });
  };
}
