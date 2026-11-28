#from StopwatchDBExporter import *
from stopwatch_new_db_access import *



#print(dbselect_obj.db_read("2026-11-26"))
#print(dbselect_obj.db_read("2026-11-27"))


print(db_access_obj.db_write_module_to_date("2026-11-27", "NPVP", "02:44:44"))

print(db_access_obj.db_read_all_from_date("2026-11-26"))
print(db_access_obj.db_read_all_from_date("2026-11-27"))

print(db_access_obj.db_read_module_from_date("2026-11-27", "Ana"))
print(db_access_obj.db_read_module_from_date("2026-11-27", "NPVP"))
