@echo off
echo Configurando firewall para 192.168.10.115

netsh advfirewall firewall add rule name="BLOCK_DESKTOP-LURF93L_IN" dir=in action=block remoteip=192.168.10.115 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_DESKTOP-LURF93L_OUT" dir=out action=block remoteip=192.168.10.115 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_DESKTOP-LURF93L_WEB" dir=out action=block remoteip=192.168.10.115 protocol=tcp remoteport=80,443,8080 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_DESKTOP-LURF93L_DNS" dir=out action=block remoteip=192.168.10.115 protocol=udp remoteport=53 enable=yes 2>nul

echo Firewall configurado
