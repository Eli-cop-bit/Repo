"""
Ventana principal optimizada - Sin buscador y con espacio optimizado
"""
import sys
import os

# Añadir path para imports
current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

import customtkinter as ctk
from core.scanner import NetworkScanner
from ui.components.device_list import DeviceList
from ui.components.stats_panel import StatsPanel
import threading
from datetime import datetime
import time

class MainWindow:
    def __init__(self):
        # Configuración inicial
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Crear ventana principal
        self.root = ctk.CTk()
        self.root.title("Network Monitor Pro")
        self.root.geometry("1100x750")  # Ventana un poco más pequeña
        self.root.minsize(900, 600)
        
        # Inicializar componentes
        self.scanner = NetworkScanner()
        self.devices = []
        self.is_scanning = False
        self.auto_scan_active = False
        self.auto_scan_interval = 60
        self.scan_count = 0
        
        # Configurar la interfaz optimizada
        self.setup_compact_ui()
        
    def setup_compact_ui(self):
        """Configura interfaz optimizada sin espacio desperdiciado"""
        # Layout principal más compacto
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        
        # Barra lateral izquierda compacta
        self.sidebar = ctk.CTkFrame(self.root, width=180, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.sidebar.grid_rowconfigure(6, weight=1)
        
        # Logo más pequeño
        self.logo_label = ctk.CTkLabel(
            self.sidebar, 
            text="Network\nMonitor",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=15, pady=(20, 15))
        
        # Botón principal de escaneo
        self.scan_button = ctk.CTkButton(
            self.sidebar,
            text="🔍 ESCANEAR",
            command=self.start_single_scan,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.scan_button.grid(row=1, column=0, padx=15, pady=5)
        
        # Botón de escaneo automático
        self.auto_scan_button = ctk.CTkButton(
            self.sidebar,
            text="▶ AUTO-SCAN",
            command=self.toggle_auto_scan,
            height=35,
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        )
        self.auto_scan_button.grid(row=2, column=0, padx=15, pady=5)
        
        # Configuración de intervalo compacta
        interval_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        interval_frame.grid(row=3, column=0, padx=15, pady=10)
        
        ctk.CTkLabel(interval_frame, text="Intervalo:", font=ctk.CTkFont(size=11)).grid(row=0, column=0, sticky="w")
        
        self.interval_var = ctk.StringVar(value="60")
        self.interval_entry = ctk.CTkEntry(
            interval_frame,
            textvariable=self.interval_var,
            width=60,
            height=28
        )
        self.interval_entry.grid(row=0, column=1, padx=(5, 0))
        
        # Información de estado compacta
        status_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        status_frame.grid(row=4, column=0, padx=15, pady=10, sticky="w")
        
        self.status_icon = ctk.CTkLabel(
            status_frame,
            text="●",
            text_color="gray",
            font=ctk.CTkFont(size=12)
        )
        self.status_icon.grid(row=0, column=0, padx=(0, 5))
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Inactivo",
            text_color="gray",
            font=ctk.CTkFont(size=11)
        )
        self.status_label.grid(row=0, column=1)
        
        # Contador de dispositivos
        self.device_count_label = ctk.CTkLabel(
            self.sidebar,
            text="0 dispositivos",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.device_count_label.grid(row=5, column=0, padx=15, pady=5)
        
        # Información de red
        self.network_label = ctk.CTkLabel(
            self.sidebar,
            text="Red local",
            text_color="#ff9800",
            font=ctk.CTkFont(size=10)
        )
        self.network_label.grid(row=7, column=0, padx=15, pady=(20, 10))
        
        # Area principal
        self.main_area = ctk.CTkFrame(self.root, corner_radius=0)
        self.main_area.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)
        
        # Barra superior mínima
        self.top_bar = ctk.CTkFrame(self.main_area, height=50)
        self.top_bar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        self.top_bar.grid_columnconfigure(1, weight=1)
        
        # Información de red actual
        self.network_info_label = ctk.CTkLabel(
            self.top_bar,
            text="Red: Detectando...",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.network_info_label.grid(row=0, column=0, padx=15, pady=10, sticky="w")
        
        # Último escaneo
        self.last_scan_label = ctk.CTkLabel(
            self.top_bar,
            text="Escaneo: Nunca",
            text_color="gray",
            font=ctk.CTkFont(size=11)
        )
        self.last_scan_label.grid(row=0, column=1, padx=15, pady=10, sticky="e")
        
        # Tabs principales
        self.tabview = ctk.CTkTabview(self.main_area)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=5, pady=(0, 5))
        
        # Pestañas
        self.devices_tab = self.tabview.add("Dispositivos")
        self.stats_tab = self.tabview.add("Estadísticas")
        
        # Configurar pestañas
        self.devices_tab.grid_rowconfigure(0, weight=1)
        self.devices_tab.grid_columnconfigure(0, weight=1)
        
        self.stats_tab.grid_rowconfigure(0, weight=1)
        self.stats_tab.grid_columnconfigure(0, weight=1)
        
        # Inicializar componentes
        self.device_list = DeviceList(self.devices_tab)
        self.device_list.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        
        self.stats_panel = StatsPanel(self.stats_tab)
        self.stats_panel.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
    def start_single_scan(self):
        """Inicia un escaneo único"""
        if not self.is_scanning and not self.auto_scan_active:
            self.is_scanning = True
            self.scan_button.configure(state="disabled", text="ESCANEANDO...")
            self.status_icon.configure(text_color="yellow")
            self.status_label.configure(text="Escaneando", text_color="yellow")
            self.network_info_label.configure(text="Red: Escaneando...")
            
            # Ejecutar en hilo separado
            thread = threading.Thread(target=self.perform_scan)
            thread.daemon = True
            thread.start()
    
    def perform_scan(self):
        """Ejecuta el escaneo en segundo plano"""
        try:
            devices = self.scanner.scan_network()
            self.root.after(0, self.update_ui_after_scan, devices, False)
        except Exception as e:
            self.root.after(0, self.scan_failed, str(e))
    
    def update_ui_after_scan(self, devices, is_auto_scan=False):
        """Actualiza la interfaz después del escaneo"""
        self.devices = devices
    
        if not is_auto_scan:
            self.is_scanning = False
    
        # Contar dispositivos
        blocked_count = len([d for d in devices if d.is_blocked])
        active_count = len(devices) - blocked_count
    
        # Actualizar componentes
        self.device_list.update_devices(devices)
        self.stats_panel.update_stats(devices)
    
        # Actualizar labels
        self.device_count_label.configure(text=f"{active_count} activos\n{blocked_count} bloqueados")
    
        if is_auto_scan:
            self.scan_count += 1
            self.status_icon.configure(text_color="blue")
            self.status_label.configure(text=f"Auto-Scan #{self.scan_count}", text_color="blue")
            self.scan_button.configure(state="disabled", text="AUTO-ACTIVO")
        else:
            self.status_icon.configure(text_color="green")
            self.status_label.configure(text="Completado", text_color="green")
            if not self.auto_scan_active:
                self.scan_button.configure(state="normal", text="🔍 ESCANEAR")
    
        # Actualizar información de red
        current_time = datetime.now().strftime("%H:%M:%S")
        network_range = self.scanner.get_network_range()
    
        if is_auto_scan:
            self.last_scan_label.configure(text=f"Auto #{self.scan_count} - {current_time}")
            self.network_info_label.configure(text=f"Red: {network_range} (Auto)")
        else:
            self.last_scan_label.configure(text=f"Escaneo: {current_time}")
            self.network_info_label.configure(text=f"Red: {network_range}")
    
        # Actualizar etiqueta de red
        self.network_label.configure(text=f"Red: {network_range.split('.')[2]}")
    
    def scan_failed(self, error_message):
        """Maneja errores del escaneo"""
        self.is_scanning = False
        self.status_icon.configure(text_color="red")
        self.status_label.configure(text="Error", text_color="red")
        if not self.auto_scan_active:
            self.scan_button.configure(state="normal", text="🔍 ESCANEAR")
        self.network_info_label.configure(text="Red: Error")
        print(f"Error en escaneo: {error_message}")
    
    def toggle_auto_scan(self):
        """Activa/desactiva el escaneo automático"""
        if not self.auto_scan_active:
            self.start_auto_scan()
        else:
            self.stop_auto_scan()
    
    def start_auto_scan(self):
        """Inicia el escaneo automático"""
        try:
            interval = int(self.interval_var.get())
            if interval < 10:
                interval = 10
                self.interval_var.set("10")
            
            self.auto_scan_interval = interval
            self.auto_scan_active = True
            self.scan_count = 0
            
            # Actualizar interfaz
            self.auto_scan_button.configure(
                text="⏸ DETENER", 
                fg_color="#d32f2f", 
                hover_color="#b71c1c"
            )
            self.interval_entry.configure(state="disabled")
            self.scan_button.configure(state="disabled")
            
            # Iniciar escaneo automático
            self.auto_scan_thread = threading.Thread(target=self.auto_scan_loop, daemon=True)
            self.auto_scan_thread.start()
            
        except ValueError:
            self.interval_var.set("60")
    
    def stop_auto_scan(self):
        """Detiene el escaneo automático"""
        self.auto_scan_active = False
        
        # Actualizar interfaz
        self.auto_scan_button.configure(
            text="▶ AUTO-SCAN", 
            fg_color="#2e7d32", 
            hover_color="#1b5e20"
        )
        self.interval_entry.configure(state="normal")
        self.scan_button.configure(state="normal")
        self.status_icon.configure(text_color="gray")
        self.status_label.configure(text="Inactivo", text_color="gray")
    
    def auto_scan_loop(self):
        """Bucle principal del escaneo automático"""
        while self.auto_scan_active:
            try:
                devices = self.scanner.scan_network()
                self.root.after(0, self.update_ui_after_scan, devices, True)
                
                for i in range(self.auto_scan_interval):
                    if not self.auto_scan_active:
                        break
                    time.sleep(1)
                    
            except Exception as e:
                print(f"Error en escaneo automático: {e}")
                time.sleep(10)
    
    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        if self.auto_scan_active:
            self.stop_auto_scan()
        self.root.destroy()
    
    def run(self):
        """Inicia la aplicación"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

if __name__ == "__main__":
    app = MainWindow()
    app.run()