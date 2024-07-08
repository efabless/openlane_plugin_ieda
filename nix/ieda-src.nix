{
  fetchFromGitHub,
  rev ? "9a683d97c804ef975e4fcf357c2f29a9f57d7966",
  hash ? "sha256-Df2htHRcM3dNG82iHCCMe01gPOvbFOMLIny43TCYkuQ="
}: fetchFromGitHub {
  owner = "oscc-project";
  repo = "ieda";
  rev = rev;
  sha256 = hash;
}

