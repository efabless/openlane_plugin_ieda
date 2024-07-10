source $::env(_TCL_ENV_IN)

#===========================================================
##   init flow config
#===========================================================
flow_init -config $::env(CONFIG_DIR)/flow_config.json

#===========================================================
##   read db config
#===========================================================
db_init -config $::env(CONFIG_DIR)/db_default_config.json

#===========================================================
##   reset data path
#===========================================================
source $::env(TCL_SCRIPT_DIR)/DB_script/db_path_setting.tcl

#===========================================================
##   reset lib
#===========================================================
source $::env(TCL_SCRIPT_DIR)/DB_script/db_init_lib.tcl

#===========================================================
##   reset sdc
#===========================================================
source $::env(TCL_SCRIPT_DIR)/DB_script/db_init_sdc.tcl

#===========================================================
##   read lef
#===========================================================
source $::env(TCL_SCRIPT_DIR)/DB_script/db_init_lef.tcl

#===========================================================
##   read def
#===========================================================
def_init -path $::env(CURRENT_DEF)

#===========================================================
##   run Router
#===========================================================
init_rt -temp_directory_path "$::env(STEP_DIR)/rt/" \
        -bottom_routing_layer "$::env(RT_MIN_LAYER)" \
        -top_routing_layer "$::env(RT_MAX_LAYER)" \
        -thread_number $::env(DRT_THREADS)

run_rt

# init_sta -output $::env(STEP_DIR)/rt/sta/
# report_timing -stage "dr"
feature_tool -path $::env(STEP_DIR)/feature/irt.json -step route

destroy_rt



#===========================================================
##   save def & netlist
#===========================================================
def_save -path $::env(SAVE_DEF)

#===========================================================
##   save netlist
#===========================================================
netlist_save -path $::env(STEP_DIR)/iRT_result.v -exclude_cell_names {}

#===========================================================
##   report db summary
#===========================================================
report_db -path "$::env(STEP_DIR)/report/rt_db.rpt"

feature_summary -path $::env(STEP_DIR)/feature/summary_irt.json -step route

#===========================================================
##   Exit
#===========================================================
flow_exit
