$id = "USB\VID_0E8D&PID_0003\5&6621669&0&4"
try { Disable-PnpDevice -InstanceId $id -Confirm:$false -ErrorAction Stop; "disabled" } catch { "disable err: $_" }
Start-Sleep -Seconds 2
try { Enable-PnpDevice -InstanceId $id -Confirm:$false -ErrorAction Stop; "enabled" } catch { "enable err: $_" }
