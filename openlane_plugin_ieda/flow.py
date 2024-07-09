from abc import abstractmethod
from decimal import Decimal
import json
import math
import os
from typing import List, Set, Optional, Tuple
from openlane.steps import (
    Yosys,
    OpenROAD,
    Magic,
    KLayout,
    Odb,
    Netgen,
    Checker,
    Verilator,
    Misc,
)
from openlane.flows import Flow
from openlane.state import DesignFormat, State
from openlane.config import Variable
from openlane.common import (
    Path,
    TclUtils,
    get_script_dir,
    mkdirp,
    aggregate_metrics,
    process_list_file,
)
from . import steps as iEDA

Classic = Flow.factory.get("Classic")


@Flow.factory.register()
class iEDATest(Classic):
    Steps = [Yosys.Synthesis, iEDA.Floorplan]
