{
  pkgs,
  ieda-src,
}:
let rustPkgs = pkgs.rustBuilder.makePackageSet {
  rustVersion = "1.75.0";
  packageFun = import ./Cargo.nix;
  workspaceSrc = "${ieda-src}/src/database/manager/parser/verilog/verilog-rust/verilog-parser";
  ignoreLockHash = true;
}; in (rustPkgs.workspace.verilog-parser {}).out
