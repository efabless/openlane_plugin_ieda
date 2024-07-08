{
  pkgs,
  ieda-src,
}:
let rustPkgs = pkgs.rustBuilder.makePackageSet {
  rustVersion = "1.75.0";
  packageFun = import ./Cargo.nix;
  workspaceSrc = "${ieda-src}/src/operation/iIR/source/iir-rust/iir";
  ignoreLockHash = true;
}; in (rustPkgs.workspace.iir {}).out
