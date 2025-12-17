"""
Funciones auxiliares y helpers para la aplicación - Versión sin netifaces
"""
import socket
import subprocess
import platform
from datetime import datetime, timedelta
import os
import re
from .constants import VENDOR_DATABASE

def get_system_platform():
    """
    Detecta el sistema operativo actual
    Returns:
        str: 'windows', 'linux', 'mac', o 'unknown'
    """
    system = platform.system().lower()
    if system == 'windows':
        return 'windows'
    elif system == 'linux':
        return 'linux'
    elif system == 'darwin':
        return 'mac'
    else:
        return 'unknown'

def is_admin():
    """
    Verifica si la aplicación se ejecuta con privilegios de administrador
    Returns:
        bool: True si tiene privilegios de administrador
    """
    try:
        if get_system_platform() == 'windows':
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        else:
            return os.geteuid() == 0
    except:
        return False

def get_default_gateway():
    """
    Obtiene la dirección IP del gateway por defecto
    Returns:
        str: IP del gateway o None si no se puede determinar
    """
    try:
        if get_system_platform() == 'windows':
            # Windows
            result = subprocess.check_output('ipconfig', shell=True, stderr=subprocess.DEVNULL).decode('latin-1', errors='ignore')
            for line in result.split('\n'):
                if 'Puerta de enlace predeterminada' in line or 'Default Gateway' in line:
                    parts = line.split(':')
                    if len(parts) > 1:
                        gateway = parts[1].strip()
                        if gateway and gateway != '':
                            return gateway
        else:
            # Linux/Mac
            result = subprocess.check_output('ip route | grep default', shell=True, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore')
            if result:
                parts = result.split()
                if len(parts) > 2:
                    return parts[2]
    except Exception as e:
        print(f"❌ Error obteniendo gateway: {e}")
    
    return '192.168.1.1'  # Gateway común por defecto

def get_dns_servers():
    """
    Obtiene los servidores DNS configurados
    Returns:
        list: Lista de servidores DNS
    """
    dns_servers = []
    try:
        if get_system_platform() == 'windows':
            result = subprocess.check_output('ipconfig /all', shell=True, stderr=subprocess.DEVNULL).decode('latin-1', errors='ignore')
            lines = result.split('\n')
            for i, line in enumerate(lines):
                if 'DNS Servers' in line or 'Servidores DNS' in line:
                    # Buscar en las siguientes líneas
                    for j in range(i+1, min(i+5, len(lines))):
                        if ':' in lines[j]:
                            dns_ip = lines[j].split(':')[-1].strip()
                            if dns_ip and dns_ip != '':
                                dns_servers.append(dns_ip)
                                break
        else:
            # Linux - leer /etc/resolv.conf
            with open('/etc/resolv.conf', 'r') as f:
                for line in f:
                    if line.startswith('nameserver'):
                        dns_servers.append(line.split()[1])
    except Exception as e:
        print(f"❌ Error obteniendo DNS: {e}")
    
    # DNS por defecto si no se encontraron
    if not dns_servers:
        dns_servers = ['8.8.8.8', '1.1.1.1']
    
    return dns_servers

def format_mac_address(mac):
    """
    Formatea una dirección MAC a formato estándar
    Args:
        mac (str): Dirección MAC en cualquier formato
    Returns:
        str: MAC formateada (00:00:00:00:00:00)
    """
    if not mac or mac == 'Desconocido' or mac == '00:00:00:00:00:00':
        return '00:00:00:00:00:00'
    
    try:
        # Limpiar y normalizar
        mac = mac.lower().replace('-', '').replace(':', '').replace('.', '').strip()
        
        # Verificar longitud
        if len(mac) != 12:
            return '00:00:00:00:00:00'
        
        # Formatear con dos puntos cada dos caracteres
        return ':'.join(mac[i:i+2] for i in range(0, 12, 2))
    except:
        return '00:00:00:00:00:00'

def get_vendor_from_mac(mac_address):
    """
    Identifica el fabricante a partir de la dirección MAC
    Args:
        mac_address (str): Dirección MAC
    Returns:
        str: Nombre del fabricante
    """
    if not mac_address or mac_address == '00:00:00:00:00:00':
        return "Desconocido"
    
    try:
        mac_normalized = format_mac_address(mac_address)
        mac_prefix = mac_normalized[:8].upper()  # Primeros 3 bytes
        return VENDOR_DATABASE.get(mac_prefix, "Desconocido")
    except:
        return "Desconocido"

def is_private_ip(ip_address):
    """
    Verifica si una IP es privada (RFC 1918)
    Args:
        ip_address (str): Dirección IP a verificar
    Returns:
        bool: True si es una IP privada
    """
    try:
        if not ip_address or ip_address == 'Desconocido':
            return False
            
        ip_parts = ip_address.split('.')
        if len(ip_parts) != 4:
            return False
            
        first = int(ip_parts[0])
        second = int(ip_parts[1])
        
        if first == 10:
            return True
        elif first == 172 and 16 <= second <= 31:
            return True
        elif first == 192 and second == 168:
            return True
        elif first == 169 and second == 254:  # Link-local
            return True
        return False
    except:
        return False

def human_readable_time(dt):
    """
    Convierte datetime a formato legible
    Args:
        dt (datetime): Fecha/hora
    Returns:
        str: Tiempo en formato legible
    """
    if not dt:
        return "Nunca"
    
    try:
        now = datetime.now()
        if isinstance(dt, str):
            # Intentar convertir string a datetime
            try:
                dt = datetime.fromisoformat(dt.replace('Z', '+00:00'))
            except:
                return "Fecha inválida"
        
        diff = now - dt
        
        if diff < timedelta(minutes=1):
            return "Hace un momento"
        elif diff < timedelta(hours=1):
            minutes = int(diff.total_seconds() / 60)
            return f"Hace {minutes} min"
        elif diff < timedelta(days=1):
            hours = int(diff.total_seconds() / 3600)
            return f"Hace {hours} h"
        elif diff < timedelta(days=7):
            days = diff.days
            return f"Hace {days} día(s)"
        else:
            return dt.strftime("%d/%m/%Y %H:%M")
    except:
        return "Nunca"

def calculate_network_stats(devices):
    """
    Calcula estadísticas de la red a partir de los dispositivos
    Args:
        devices (list): Lista de dispositivos NetworkDevice
    Returns:
        dict: Estadísticas de la red
    """
    try:
        total = len(devices)
        vendors = {}
        device_types = {}
        
        for device in devices:
            # Contar por fabricante
            vendor = device.vendor if hasattr(device, 'vendor') else "Desconocido"
            vendors[vendor] = vendors.get(vendor, 0) + 1
            
            # Contar por tipo de dispositivo
            device_type = device.get_device_type() if hasattr(device, 'get_device_type') else "Otro"
            device_types[device_type] = device_types.get(device_type, 0) + 1
        
        most_common_vendor = max(vendors, key=vendors.get) if vendors else "Ninguno"
        most_common_type = max(device_types, key=device_types.get) if device_types else "Ninguno"
        
        return {
            'total_devices': total,
            'online_devices': total,  # Todos están online en el escaneo actual
            'vendors': vendors,
            'device_types': device_types,
            'scan_time': datetime.now(),
            'most_common_vendor': most_common_vendor,
            'most_common_type': most_common_type
        }
    except Exception as e:
        print(f"❌ Error calculando estadísticas: {e}")
        return {
            'total_devices': 0,
            'online_devices': 0,
            'vendors': {},
            'device_types': {},
            'scan_time': datetime.now(),
            'most_common_vendor': "Ninguno",
            'most_common_type': "Ninguno"
        }

def export_devices_to_csv(devices, filename="network_devices.csv"):
    """
    Exporta la lista de dispositivos a archivo CSV
    Args:
        devices (list): Lista de NetworkDevice
        filename (str): Nombre del archivo
    Returns:
        bool: True si la exportación fue exitosa
    """
    try:
        import csv
        
        # Sanitizar nombre de archivo
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['IP', 'MAC', 'Hostname', 'Fabricante', 'Estado', 'Última Vez', 'Tipo']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for device in devices:
                last_seen = device.last_seen.strftime("%Y-%m-%d %H:%M:%S") if hasattr(device.last_seen, 'strftime') else str(device.last_seen)
                device_type = device.get_device_type() if hasattr(device, 'get_device_type') else "Otro"
                
                writer.writerow({
                    'IP': getattr(device, 'ip', 'Desconocido'),
                    'MAC': getattr(device, 'mac', '00:00:00:00:00:00'),
                    'Hostname': getattr(device, 'hostname', 'Desconocido'),
                    'Fabricante': getattr(device, 'vendor', 'Desconocido'),
                    'Estado': getattr(device, 'status', 'Desconocido'),
                    'Última Vez': last_seen,
                    'Tipo': device_type
                })
        
        print(f"📤 Dispositivos exportados a {filename}")
        return True
        
    except Exception as e:
        print(f"❌ Error exportando a CSV: {e}")
        return False

def get_network_interfaces():
    """
    Obtiene información sobre las interfaces de red disponibles
    SIN USAR NETIFACES - Usando comandos del sistema
    Returns:
        list: Lista de interfaces de red
    """
    interfaces = []
    try:
        system_platform = get_system_platform()
        
        if system_platform == 'windows':
            # Windows - usar ipconfig
            result = subprocess.check_output('ipconfig', shell=True, stderr=subprocess.DEVNULL).decode('latin-1', errors='ignore')
            current_interface = None
            
            for line in result.split('\n'):
                line = line.strip()
                if line and not line.startswith(' '):
                    # Nueva interfaz - buscar líneas que contengan "adapter"
                    if 'adapter' in line.lower() or 'adaptador' in line.lower():
                        current_interface = line.replace(':', '').strip()
                elif current_interface and ('ipv4' in line.lower() or 'dirección ip' in line.lower()):
                    # Extraer IP
                    if ':' in line:
                        ip_part = line.split(':')[-1].strip()
                        if ip_part and ip_part != '' and not ip_part.startswith('fe80'):  # Ignorar IPv6 link-local
                            interfaces.append({
                                'name': current_interface,
                                'ip': ip_part
                            })
                            current_interface = None  # Reset para siguiente interfaz
            
            # Si no se encontraron interfaces, agregar una por defecto
            if not interfaces:
                interfaces.append({
                    'name': 'Ethernet',
                    'ip': '192.168.1.100'
                })
        
        else:
            # Linux/Mac - usar ip addr
            try:
                result = subprocess.check_output('ip addr show', shell=True, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore')
                current_interface = None
                
                for line in result.split('\n'):
                    line = line.strip()
                    if line and not line.startswith(' '):
                        # Nueva interfaz - línea como "2: eth0: ..."
                        if ':' in line and not 'link/ether' in line:
                            parts = line.split(':')
                            if len(parts) >= 2:
                                current_interface = parts[1].strip()
                    elif current_interface and 'inet ' in line and not 'inet6' in line:
                        # Línea con IPv4 - "inet 192.168.1.100/24 ..."
                        parts = line.split()
                        if len(parts) >= 2:
                            ip_with_mask = parts[1]
                            ip = ip_with_mask.split('/')[0]
                            if ip != '127.0.0.1':  # Ignorar loopback
                                interfaces.append({
                                    'name': current_interface,
                                    'ip': ip
                                })
            except:
                # Fallback simple
                interfaces.append({
                    'name': 'eth0',
                    'ip': '192.168.1.100'
                })
    
    except Exception as e:
        print(f"❌ Error obteniendo interfaces: {e}")
        # Devolver interfaz por defecto
        interfaces.append({
            'name': 'Default',
            'ip': '192.168.1.100'
        })
    
    return interfaces

def get_local_ip():
    """
    Obtiene la IP local del equipo
    Returns:
        str: Dirección IP local
    """
    try:
        # Conectar a un DNS público para determinar la IP de salida
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except:
        try:
            # Fallback: usar hostname
            return socket.gethostbyname(socket.gethostname())
        except:
            return "192.168.1.100"  # IP por defecto

# Lista de funciones exportadas
__all__ = [
    'get_system_platform',
    'is_admin', 
    'get_default_gateway',
    'get_dns_servers',
    'format_mac_address',
    'get_vendor_from_mac',
    'is_private_ip',
    'human_readable_time',
    'calculate_network_stats',
    'export_devices_to_csv',
    'get_network_interfaces',
    'get_local_ip'
]