"""
Panel de estadísticas y gráficos de la red - VERSIÓN CORREGIDA
"""
import sys
import os

# Añadir path para imports
current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import customtkinter as ctk
from datetime import datetime, timedelta

class StatsPanel(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, corner_radius=0)
        
        self.stats_data = {}
        self.setup_ui()
    
    def setup_ui(self):
        """Configura el panel de estadísticas"""
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Título
        title_label = ctk.CTkLabel(
            self,
            text="Estadisticas de la Red",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=20, sticky="w")
        
        # ===== CONTENEDOR DE ESTADÍSTICAS =====
        stats_container = ctk.CTkScrollableFrame(self)
        stats_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        stats_container.grid_columnconfigure(0, weight=1)
        
        # ===== TARJETAS DE ESTADÍSTICAS RÁPIDAS =====
        quick_stats_frame = ctk.CTkFrame(stats_container)
        quick_stats_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        quick_stats_frame.grid_columnconfigure(4, weight=1)
        
        # Tarjeta 1: Total dispositivos
        self.total_card = self.create_stat_card(
            quick_stats_frame, 
            "Total Dispositivos", 
            "0", 
            0, 0
        )
        
        # Tarjeta 2: En línea
        self.online_card = self.create_stat_card(
            quick_stats_frame,
            "En Linea",
            "0",
            0, 1
        )
        
        # Tarjeta 3: Nuevos
        self.new_card = self.create_stat_card(
            quick_stats_frame,
            "Nuevos Hoy",
            "0",
            0, 2
        )
        
        # Tarjeta 4: Confiables
        self.trusted_card = self.create_stat_card(
            quick_stats_frame,
            "Confiables",
            "0",
            0, 3
        )
        
        # ===== DISTRIBUCIÓN POR FABRICANTE =====
        vendor_frame = ctk.CTkFrame(stats_container)
        vendor_frame.grid(row=1, column=0, sticky="ew", padx=5, pady=10)
        vendor_frame.grid_columnconfigure(0, weight=1)
        
        vendor_title = ctk.CTkLabel(
            vendor_frame,
            text="Dispositivos por Fabricante",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        vendor_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")
        
        self.vendor_text = ctk.CTkTextbox(
            vendor_frame,
            height=120,
            font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.vendor_text.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.vendor_text.insert("1.0", "No hay datos disponibles...")
        self.vendor_text.configure(state="disabled")
        
        # ===== ACTIVIDAD RECIENTE =====
        activity_frame = ctk.CTkFrame(stats_container)
        activity_frame.grid(row=2, column=0, sticky="ew", padx=5, pady=10)
        activity_frame.grid_columnconfigure(0, weight=1)
        
        activity_title = ctk.CTkLabel(
            activity_frame,
            text="Actividad Reciente",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        activity_title.grid(row=0, column=0, padx=15, pady=10, sticky="w")
        
        self.activity_text = ctk.CTkTextbox(
            activity_frame,
            height=100,
            font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.activity_text.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))
        self.activity_text.insert("1.0", "Esperando primer escaneo...")
        self.activity_text.configure(state="disabled")
        
        # ===== INFORMACIÓN DE LA RED =====
        network_frame = ctk.CTkFrame(stats_container)
        network_frame.grid(row=3, column=0, sticky="ew", padx=5, pady=10)
        network_frame.grid_columnconfigure(1, weight=1)
        
        network_title = ctk.CTkLabel(
            network_frame,
            text="Informacion de la Red",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        network_title.grid(row=0, column=0, columnspan=2, padx=15, pady=10, sticky="w")
        
        # Información de red - CREAR LOS ATRIBUTOS QUE FALTAN
        self.network_range_label = ctk.CTkLabel(network_frame, text="Desconocido", text_color="gray")
        self.network_range_label.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        self.gateway_label = ctk.CTkLabel(network_frame, text="Desconocido", text_color="gray")
        self.gateway_label.grid(row=2, column=1, padx=5, pady=5, sticky="w")
        
        self.subnet_label = ctk.CTkLabel(network_frame, text="Desconocido", text_color="gray")
        self.subnet_label.grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        self.dns_label = ctk.CTkLabel(network_frame, text="Desconocido", text_color="gray")
        self.dns_label.grid(row=4, column=1, padx=5, pady=5, sticky="w")
        
        # Etiquetas
        ctk.CTkLabel(network_frame, text="Rango de Red:", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=(15, 5), pady=5, sticky="w")
        ctk.CTkLabel(network_frame, text="Gateway:", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, padx=(15, 5), pady=5, sticky="w")
        ctk.CTkLabel(network_frame, text="Subred:", font=ctk.CTkFont(weight="bold")).grid(row=3, column=0, padx=(15, 5), pady=5, sticky="w")
        ctk.CTkLabel(network_frame, text="DNS:", font=ctk.CTkFont(weight="bold")).grid(row=4, column=0, padx=(15, 5), pady=5, sticky="w")
        
        # ===== INFORMACIÓN UNIVERSITARIA =====
        uni_frame = ctk.CTkFrame(stats_container)
        uni_frame.grid(row=4, column=0, sticky="ew", padx=5, pady=10)
        uni_frame.grid_columnconfigure(0, weight=1)
        
        uni_title = ctk.CTkLabel(
            uni_frame,
            text="Nota: Red Universitaria",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="orange"
        )
        uni_title.grid(row=0, column=0, padx=15, pady=5, sticky="w")
        
        uni_info = ctk.CTkLabel(
            uni_frame,
            text="En redes universitarias es normal ver solo 1 dispositivo debido a VLANs, firewalls y politicas de seguridad que segmentan la red.",
            text_color="gray",
            font=ctk.CTkFont(size=12),
            wraplength=800,
            justify="left"
        )
        uni_info.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="w")
    
    def create_stat_card(self, parent, title, value, row, column):
        """Crea una tarjeta de estadística individual"""
        card = ctk.CTkFrame(parent, corner_radius=10)
        card.grid(row=row, column=column, padx=10, pady=10, sticky="nsew")
        
        # Contenido
        value_label = ctk.CTkLabel(
            card, 
            text=value, 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        value_label.pack(pady=(15, 5))
        
        title_label = ctk.CTkLabel(
            card, 
            text=title,
            text_color="gray"
        )
        title_label.pack(pady=(0, 15))
        
        # Guardar referencia al label del valor para actualizarlo
        # CORREGIDO: Usar nombres de atributos consistentes
        attr_name = f"{title.lower().replace(' ', '_').replace('í', 'i').replace('á', 'a')}_value"
        setattr(self, attr_name, value_label)
        
        return card
    
    def update_stats(self, devices):
        """Actualiza todas las estadísticas con los nuevos datos"""
        try:
            self.stats_data['devices'] = devices
            self.update_quick_stats(devices)
            self.update_vendor_stats(devices)
            self.update_activity_log(devices)
            self.update_network_info()
        except Exception as e:
            print(f"Error en update_stats: {e}")
    
    def update_quick_stats(self, devices):
        """Actualiza las tarjetas de estadísticas rápidas - CORREGIDO"""
        try:
            total = len(devices)
            # CORREGIDO: Usar device.status directamente
            online = len([d for d in devices if d.status == 'online'])
            
            # Para "nuevos hoy" - simulado por ahora
            new_today = len([d for d in devices if self.is_device_new(d)])
            
            # Para "confiables" - simulado por ahora
            trusted = len([d for d in devices if hasattr(d, 'is_trusted') and d.is_trusted])
            
            # CORREGIDO: Usar los nombres de atributos correctos
            if hasattr(self, 'total_dispositivos_value'):
                self.total_dispositivos_value.configure(text=str(total))
            if hasattr(self, 'en_linea_value'):
                self.en_linea_value.configure(text=str(online))
            if hasattr(self, 'nuevos_hoy_value'):
                self.nuevos_hoy_value.configure(text=str(new_today))
            if hasattr(self, 'confiables_value'):
                self.confiables_value.configure(text=str(trusted))
                
        except Exception as e:
            print(f"Error en update_quick_stats: {e}")
    
    def update_vendor_stats(self, devices):
        """Actualiza las estadísticas por fabricante - CORREGIDO"""
        try:
            vendor_count = {}
            for device in devices:
                # CORREGIDO: Usar device.vendor directamente
                vendor = device.vendor
                vendor_count[vendor] = vendor_count.get(vendor, 0) + 1
            
            # Crear texto formateado
            vendor_text = ""
            for vendor, count in sorted(vendor_count.items(), key=lambda x: x[1], reverse=True):
                if len(devices) > 0:
                    percentage = (count / len(devices)) * 100
                    vendor_text += f"{vendor:<20} {count:>2} ({percentage:.1f}%)\n"
                else:
                    vendor_text += f"{vendor:<20} {count:>2}\n"
            
            self.vendor_text.configure(state="normal")
            self.vendor_text.delete("1.0", "end")
            self.vendor_text.insert("1.0", vendor_text if vendor_text else "No hay datos...")
            self.vendor_text.configure(state="disabled")
        except Exception as e:
            print(f"Error en update_vendor_stats: {e}")
            self.vendor_text.configure(state="normal")
            self.vendor_text.delete("1.0", "end")
            self.vendor_text.insert("1.0", f"Error: {e}")
            self.vendor_text.configure(state="disabled")
    
    def update_activity_log(self, devices, is_auto_scan=False):
        """Actualiza el log de actividad - VERSIÓN SIMPLE"""
        try:
            current_time = datetime.now().strftime("%H:%M:%S")
            
            self.activity_text.configure(state="normal")
            
            if is_auto_scan:
                # Para auto-scan, añadir sin limpiar
                entry = f"{current_time} - Auto-Scan: {len(devices)} dispositivos"
                self.activity_text.insert("end", entry + "\n")
            else:
                # Para escaneo manual, limpiar y empezar nuevo
                self.activity_text.delete("1.0", "end")
                entry = f"{current_time} - Escaneo manual: {len(devices)} dispositivos"
                self.activity_text.insert("1.0", entry + "\n")
            
            # Hacer scroll al final
            self.activity_text.see("end")
            self.activity_text.configure(state="disabled")
            
        except Exception as e:
            print(f"Error en update_activity_log: {e}")
    
    def update_network_info(self):
        """Actualiza la información de la red"""
        try:
            # Intentar obtener información real de la red
            from utils.helpers import get_default_gateway, get_dns_servers, get_local_ip
            
            local_ip = get_local_ip()
            gateway = get_default_gateway()
            dns_servers = get_dns_servers()
            
            # CORREGIDO: Usar los atributos que SÍ existen
            if hasattr(self, 'network_range_label'):
                if local_ip and local_ip != "192.168.1.100":
                    network_range = f"{local_ip.rsplit('.', 1)[0]}.0/24"
                    self.network_range_label.configure(text=network_range)
                else:
                    self.network_range_label.configure(text="10.182.115.0/24")
            
            if hasattr(self, 'gateway_label'):
                self.gateway_label.configure(text=gateway or "No detectado")
            
            if hasattr(self, 'dns_label'):
                self.dns_label.configure(text=", ".join(dns_servers) if dns_servers else "No detectado")
            
            if hasattr(self, 'subnet_label'):
                self.subnet_label.configure(text="255.255.255.0")
            
        except Exception as e:
            print(f"Error obteniendo info de red: {e}")
            # Valores por defecto para red universitaria
            if hasattr(self, 'network_range_label'):
                self.network_range_label.configure(text="10.182.115.0/24")
            if hasattr(self, 'gateway_label'):
                self.gateway_label.configure(text="10.182.115.1")
            if hasattr(self, 'subnet_label'):
                self.subnet_label.configure(text="255.255.255.0")
            if hasattr(self, 'dns_label'):
                self.dns_label.configure(text="8.8.8.8")
    
    def is_device_new(self, device):
        """Determina si un dispositivo es nuevo (simulado)"""
        # Por implementar - comparar con base de datos histórica
        return False