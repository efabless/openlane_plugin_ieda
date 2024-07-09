add_pdn_io -net_name VDD   -direction INOUT -is_power 1
add_pdn_io -net_name VSS   -direction INOUT -is_power 0

global_net_connect -net_name VDD     -instance_pin_name VPWR      -is_power 1
global_net_connect -net_name VDD     -instance_pin_name VPB       -is_power 1
global_net_connect -net_name VDD     -instance_pin_name vdd       -is_power 1
global_net_connect -net_name VSS     -instance_pin_name VGND      -is_power 0
global_net_connect -net_name VSS     -instance_pin_name VNB       -is_power 0
global_net_connect -net_name VSS     -instance_pin_name gnd       -is_power 0

create_grid -layer_name $::env(FP_PDN_RAIL_LAYER) -net_name_power VDD -net_name_ground VSS -width $::env(FP_PDN_RAIL_WIDTH)

create_stripe -layer_name $::env(FP_PDN_VERTICAL_LAYER) -net_name_power VDD -net_name_ground VSS -width $::env(FP_PDN_VWIDTH) -pitch $::env(FP_PDN_VPITCH) -offset $::env(FP_PDN_VOFFSET)
create_stripe -layer_name $::env(FP_PDN_HORIZONTAL_LAYER) -net_name_power VDD -net_name_ground VSS -width $::env(FP_PDN_HWIDTH) -pitch $::env(FP_PDN_HPITCH) -offset $::env(FP_PDN_HOFFSET)

set connect1 "$::env(FP_PDN_RAIL_LAYER) $::env(FP_PDN_VERTICAL_LAYER)"
set connect2 "$::env(FP_PDN_VERTICAL_LAYER) $::env(FP_PDN_HORIZONTAL_LAYER)"

connect_two_layer -layers [concat $connect1 $connect2]

