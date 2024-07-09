import os
import re
import glob

cmakelists_files = glob.glob(os.path.join(".", "**", "CMakeLists.txt"), recursive=True)

rx = re.compile(r"(add_executable\(\s*(\w+)[^)]+\))", flags=re.MULTILINE)

for file in cmakelists_files:
    cml_str = open(file).read()
    matches = rx.findall(cml_str)
    for full, name in matches:
        if "test" in name.lower():
            print(f"{file}: Patching {name}")
            cml_str = cml_str.replace(full, "")
            remover = re.compile(
                rf"(target_sources|target_link_libraries|target_include_directories|set_target_properties|target_compile_options)\(\s*{name}[^)]+\)"
            )
            cml_str = remover.sub("", cml_str)
        else:
            print(f"{file}: Leaving {name} as-is")
    with open(file, "w") as f:
        f.write(cml_str)
