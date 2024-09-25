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
  lib,
  gccStdenv,
  ieda-src,
  gmp,
  python3,
  tcl,
  gflags,
  glog,
  boost183,
  eigen,
  yaml-cpp,
  zlib,
  metis-prover,
  abseil-cpp,
  lemon-graph,
  cargo,
  onnxruntime,
  # Internal Cargo Packages,
  ieda-iir,
  ieda-sdf_parse,
  ieda-spef-parser,
  ieda-vcd-parser,
  ieda-verilog-parser,
  ieda-liberty-parser,
  # Platform-specific
  libunwind,
  darwin,
  llvmPackages,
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
    ./patches/rust_precompiled.patch
    ./patches/cmake_misc.patch
    ./patches/missing_headers.patch
    ./patches/integers.patch
  ];
  
  # CRLF
  prePatch = ''
    sed -i.bak 's/\r$//' src/operation/iSTA/CMakeLists.txt
    sed -i.bak 's/\r$//' src/utility/CMakeLists.txt
  '';

  # Remove test executables
  postPatch = ''
    python3 ${./supporting/patch_out_test_executables.py}
  '';

  cmakeFlags = [
    "-DTCL_LIBRARY=${tcl}/lib/libtcl${stdenv.hostPlatform.extensions.sharedLibrary}"
    "-DTCL_HEADER=${tcl}/include/tcl.h"
    "-Wno-deprecated"
    "-Diir_STATIC_LIB_IN=${ieda-iir}/lib/libiir.a"
    "-DCOPY_STATIC_LIB_SCRIPT=${./supporting/copy_static_lib.py}"
    "-Dspef_parser_STATIC_LIB_IN=${ieda-spef-parser}/lib/libspef_parser.a"
    "-Dvcd_parser_STATIC_LIB_IN=${ieda-vcd-parser}/lib/libvcd_parser.a"
    "-Dverilog_parser_STATIC_LIB_IN=${ieda-verilog-parser}/lib/libverilog_parser.a"
    "-Dliberty_parser_STATIC_LIB_IN=${ieda-liberty-parser}/lib/libliberty_parser.a"
  ];

  CXXFLAGS = "-D__STDC_LIMIT_MACROS -include climits -include cstdint" + lib.strings.optionalString stdenv.isDarwin " -include sys/types.h";

  installPhase = ''
    echo $PWD
    find .
    mkdir -p $out/bin
    cp ../bin/* $out/bin
    cp ../scripts/design/sky130_gcd/iEDA $out/bin
    patchelf --print-rpath $out/bin/*
  '';

  nativeBuildInputs = [
    cmake
    gtest
    bison
    flex
    ninja
  ];

  buildInputs = [
    gmp
    onnxruntime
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
  ] ++ (lib.lists.optionals stdenv.isLinux [libunwind])
  ++ (lib.lists.optionals stdenv.isDarwin [llvmPackages.openmp llvmPackages.libunwind darwin.apple_sdk.frameworks.Foundation]);

  meta = with lib; {
    description = "An open-source EDA infrastrucutre and tools from netlist to GDS for ASIC design";
    homepage = "https://gitee.com/oscc-project/iEDA";
    license = licenses.mulan-psl2;
    platforms = platforms.linux ++ platforms.darwin;
  };
}
