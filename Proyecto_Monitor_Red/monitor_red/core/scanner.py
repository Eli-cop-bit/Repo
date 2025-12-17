"""
Módulo principal de escaneo de red - Versión Mejorada
"""
import socket
import threading
from datetime import datetime
import time
import sys
import subprocess
import platform
import re

# Importación SEGURA de scapy
SCAPY_AVAILABLE = False
scapy = None

try:
    import scapy.all as scapy
    from scapy.layers.l2 import ARP, Ether
    from scapy.sendrecv import srp
    SCAPY_AVAILABLE = True
    print("✅ Scapy cargado correctamente")
except ImportError as e:
    print(f"❌ Scapy no está instalado. Instálalo con: pip install scapy")
    print(f"Error detallado: {e}")
    SCAPY_AVAILABLE = False
except Exception as e:
    print(f"⚠️ Error cargando Scapy: {e}")
    SCAPY_AVAILABLE = False

from .device import NetworkDevice

class NetworkScanner:
    def __init__(self):
        self.devices = []
        self.is_scanning = False
        self.scan_thread = None
        self.on_scan_complete = None
        self.continuous_scanning = False
        
    def check_scapy_permissions(self):
        """Verifica si tenemos permisos para usar Scapy"""
        if not SCAPY_AVAILABLE:
            return False
            
        if platform.system() in ["Linux", "Darwin"]:
            try:
                test_socket = socket.socket(socket.AF_PACKET, socket.SOCK_RAW)
                test_socket.close()
                return True
            except PermissionError:
                print("❌ Permisos insuficientes. Ejecuta con sudo o como administrador")
                return False
            except Exception:
                return True
        return True
    
    def get_network_range(self):
        """Detecta automáticamente el rango de la red local"""
        try:
            # Método más confiable
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            ip_parts = local_ip.split('.')
            network_range = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
            
            print(f"🔍 IP local: {local_ip}")
            print(f"🔍 Rango de red: {network_range}")
            return network_range
            
        except Exception as e:
            print(f"❌ No se pudo detectar el rango: {e}")
            try:
                hostname = socket.gethostname()
                local_ip = socket.gethostbyname(hostname)
                ip_parts = local_ip.split('.')
                network_range = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
                return network_range
            except:
                return '192.168.1.0/24'
    
    def ping_sweep(self, network_range=None):
        """Método alternativo usando ping sweep"""
        if not network_range:
            network_range = self.get_network_range()
            
        network_parts = network_range.split('.')
        base_ip = '.'.join(network_parts[:3])
        
        print(f"🔄 Realizando ping sweep en {base_ip}.1-254")
        
        devices = []
        
        for i in range(1, 255):
            ip = f"{base_ip}.{i}"
            
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, '1', '-W', '1', ip]
            
            try:
                result = subprocess.run(command, capture_output=True, text=True, timeout=1)
                if result.returncode == 0:
                    print(f"✅ Dispositivo encontrado: {ip}")
                    
                    # Obtener MAC
                    mac = self._get_mac_from_ip(ip)
                    
                    # Obtener hostname mejorado
                    hostname = self._get_enhanced_hostname(ip)
                    
                    # Obtener vendor
                    vendor = self._get_vendor_from_mac(mac) if mac else "Desconocido"
                    
                    device = NetworkDevice(
                        ip=ip,
                        mac=mac or "00:00:00:00:00:00",
                        hostname=hostname,
                        vendor=vendor,
                        status='online',
                        last_seen=datetime.now()
                    )
                    devices.append(device)
            except:
                pass
                
        return devices
    
    def _get_enhanced_hostname(self, ip):
        """Obtiene el hostname mejorado del dispositivo"""
        # Primero intentar DNS inverso
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            if hostname and hostname != ip:
                # Limpiar hostname
                clean = re.sub(r'\.(lan|local|home|localdomain)$', '', hostname, flags=re.IGNORECASE)
                return clean
        except (socket.herror, socket.gaierror):
            pass
        
        # Para Windows, intentar NetBIOS
        if platform.system() == "Windows":
            try:
                result = subprocess.run(['nbtstat', '-A', ip], 
                                      capture_output=True, text=True, timeout=3)
                for line in result.stdout.split('\n'):
                    if '<00>' in line and 'UNIQUE' in line:
                        parts = line.split()
                        if len(parts) > 0:
                            nb_name = parts[0].strip()
                            if nb_name and nb_name != ip:
                                return nb_name
            except:
                pass
        
        # Intentar con ping -a (Windows)
        if platform.system() == "Windows":
            try:
                result = subprocess.run(['ping', '-a', '-n', '1', ip],
                                      capture_output=True, text=True, timeout=3)
                for line in result.stdout.split('\n'):
                    if 'Pinging' in line and '[' not in line:
                        name = line.split('Pinging')[1].split()[0]
                        if name and name != ip:
                            clean = re.sub(r'\.(lan|local|home)$', '', name, flags=re.IGNORECASE)
                            return clean
            except:
                pass
        
        # Si todo falla, usar IP
        return f"Host-{ip.split('.')[-1]}"
    
    def _get_mac_from_ip(self, ip):
        """Obtiene la MAC address de una IP usando ARP cache"""
        try:
            if platform.system() == "Windows":
                result = subprocess.run(['arp', '-a', ip], capture_output=True, text=True)
                for line in result.stdout.split('\n'):
                    if ip in line:
                        parts = line.split()
                        if len(parts) >= 3:
                            mac = parts[1].replace('-', ':')
                            if len(mac) == 17:
                                return mac
            else:
                result = subprocess.run(['arp', '-n', ip], capture_output=True, text=True)
                for line in result.stdout.split('\n'):
                    if ip in line:
                        parts = line.split()
                        if len(parts) >= 3:
                            return parts[2]
        except:
            return None
        return None
    
    def scan_network(self, network_range=None, use_scapy=True):
        """
        Escanea la red en busca de dispositivos
        """
        if not network_range:
            network_range = self.get_network_range()
        
        print(f"🔄 Iniciando escaneo en: {network_range}")
        self.is_scanning = True
        
        # Intentar con Scapy si está disponible
        if use_scapy and SCAPY_AVAILABLE and self.check_scapy_permissions():
            devices = self._scan_with_scapy_enhanced(network_range)
        else:
            print("⚠️  Usando método alternativo (ping sweep)")
            devices = self.ping_sweep(network_range)
        
        self.is_scanning = False
        return devices
    
    def _scan_with_scapy_enhanced(self, network_range):
        """Escaneo usando Scapy - Versión mejorada"""
        try:
            # Crear paquete ARP request
            arp_request = ARP(pdst=network_range)
            broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
            arp_request_broadcast = broadcast / arp_request
        
            # Enviar paquetes
            print("📡 Enviando paquetes ARP...")
            answered_list = srp(
                arp_request_broadcast, 
                timeout=3,
                verbose=0,
                retry=1
            )[0]
            
            print(f"✅ Recibidas {len(answered_list)} respuestas ARP")
        
            new_devices = []
        
            for sent, received in answered_list:
                ip = received.psrc
                mac = received.hwsrc
            
                # Verificar si existe
                existing_device = self.find_device_by_mac(mac)
            
                if existing_device and existing_device.is_blocked:
                    print(f"🚫 Dispositivo bloqueado: {ip}")
                    # Verificar estado real del bloqueo
                    self._check_block_status(existing_device)
                    new_devices.append(existing_device)
                    continue
                    
                if existing_device:
                    # Actualizar dispositivo existente
                    existing_device.last_seen = datetime.now()
                    
                    # Verificar si está realmente bloqueado
                    if existing_device.is_blocked:
                        self._check_block_status(existing_device)
                    else:
                        existing_device.status = 'online'
                    
                    new_devices.append(existing_device)
                    print(f"📱 Dispositivo actualizado: {ip}")
                else:
                    # Crear nuevo dispositivo
                    hostname = self._get_enhanced_hostname(ip)
                    vendor = self._get_vendor_from_mac(mac)
                    
                    device = NetworkDevice(
                        ip=ip,
                        mac=mac,
                        hostname=hostname,
                        vendor=vendor,
                        status='online',
                        last_seen=datetime.now()
                    )
                    new_devices.append(device)
                    print(f"🆕 Nuevo dispositivo: {ip} ({hostname})")
                
            # Añadir dispositivos bloqueados que no respondieron
            for device in self.devices:
                if device.is_blocked and device not in new_devices:
                    print(f"📋 Manteniendo dispositivo bloqueado: {device.ip}")
                    new_devices.append(device)
            
            self.devices = new_devices
            return new_devices
        
        except Exception as e:
            print(f"❌ Error con Scapy: {e}")
            import traceback
            traceback.print_exc()
            return self.ping_sweep(network_range)
    
    def _check_block_status(self, device):
        """Verifica el estado real del bloqueo de un dispositivo"""
        try:
            if platform.system() == "Windows":
                result = subprocess.run(['ping', '-n', '1', '-w', '500', device.ip],
                                      capture_output=True, text=True, timeout=1)
            else:
                result = subprocess.run(['ping', '-c', '1', '-W', '1', device.ip],
                                      capture_output=True, text=True, timeout=1)
            
            if result.returncode == 0:
                device.status = 'blocked_partial'
                print(f"   ⚠️  Responde al ping (bloqueo parcial)")
            else:
                device.status = 'blocked_full'
                print(f"   ✅ No responde (bloqueo completo)")
                
        except:
            device.status = 'blocked'
            print(f"   ❓ Error verificando estado")
    
    def _get_vendor_from_mac(self, mac_address):
        """Identifica el fabricante a partir de la MAC"""
        vendor_db = {
            '00:50:56': 'VMware',
            '00:0c:29': 'VMware',
            '00:1b:44': 'Apple',
            '00:1d:4f': 'Apple',
            '00:23:12': 'Apple',
            '00:25:00': 'Apple',
            'a4:5e:60': 'Apple',
            'ac:bc:32': 'Apple',
            'b8:e8:56': 'Apple',
            'fc:f1:52': 'Samsung',
            '50:1a:c5': 'Samsung',
            'cc:46:d6': 'Cisco',
            '00:1b:21': 'Cisco',
            '00:1c:0e': 'Cisco',
            '00:1d:45': 'Cisco',
            '00:1e:13': 'Cisco',
            '00:21:55': 'Cisco',
            '00:22:55': 'Cisco',
            '00:23:eb': 'Cisco',
            '00:24:14': 'Cisco',
            '00:26:0b': 'Cisco',
            '00:50:b6': 'Dell',
            '00:1e:4f': 'Dell',
            '00:21:70': 'Dell',
            '00:24:e8': 'Dell',
            '00:26:b9': 'Dell',
            '00:12:3f': 'Microsoft',
            '00:15:5d': 'Microsoft',
            '00:17:fa': 'Microsoft',
            '00:1d:d8': 'Microsoft',
            '00:22:48': 'Microsoft',
            '00:25:ae': 'Microsoft',
            '00:50:f2': 'Microsoft',
            '00:03:ff': 'Microsoft',
            '00:0d:3a': 'Microsoft',
            '14:98:77': 'TP-Link',
            '00:1d:0f': 'TP-Link',
            '00:21:27': 'TP-Link',
            '00:23:cd': 'TP-Link',
            '00:26:4a': 'TP-Link',
            '00:17:9a': 'Netgear',
            '00:1b:2f': 'Netgear',
            '00:22:3f': 'Netgear',
            '00:24:b2': 'Netgear',
            '00:26:f2': 'Netgear',
            '00:18:f8': 'Sony',
            '00:1a:80': 'Sony',
            '00:24:8b': 'LG Electronics',
            '00:1f:6b': 'LG Electronics',
            '00:60:b3': 'Linksys',
            '00:13:10': 'Linksys',
            '00:19:70': 'Linksys',
            '00:21:29': 'Linksys',
            '00:25:9c': 'Linksys',
        }
        
        if not mac_address:
            return "Desconocido"
            
        mac_normalized = mac_address.lower().replace('-', ':')
        if len(mac_normalized) >= 8:
            mac_prefix = mac_normalized[:8]
            return vendor_db.get(mac_prefix, "Desconocido")
        
        return "Desconocido"
    
    def start_continuous_scan(self, interval=60, callback=None):
        """Inicia escaneo continuo"""
        self.on_scan_complete = callback
        self.continuous_scanning = True
        
        def scan_loop():
            while self.continuous_scanning:
                try:
                    devices = self.scan_network()
                    if callback:
                        callback(devices)
                except Exception as e:
                    print(f"❌ Error en escaneo continuo: {e}")
                
                time.sleep(interval)
        
        self.scan_thread = threading.Thread(target=scan_loop, daemon=True)
        self.scan_thread.start()
        print(f"🔄 Escaneo continuo iniciado (intervalo: {interval}s)")
    
    def stop_continuous_scan(self):
        """Detiene el escaneo continuo"""
        self.continuous_scanning = False
        if self.scan_thread:
            self.scan_thread.join(timeout=5)
        print("⏹️ Escaneo continuo detenido")
    
    def get_device_statistics(self):
        """Genera estadísticas de los dispositivos"""
        total = len(self.devices)
        vendors = {}
        
        for device in self.devices:
            vendor = device.vendor
            vendors[vendor] = vendors.get(vendor, 0) + 1
        
        return {
            'total_devices': total,
            'vendors': vendors,
            'online_devices': len([d for d in self.devices if 'online' in d.status]),
            'blocked_devices': len([d for d in self.devices if d.is_blocked]),
            'scan_time': datetime.now()
        }
    
    def find_device_by_ip(self, ip_address):
        """Busca un dispositivo por IP"""
        for device in self.devices:
            if device.ip == ip_address:
                return device
        return None
    
    def find_device_by_mac(self, mac_address):
        """Busca un dispositivo por MAC"""
        if not mac_address:
            return None
            
        mac_normalized = mac_address.lower().replace('-', ':')
        for device in self.devices:
            if device.mac and device.mac.lower().replace('-', ':') == mac_normalized:
                return device
        return None