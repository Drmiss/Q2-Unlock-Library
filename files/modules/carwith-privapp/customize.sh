SKIPUNZIP=0

ui_print "- CarWith 系统化模块"
ui_print "- 目标: /system_ext/priv-app/CarWith"

set_perm_recursive $MODPATH/system/system_ext/priv-app/CarWith 0 0 0755 0644
set_perm $MODPATH/system/system_ext/etc/permissions/privapp-permissions-com.miui.carlink.xml 0 0 0644

ui_print "- 完成，重启后生效"
