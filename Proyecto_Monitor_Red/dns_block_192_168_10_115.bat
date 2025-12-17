@echo off
echo Redirigiendo DNS para 192.168.10.115
echo 127.0.0.1 google.com >> %TEMP%\dns_block.txt
echo 127.0.0.1 www.google.com >> %TEMP%\dns_block.txt
echo 127.0.0.1 facebook.com >> %TEMP%\dns_block.txt
echo 127.0.0.1 www.facebook.com >> %TEMP%\dns_block.txt
echo 127.0.0.1 youtube.com >> %TEMP%\dns_block.txt
echo 127.0.0.1 www.youtube.com >> %TEMP%\dns_block.txt
echo DNS configurado
