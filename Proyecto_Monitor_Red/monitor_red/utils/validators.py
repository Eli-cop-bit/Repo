"""
Funciones de validación para datos de red
"""
import re
import socket

def is_valid_ipv4(ip_address):
    """
    Valida una dirección IPv4
    Args:
        ip_address (str): Dirección IP a validar
    Returns:
        bool: True si es una IPv4 válida
    """
    try:
        socket.inet_pton(socket.AF_INET, ip_address)
        return True
    except socket.error:
        return False

def is_valid_ipv6(ip_address):
    """
    Valida una dirección IPv6
    Args:
        ip_address (str): Dirección IP a validar  
    Returns:
        bool: True si es una IPv6 válida
    """
    try:
        socket.inet_pton(socket.AF_INET6, ip_address)
        return True
    except socket.error:
        return False

def is_valid_mac(mac_address):
    """
    Valida una dirección MAC
    Args:
        mac_address (str): Dirección MAC a validar
    Returns:
        bool: True si es una MAC válida
    """
    if not mac_address:
        return False
    
    # Patrones comunes de MAC
    patterns = [
        r'^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$',  # 00:00:00:00:00:00
        r'^([0-9A-Fa-f]{4}\.){2}([0-9A-Fa-f]{4})$',    # 0000.0000.0000
        r'^[0-9A-Fa-f]{12}$'                           # 000000000000
    ]
    
    for pattern in patterns:
        if re.match(pattern, mac_address):
            return True
    
    return False

def is_valid_hostname(hostname):
    """
    Valida un nombre de host
    Args:
        hostname (str): Hostname a validar
    Returns:
        bool: True si es un hostname válido
    """
    if not hostname or hostname == 'Desconocido':
        return False
    
    if len(hostname) > 255:
        return False
    
    # El hostname no puede empezar ni terminar con guión
    if hostname.startswith('-') or hostname.endswith('-'):
        return False
    
    # Solo permite letras, números y guiones
    allowed = re.compile(r'^[a-zA-Z0-9-\.]+$')
    return allowed.match(hostname) is not None

def is_valid_network_range(network_range):
    """
    Valida un rango de red en formato CIDR
    Args:
        network_range (str): Rango de red (ej: 192.168.1.0/24)
    Returns:
        bool: True si es un rango válido
    """
    try:
        if '/' not in network_range:
            return False
        
        ip_part, cidr_part = network_range.split('/')
        
        if not is_valid_ipv4(ip_part):
            return False
        
        cidr = int(cidr_part)
        if not (0 <= cidr <= 32):
            return False
        
        return True
    except:
        return False

def validate_port(port):
    """
    Valida un número de puerto
    Args:
        port (int): Número de puerto
    Returns:
        bool: True si es un puerto válido
    """
    try:
        port_num = int(port)
        return 1 <= port_num <= 65535
    except:
        return False

def sanitize_filename(filename):
    """
    Sanitiza un nombre de archivo para que sea seguro
    Args:
        filename (str): Nombre de archivo a sanitizar
    Returns:
        str: Nombre de archivo sanitizado
    """
    # Caracteres no permitidos en nombres de archivo
    invalid_chars = '<>:"/\\|?*'
    
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Limitar longitud
    if len(filename) > 255:
        filename = filename[:255]
    
    return filename

def is_localhost(ip_address):
    """
    Verifica si una IP es localhost
    Args:
        ip_address (str): Dirección IP
    Returns:
        bool: True si es localhost
    """
    return ip_address in ['127.0.0.1', '::1', 'localhost']

def is_multicast_ip(ip_address):
    """
    Verifica si una IP es multicast
    Args:
        ip_address (str): Dirección IP
    Returns:
        bool: True si es multicast
    """
    try:
        if is_valid_ipv4(ip_address):
            first_octet = int(ip_address.split('.')[0])
            return 224 <= first_octet <= 239
        elif is_valid_ipv6(ip_address):
            return ip_address.startswith('ff')
    except:
        pass
    return False

def is_broadcast_ip(ip_address):
    """
    Verifica si una IP es broadcast
    Args:
        ip_address (str): Dirección IP
    Returns:
        bool: True si es broadcast
    """
    return ip_address.endswith('.255') or ip_address == '255.255.255.255'

# Lista de funciones exportadas
__all__ = [
    'is_valid_ipv4',
    'is_valid_ipv6', 
    'is_valid_mac',
    'is_valid_hostname',
    'is_valid_network_range',
    'validate_port',
    'sanitize_filename',
    'is_localhost',
    'is_multicast_ip',
    'is_broadcast_ip'
]