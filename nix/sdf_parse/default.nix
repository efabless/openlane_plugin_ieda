{
  pkgs,
  ieda-src,
}:
let rustPkgs = pkgs.rustBuilder.makePackageSet {
  rustVersion = "1.75.0";
  packageFun = import ./Cargo.nix;
  workspaceSrc = "${ieda-src}/src/database/manager/parser/sdf/sdf_parse";
  ignoreLockHash = true;
}; in (rustPkgs.workspace.sdf_parse {}).out
