{
  buildPythonPackage,
  openlane,
  nix-gitignore,
  poetry-core,
  setuptools,
  ieda,
}: let
  self = buildPythonPackage {
    name = "openlane_plugin_ieda";

    version = (builtins.fromTOML (builtins.readFile ./pyproject.toml)).tool.poetry.version;

    src = nix-gitignore.gitignoreSourcePure ./.gitignore ./.;

    doCheck = false;

    format = "pyproject";

    nativeBuildInputs = [
      poetry-core
      setuptools
    ];

    includedTools = [
      ieda
    ];

    propagatedBuildInputs =
      self.includedTools
      ++ [
        openlane
      ];
  };
in
  self
