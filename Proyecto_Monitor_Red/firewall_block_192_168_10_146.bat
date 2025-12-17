@echo off
echo Configurando firewall para 192.168.10.146

netsh advfirewall firewall add rule name="BLOCK_M2006C3MG-Juanmi_IN" dir=in action=block remoteip=192.168.10.146 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_M2006C3MG-Juanmi_OUT" dir=out action=block remoteip=192.168.10.146 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_M2006C3MG-Juanmi_WEB" dir=out action=block remoteip=192.168.10.146 protocol=tcp remoteport=80,443,8080 enable=yes 2>nul
netsh advfirewall firewall add rule name="BLOCK_M2006C3MG-Juanmi_DNS" dir=out action=block remoteip=192.168.10.146 protocol=udp remoteport=53 enable=yes 2>nul

echo Firewall configurado
