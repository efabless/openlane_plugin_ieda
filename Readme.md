# openlane_plugin_ieda (WIP)

An OpenLane plugin for [iEDA](https://github.com/oscc-project/ieda).

This also includes a Nix derivation for iEDA and the required patches.

# What's iEDA?

"An open-source EDA infrastructure and tools from netlist to GDS for ASIC design."

# Usage

iEDA will take some time to compile.

```bash
nix develop --command openlane --flow iedatest
```

This runs the regular Classic flow, albeit with the routing substituted with
iEDA's own iRT. Currently there are, lo, 4000 DRC errors. We are investigating
whether this is due to misconfiguration on the plugin's part.

# License

Apache License, version 2.0. See 'License'.

Some code adapted from iEDA under the following license.

```
# ***************************************************************************************
# Copyright (c) 2023-2025 Peng Cheng Laboratory
# Copyright (c) 2023-2025 Institute of Computing Technology, Chinese Academy of Sciences
# Copyright (c) 2023-2025 Beijing Institute of Open Source Chip
#
# iEDA is licensed under Mulan PSL v2.
# You can use this software according to the terms and conditions of the Mulan PSL v2.
# You may obtain a copy of Mulan PSL v2 at:
# http://license.coscl.org.cn/MulanPSL2
#
# THIS SOFTWARE IS PROVIDED ON AN "AS IS" BASIS, WITHOUT WARRANTIES OF ANY KIND,
# EITHER EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO NON-INFRINGEMENT,
# MERCHANTABILITY OR FIT FOR A PARTICULAR PURPOSE.
#
# See the Mulan PSL v2 for more details.
# ***************************************************************************************
```
