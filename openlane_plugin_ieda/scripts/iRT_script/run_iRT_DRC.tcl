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
##   read lef
#===========================================================
source $::env(TCL_SCRIPT_DIR)/DB_script/db_init_lef.tcl

#===========================================================
##   read def
#===========================================================
def_init -path $::env(CURRENT_DEF)

#===========================================================
##   run DRC and save result
#===========================================================
run_drc -config $::env(CONFIG_DIR)/drc_default_config.json -path $::env(STEP_DIR)/report/drc/iRT_drc.rpt
save_drc -path $::env(STEP_DIR)/drc/detail.drc

#read_drc -path $::env(STEP_DIR)/drc/detail.drc

#===========================================================
##   Exit
#===========================================================
flow_exit
