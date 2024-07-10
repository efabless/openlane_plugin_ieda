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
import os
import sys
import json
import math
import subprocess
from decimal import Decimal
from abc import abstractmethod
from typing import List, Set, Optional, Tuple

from openlane.steps import Step, TclStep, MetricsUpdate, ViewsUpdate
from openlane.state import DesignFormat, State
from openlane.config import Variable
from openlane.common import (
    Path,
    TclUtils,
    mkdirp,
    process_list_file,
)

__dir__ = os.path.dirname(os.path.abspath(__file__))


class iEDAStep(TclStep):
    inputs = [DesignFormat.DEF]
    outputs = [DesignFormat.DEF]

    config_vars = [
        Variable(
            "PNR_SDC_FILE",
            Optional[Path],
            "Specifies the SDC file used during all implementation (PnR) steps",
        ),
    ]

    @abstractmethod
    def get_script_path(self) -> str:
        pass

    def get_command(self) -> List[str]:
        return ["iEDA", "-script", self.get_script_path()]

    def prepare_env(self, env: dict, state: State) -> dict:
        env = super().prepare_env(env, state)

        # names carried over as-is from iFlow
        env["TCL_SCRIPT_DIR"] = os.path.join(__dir__, "scripts")
        env["CONFIG_DIR"] = os.path.join(self.step_dir, "config")

        lib_list = self.toolbox.filter_views(self.config, self.config["LIB"])
        lib_list += self.toolbox.get_macro_views(self.config, DesignFormat.LIB)

        env["_SDC_IN"] = self.config["PNR_SDC_FILE"] or self.config["FALLBACK_SDC_FILE"]
        env["_PNR_LIBS"] = TclStep.value_to_tcl(lib_list)
        env["_MACRO_LIBS"] = TclStep.value_to_tcl(
            self.toolbox.get_macro_views(self.config, DesignFormat.LIB)
        )

        excluded_cells: Set[str] = set(self.config["EXTRA_EXCLUDED_CELLS"] or [])
        excluded_cells.update(process_list_file(self.config["PNR_EXCLUDED_CELL_FILE"]))
        env["_PNR_EXCLUDED_CELLS"] = TclUtils.join(excluded_cells)
        print(env)
        return env

    def get_tool_config(self, tool: str) -> dict:
        return {}

    def prepare_ieda_config(self):
        cfg_dir = os.path.join(self.step_dir, "config")
        mkdirp(cfg_dir)
        tools = ["idb", "ifp", "ipl", "irt", "idrc", "icts", "ito"]
        tool_cfg_path_dict = {}
        for tool in tools:
            tool_cfg_path = os.path.join(cfg_dir, f"{tool}_default_config.json")
            with open(tool_cfg_path, "w") as f:
                json.dump(self.get_tool_config(tool), f)
            tool_cfg_path_dict[f"{tool}_path"] = tool_cfg_path
        with open(os.path.join(cfg_dir, "flow_config.json"), "w") as f:
            json.dump(
                {
                    "Tools": {"TCL": "ON"},
                    "Flow": {
                        "Synthesis": "OFF",
                        "Floorplan": "OFF",
                        "Placer": "OFF",
                        "CTS": "OFF",
                        "TO": "OFF",
                        "Router": "OFF",
                        "DRC": "OFF",
                        "GUI": "OFF",
                    },
                    "ConfigPath": tool_cfg_path_dict,
                },
                f,
            )

    def run(self, state_in: State, **kwargs) -> Tuple[ViewsUpdate, MetricsUpdate]:
        self.prepare_ieda_config()
        return super().run(state_in, **kwargs)


@Step.factory.register()
class Floorplan(iEDAStep):
    id = "iEDA.Floorplan"

    inputs = [DesignFormat.NETLIST]

    config_vars = iEDAStep.config_vars + [
        Variable(
            "CORE_AREA",
            Optional[Tuple[Decimal, Decimal, Decimal, Decimal]],
            "Specifies a core area (i.e. die area minus margins) to be used in floorplanning."
            + " It must be paired with `DIE_AREA`.",
            units="µm",
        ),
        Variable(
            "FP_PDN_VWIDTH",
            Decimal,
            "The strap width for the vertical layer in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_HWIDTH",
            Decimal,
            "The strap width for the horizontal layer in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_VSPACING",
            Decimal,
            "Intra-spacing (within a set) of vertical straps in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_HSPACING",
            Decimal,
            "Intra-spacing (within a set) of horizontal straps in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_VPITCH",
            Decimal,
            "Inter-distance (between sets) of vertical power straps in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_HPITCH",
            Decimal,
            "Inter-distance (between sets) of horizontal power straps in generated power distribution networks.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_VOFFSET",
            Decimal,
            "Initial offset for sets of vertical power straps.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_HOFFSET",
            Decimal,
            "Initial offset for sets of horizontal power straps.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_RAIL_LAYER",
            str,
            "Defines the metal layer used for PDN rails.",
            deprecated_names=["FP_PDN_RAILS_LAYER"],
            pdk=True,
        ),
        Variable(
            "FP_PDN_RAIL_WIDTH",
            Decimal,
            "Defines the width of PDN rails on the `FP_PDN_RAILS_LAYER` layer.",
            units="µm",
            pdk=True,
        ),
        Variable(
            "FP_PDN_HORIZONTAL_LAYER",
            str,
            "Defines the horizontal PDN layer.",
            deprecated_names=["FP_PDN_UPPER_LAYER"],
            pdk=True,
        ),
        Variable(
            "FP_PDN_VERTICAL_LAYER",
            str,
            "Defines the vertical PDN layer.",
            deprecated_names=["FP_PDN_LOWER_LAYER"],
            pdk=True,
        ),
    ]

    def prepare_env(self, env: MetricsUpdate, state: State) -> MetricsUpdate:
        env = super().prepare_env(env, state)
        die_area: Optional[Tuple[Decimal, Decimal, Decimal, Decimal]] = self.config.get(
            "DIE_AREA", None
        )
        if die_area is None:
            each_side = Decimal(1000)
            if "design__instance__area" in state.metrics:
                estimated_area = state.metrics["design__instance__area"]
                expanded = estimated_area * Decimal(1.5)
                each_side = math.sqrt(expanded)
            die_area = (0, 0, each_side, each_side)
            env["DIE_AREA"] = TclStep.value_to_tcl(die_area)
        assert die_area is not None
        core_area = self.config.get("CORE_AREA", None)
        if core_area is None:
            # 10% margin
            lx, ly, ux, uy = die_area
            lx = 0.1 * ux
            ly = 0.1 * uy
            ux -= lx
            uy -= ly
            core_area = (lx, ly, ux, uy)
            env["CORE_AREA"] = TclStep.value_to_tcl(core_area)

        if "DIE_AREA" not in env:
            # Estimate
            if "design__instance__area" in state.metrics:
                estimated_area = state.metrics["design__instance__area"]
                expanded = estimated_area * Decimal(1.5)
                each_side = math.sqrt(expanded)
                env["DIE_AREA"] = f"0 0 {each_side} {each_side}"
        return env

    def get_script_path(self) -> str:
        return os.path.join(__dir__, "scripts", "iFP_script", "run_iFP.tcl")


@Step.factory.register()
class Route(iEDAStep):
    id = "iEDA.Route"

    config_vars = iEDAStep.config_vars + [
        Variable(
            "DRT_THREADS",
            Optional[int],
            "Specifies the number of threads to be used in OpenROAD Detailed Routing. If unset, this will be equal to your machine's thread count.",
            deprecated_names=["ROUTING_CORES"],
        ),
        Variable("RT_MIN_LAYER", str, "The lowest metal layer to route on.", pdk=True),
        Variable("RT_MAX_LAYER", str, "The highest metal layer to route on.", pdk=True),
    ]

    def prepare_env(self, env: MetricsUpdate, state: State) -> MetricsUpdate:
        env = super().prepare_env(env, state)
        if self.config["DRT_THREADS"] is None:
            env["DRT_THREADS"] = os.cpu_count() or 1
        return env

    def get_script_path(self) -> str:
        return os.path.join(__dir__, "scripts", "iRT_script", "run_iRT_with_drc.tcl")

    def run(self, state_in: State, **kwargs) -> Tuple[ViewsUpdate, MetricsUpdate]:
        views, metrics = super().run(state_in, **kwargs)
        def_out = views[DesignFormat.DEF]
        assert isinstance(def_out, Path)
        subprocess.check_call(
            [sys.executable, os.path.join(__dir__, "scripts", "fix_def.py"), def_out]
        )
        return views, metrics
