{
  lib,
  gccStdenv,
  ieda-src,
  llvmPackages, #unwind, openmp
  python3,
  tcl,
  gflags,
  glog,
  boost183,
  eigen,
  yaml-cpp,
  cairo,
  zlib,
  metis-prover,
  abseil-cpp,
  lemon-graph,
  cargo,
  # Internal Cargo Packages,
  ieda-iir,
  ieda-sdf_parse,
  ieda-spef-parser,
  ieda-vcd-parser,
  ieda-verilog-parser,
  ieda-liberty-parser,
  # Build/Test
  cmake,
  ninja,
  flex,
  bison,
  gtest,
  rpl,
}:

gccStdenv.mkDerivation {
  name = "ieda";
  
  src = ieda-src;
  
  patches = [
    ./patches/lemon_absl.patch
    ./patches/size_t.patch
    ./patches/missing_headers.patch
    ./patches/rust_precompiled.patch
  ];
  
  cmakeFlags = [
    "-DTCL_LIBRARY=${tcl}/lib/libtcl${gccStdenv.hostPlatform.extensions.sharedLibrary}"
    "-DTCL_HEADER=${tcl}/include/tcl.h"
    "-Wno-deprecated"
    "-DCMAKE_CXX_FLAGS=-std=c++14"
    "-Diir_STATIC_LIB_IN=${ieda-iir}/lib/libiir.a"
    "-Dspef_parser_STATIC_LIB_IN=${ieda-spef-parser}/lib/libspef_parser.a"
    "-Dvcd_parser_STATIC_LIB_IN=${ieda-vcd-parser}/lib/libvcd_parser.a"
    "-Dverilog_parser_STATIC_LIB_IN=${ieda-verilog-parser}/lib/libverilog_parser.a"
    "-Dliberty_parser_STATIC_LIB_IN=${ieda-liberty-parser}/lib/libliberty_parser.a"
  ];
  
  nativeBuildInputs = [
    cmake
    ninja
    gtest
    bison
    flex
  ];
  
  buildInputs = [
    llvmPackages.openmp
    llvmPackages.libunwind
    tcl
    gflags
    glog
    boost183
    eigen
    yaml-cpp
    python3
    zlib
    abseil-cpp
    lemon-graph
    ieda-iir
    ieda-sdf_parse
    ieda-spef-parser
    ieda-vcd-parser
    ieda-verilog-parser
    ieda-liberty-parser
  ];
  
  meta = with lib; {
    description = "An open-source EDA infracstrucutre and tools from netlist to GDS for ASIC design";
    homepage = "https://gitee.com/oscc-project/iEDA";
    license = licenses.mulan-psl2;
    platforms = platforms.linux ++ platforms.darwin;
  };
}
