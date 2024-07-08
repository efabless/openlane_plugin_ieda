{
  pkgs,
  ieda-src,
}:
let rustPkgs = pkgs.rustBuilder.makePackageSet {
  rustVersion = "1.75.0";
  packageFun = import ./Cargo.nix;
  workspaceSrc = "${ieda-src}/src/database/manager/parser/liberty/lib-rust/liberty-parser";
  ignoreLockHash = true;
}; in (rustPkgs.workspace.liberty-parser {}).out
