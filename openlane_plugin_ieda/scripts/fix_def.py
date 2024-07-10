import re
import shutil
import sys

def_in = sys.argv[1]
def_in_bk = f"{def_in}.bk"

shutil.copyfile(def_in, def_in_bk)

in_section = None
section_start_rx = re.compile(r"^(\w+)\s+\d+\s*;\s*$")
section_end_tpl = r"^END\s*{section}\s*$"
section_end_rx = None
pin_rx = re.compile(r"-[^;]+\;")
splitter_rx = re.compile(r" *\+ *")
pin = ""

with open(def_in, "w", encoding="utf8") as f:
    for line in open(def_in_bk, encoding="utf8"):
        if m := section_start_rx.match(line):
            in_section = m[1]
            print(in_section)
            section_end_rx = re.compile(section_end_tpl.format(section=in_section))
        elif section_end_rx is not None and section_end_rx.match(line):
            in_section = None
            section_end_rx = None
        elif in_section == "PINS":
            pin += line
            if m := pin_rx.search(pin):
                pin_info = splitter_rx.split(pin)
                current_pin = []
                last_fixed = None
                for element in pin_info:
                    if "FIXED" in element:
                        last_fixed = element
                    else:
                        current_pin.append(element)
                if last_fixed is not None:
                    current_pin.append(last_fixed)
                f.write(" + ".join(current_pin))
                pin = ""
            continue

        f.write(line)
