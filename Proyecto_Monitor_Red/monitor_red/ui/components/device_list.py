"""
Componente de lista de dispositivos con estado de bloqueo mejorado
"""
import customtkinter as ctk
from tkinter import messagebox
import threading
from datetime import datetime
import platform
import subprocess

class DeviceList(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent)
        
        self.devices = []
        self.parent = parent
        
        # Configurar layout
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Crear widgets optimizados
        self.create_compact_widgets()
        
    def create_compact_widgets(self):
        """Crea widgets optimizados para ahorrar espacio"""
        # Frame compacto para filtros
        self.filter_frame = ctk.CTkFrame(self, fg_color="transparent", height=40)
        self.filter_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="ew")
        self.filter_frame.grid_columnconfigure(0, weight=1)
        
        # Botones de filtro en una sola línea compacta
        self.filter_all = ctk.CTkButton(
            self.filter_frame,
            text="Todos",
            width=70,
            height=32,
            command=lambda: self.filter_devices("all")
        )
        self.filter_all.grid(row=0, column=0, padx=(0, 5))
        
        self.filter_online = ctk.CTkButton(
            self.filter_frame, 
            text="Online",
            width=70,
            height=32,
            command=lambda: self.filter_devices("online")
        )
        self.filter_online.grid(row=0, column=1, padx=5)
        
        self.filter_blocked = ctk.CTkButton(
            self.filter_frame,
            text="Bloqueados",
            width=85,
            height=32,
            command=lambda: self.filter_devices("blocked")
        )
        self.filter_blocked.grid(row=0, column=2, padx=(5, 0))
        
        # Contador de dispositivos en la misma línea
        self.device_count_label = ctk.CTkLabel(
            self.filter_frame,
            text="0 dispositivos",
            font=ctk.CTkFont(size=12)
        )
        self.device_count_label.grid(row=0, column=3, padx=(20, 0), sticky="e")
        
        # Frame para la tabla - sin padding extra
        self.table_frame = ctk.CTkFrame(self)
        self.table_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="nsew")
        self.table_frame.grid_rowconfigure(0, weight=1)
        self.table_frame.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame compacto
        self.devices_scrollable = ctk.CTkScrollableFrame(
            self.table_frame,
            fg_color="transparent"
        )
        self.devices_scrollable.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.devices_scrollable.grid_columnconfigure(0, weight=1)
        
        # Contenedor para dispositivos sin margen extra
        self.devices_container = ctk.CTkFrame(self.devices_scrollable, fg_color="transparent")
        self.devices_container.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.devices_container.grid_columnconfigure(0, weight=1)
        
    def update_devices(self, devices):
        """Actualiza la lista de dispositivos"""
        self.devices = devices
        self.display_devices(devices)
        
    def display_devices(self, devices):
        """Muestra los dispositivos en la interfaz de forma compacta"""
        # Limpiar dispositivos anteriores
        for widget in self.devices_container.winfo_children():
            widget.destroy()
        
        if not devices:
            empty_label = ctk.CTkLabel(
                self.devices_container,
                text="No se encontraron dispositivos",
                text_color="gray"
            )
            empty_label.grid(row=0, column=0, padx=10, pady=10)
            return
        
        # Mostrar cada dispositivo de forma compacta
        for i, device in enumerate(devices):
            self.create_compact_device_widget(device, i)
        
        # Actualizar contador
        blocked_count = len([d for d in devices if d.is_blocked])
        self.device_count_label.configure(
            text=f"{len(devices)} disp. ({blocked_count} bloq.)"
        )
    
    def create_compact_device_widget(self, device, row):
        """Crea widget compacto para dispositivo con estado mejorado"""
        frame = ctk.CTkFrame(self.devices_container, height=70)
        frame.grid(row=row, column=0, padx=5, pady=3, sticky="ew")
        frame.grid_columnconfigure(1, weight=1)
        frame.grid_propagate(False)
        
        # Guardar referencia al dispositivo
        frame.device_ref = device
        
        # Determinar color y estado según bloqueo
        if device.is_blocked:
            # Verificar estado real del bloqueo
            connection_status, bg_color, status_color = self._get_blocked_device_status(device)
            
            if "PARCIAL" in connection_status:
                status_text = "⚠️ BLOQUEADO PARCIAL"
                status_icon = "⚠️"
            elif "COMPLETAMENTE" in connection_status:
                status_text = "🔴 BLOQUEADO TOTAL"
                status_icon = "🔴"
            else:
                status_text = "🚫 BLOQUEADO"
                status_icon = "🚫"
                
        elif device.status == "online":
            bg_color = ("#d4edda", "#155724")  # Verde online
            status_text = "✅ ONLINE"
            status_color = "#28a745"
            status_icon = "✅"
            connection_status = "🟢 CONEXIÓN ESTABLE"
        else:
            bg_color = ("#f5f5f5", "#424242")  # Gris offline
            status_text = "⚫ OFFLINE"
            status_color = "#6c757d"
            status_icon = "⚫"
            connection_status = "⚫ DESCONECTADO"
        
        frame.configure(fg_color=bg_color)
        
        # Columna 0: Icono e IP
        left_frame = ctk.CTkFrame(frame, fg_color="transparent", width=160)
        left_frame.grid(row=0, column=0, padx=(10, 5), pady=8, sticky="w")
        left_frame.grid_propagate(False)
        
        # Icono de estado y hostname
        hostname_label = ctk.CTkLabel(
            left_frame,
            text=f"{status_icon} {device.hostname[:18]}",
            font=ctk.CTkFont(weight="bold", size=12),
            text_color=status_color
        )
        hostname_label.grid(row=0, column=0, sticky="w")
        
        # Estado de conexión REAL
        if device.is_blocked:
            connection_label = ctk.CTkLabel(
                left_frame,
                text=connection_status,
                font=ctk.CTkFont(size=10, weight="bold"),
                text_color=status_color
            )
            connection_label.grid(row=1, column=0, sticky="w", pady=(2, 0))
        
        # IP y MAC
        ip_mac_text = f"IP: {device.ip} | MAC: {device.mac[:8]}..."
        ip_mac_label = ctk.CTkLabel(
            left_frame,
            text=ip_mac_text,
            font=ctk.CTkFont(size=10),
            text_color="#616161"
        )
        ip_mac_label.grid(row=2 if not device.is_blocked else 2, column=0, sticky="w", pady=(2, 0))
        
        # Columna 1: Información adicional
        info_frame = ctk.CTkFrame(frame, fg_color="transparent")
        info_frame.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        # Fabricante y tipo
        vendor_type_text = f"{device.vendor} | {device.get_device_type()}"
        vendor_label = ctk.CTkLabel(
            info_frame,
            text=vendor_type_text[:25],
            font=ctk.CTkFont(size=10),
            text_color="#757575"
        )
        vendor_label.grid(row=0, column=0, sticky="w")
        
        # Si está bloqueado, mostrar métodos aplicados
        if device.is_blocked:
            blocked_info = ""
            if hasattr(device, 'firewall_rules') and device.firewall_rules:
                blocked_info += "Firewall ✓ "
            if hasattr(device, 'router_managed') and device.router_managed:
                blocked_info += "Router ✓ "
            if hasattr(device, 'arp_processes') and device.arp_processes:
                blocked_info += "ARP ✓ "
            
            if blocked_info:
                blocked_label = ctk.CTkLabel(
                    info_frame,
                    text=blocked_info,
                    font=ctk.CTkFont(size=9, weight="bold"),
                    text_color=status_color
                )
                blocked_label.grid(row=1, column=0, sticky="w", pady=(2, 0))
        
        # Última vez visto
        last_seen = device.last_seen.strftime("%H:%M") if isinstance(device.last_seen, datetime) else "Nunca"
        time_text = f"Visto: {last_seen}"
        time_label = ctk.CTkLabel(
            info_frame,
            text=time_text,
            font=ctk.CTkFont(size=9),
            text_color="#9e9e9e"
        )
        time_label.grid(row=2 if not device.is_blocked or not blocked_info else 2, column=0, sticky="w", pady=(2, 0))
        
        # Columna 2: Botones de acción
        action_frame = ctk.CTkFrame(frame, fg_color="transparent", width=180)
        action_frame.grid(row=0, column=2, padx=(5, 10), pady=8, sticky="e")
        action_frame.grid_propagate(False)
        
        if device.is_blocked:
            block_button = ctk.CTkButton(
                action_frame,
                text="🔓 DESBLOQUEAR",
                width=100,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color="#198754",
                hover_color="#157347",
                command=lambda d=device: self.unblock_device(d)
            )
        else:
            block_button = ctk.CTkButton(
                action_frame,
                text="🚫 BLOQUEAR",
                width=100,
                height=28,
                font=ctk.CTkFont(size=11),
                fg_color="#dc3545",
                hover_color="#c82333",
                command=lambda d=device: self.block_device(d)
            )
        
        block_button.grid(row=0, column=0, padx=(0, 5))
        
        # Botón de verificación
        verify_button = ctk.CTkButton(
            action_frame,
            text="🔍",
            width=28,
            height=28,
            font=ctk.CTkFont(size=12),
            command=lambda d=device: self.verify_block_status(d)
        )
        verify_button.grid(row=0, column=1, padx=(0, 5))
        
        # Botón de info
        info_button = ctk.CTkButton(
            action_frame,
            text="i",
            width=28,
            height=28,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda d=device: self.show_device_info(d)
        )
        info_button.grid(row=0, column=2)
    
    def _get_blocked_device_status(self, device):
        """Determina el estado real de un dispositivo bloqueado"""
        try:
            # Intentar ping al dispositivo
            if platform.system() == "Windows":
                result = subprocess.run(['ping', '-n', '1', '-w', '500', device.ip],
                                      capture_output=True, text=True, timeout=1)
            else:
                result = subprocess.run(['ping', '-c', '1', '-W', '1', device.ip],
                                      capture_output=True, text=True, timeout=1)
            
            if result.returncode == 0:
                # Responde al ping - bloqueo parcial
                return "🟡 BLOQUEADO PARCIAL", ("#fff3cd", "#856404"), "#ffc107"
            else:
                # No responde - bloqueo completo
                return "🔴 COMPLETAMENTE BLOQUEADO", ("#f8d7da", "#721c24"), "#dc3545"
                
        except:
            # Error al verificar
            return "🚫 BLOQUEADO", ("#f8d7da", "#721c24"), "#dc3545"
    
    def block_device(self, device):
        """Bloquea un dispositivo"""
        if messagebox.askyesno(
            "Confirmar bloqueo",
            f"¿Estás seguro de que quieres bloquear el dispositivo?\n\n"
            f"📱 Dispositivo: {device.hostname}\n"
            f"🔢 IP: {device.ip}\n"
            f"🔗 MAC: {device.mac}\n\n"
            f"Esto aislará el dispositivo de la red e Internet."
        ):
            # Ejecutar en un hilo separado para no bloquear la interfaz
            def block_thread():
                try:
                    success = device.block_device()
                    self.after(0, self.on_block_complete, device, success)
                except Exception as e:
                    self.after(0, self.on_block_error, device, str(e))
            
            threading.Thread(target=block_thread, daemon=True).start()
    
    def unblock_device(self, device):
        """Desbloquea un dispositivo"""
        if messagebox.askyesno(
            "Confirmar desbloqueo",
            f"¿Estás seguro de que quieres desbloquear el dispositivo?\n\n"
            f"📱 Dispositivo: {device.hostname}\n"
            f"🔢 IP: {device.ip}"
        ):
            def unblock_thread():
                try:
                    success = device.unblock_device()
                    self.after(0, self.on_unblock_complete, device, success)
                except Exception as e:
                    self.after(0, self.on_unblock_error, device, str(e))
            
            threading.Thread(target=unblock_thread, daemon=True).start()
    
    def on_block_complete(self, device, success):
        """Maneja la finalización del bloqueo"""
        if success:
            messagebox.showinfo(
                "Bloqueo exitoso",
                f"El dispositivo {device.hostname} ({device.ip}) ha sido bloqueado.\n"
                f"Ya no podrá acceder a la red ni a Internet."
            )
            # Actualizar la interfaz
            self.update_device_status(device, blocked=True)
        else:
            messagebox.showwarning(
                "Bloqueo parcial",
                f"El dispositivo {device.hostname} fue marcado como bloqueado,\n"
                f"pero algunas medidas de bloqueo pueden no haberse aplicado completamente."
            )
            self.update_device_status(device, blocked=True)
    
    def on_block_error(self, device, error):
        """Maneja errores en el bloqueo"""
        messagebox.showerror(
            "Error en bloqueo",
            f"No se pudo bloquear el dispositivo {device.hostname}:\n{error}"
        )
    
    def on_unblock_complete(self, device, success):
        """Maneja la finalización del desbloqueo"""
        if success:
            messagebox.showinfo(
                "Desbloqueo exitoso",
                f"El dispositivo {device.hostname} ha sido desbloqueado.\n"
                f"Ahora puede acceder a la red normalmente."
            )
            self.update_device_status(device, blocked=False)
        else:
            messagebox.showwarning(
                "Desbloqueo parcial",
                f"El dispositivo {device.hostname} fue desbloqueado,\n"
                f"pero algunas reglas pueden no haberse eliminado completamente."
            )
            self.update_device_status(device, blocked=False)
    
    def on_unblock_error(self, device, error):
        """Maneja errores en el desbloqueo"""
        messagebox.showerror(
            "Error en desbloqueo",
            f"No se pudo desbloquear el dispositivo {device.hostname}:\n{error}"
        )
    
    def update_device_status(self, device, blocked):
        """Actualiza el estado de bloqueo de un dispositivo"""
        for d in self.devices:
            if d.mac == device.mac:
                d.is_blocked = blocked
                d.blocked_at = datetime.now() if blocked else None
                break
        
        # Volver a mostrar dispositivos
        self.display_devices(self.devices)
    
    def verify_block_status(self, device):
        """Verifica el estado real del bloqueo de un dispositivo"""
        import subprocess
        
        # Crear ventana de verificación
        verify_window = ctk.CTkToplevel(self)
        verify_window.title(f"Verificando: {device.hostname}")
        verify_window.geometry("500x400")
        
        # Hacer la ventana modal
        verify_window.transient(self.winfo_toplevel())
        verify_window.grab_set()
        
        # Frame principal
        main_frame = ctk.CTkFrame(verify_window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Título
        title = ctk.CTkLabel(
            main_frame,
            text=f"🔍 Verificando bloqueo de {device.hostname}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=(0, 20))
        
        # Área de resultados
        result_text = ctk.CTkTextbox(main_frame, height=200)
        result_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Insertar información inicial
        result_text.insert("1.0", f"Verificando estado de bloqueo...\n")
        result_text.insert("end", f"Dispositivo: {device.hostname}\n")
        result_text.insert("end", f"IP: {device.ip}\n")
        result_text.insert("end", f"MAC: {device.mac}\n")
        result_text.insert("end", f"\n{'='*40}\n\n")
        
        # Ejecutar pruebas en un hilo separado
        def run_tests():
            results = []
            
            # 1. Test de Ping
            result_text.insert("end", "1. 🔍 Test de PING...\n")
            try:
                if platform.system() == "Windows":
                    result = subprocess.run(['ping', '-n', '2', '-w', '1000', device.ip],
                                          capture_output=True, text=True, timeout=3)
                else:
                    result = subprocess.run(['ping', '-c', '2', '-W', '1', device.ip],
                                          capture_output=True, text=True, timeout=3)
                
                if result.returncode == 0:
                    results.append("❌ RESPONDE AL PING (bloqueo parcial)")
                    result_text.insert("end", "   ❌ El dispositivo responde al ping\n")
                else:
                    results.append("✅ NO RESPONDE AL PING (bloqueo total)")
                    result_text.insert("end", "   ✅ No responde al ping - bien aislado\n")
            except:
                results.append("⚠️ ERROR EN TEST PING")
                result_text.insert("end", "   ⚠️ Error al realizar ping\n")
            
            # 2. Test ARP
            result_text.insert("end", "\n2. 🔍 Verificando cache ARP...\n")
            try:
                if platform.system() == "Windows":
                    result = subprocess.run(['arp', '-a', device.ip],
                                          capture_output=True, text=True, timeout=2)
                    if device.mac.lower() in result.stdout.lower():
                        results.append("⚠️ EN CACHE ARP")
                        result_text.insert("end", "   ⚠️ Aparece en cache ARP\n")
                    else:
                        results.append("✅ NO EN CACHE ARP")
                        result_text.insert("end", "   ✅ No aparece en cache ARP\n")
            except:
                results.append("⚠️ ERROR ARP")
                result_text.insert("end", "   ⚠️ Error verificando ARP\n")
            
            # 3. Verificar métodos de bloqueo aplicados
            result_text.insert("end", "\n3. 🔍 Métodos de bloqueo aplicados...\n")
            
            if device.is_blocked:
                result_text.insert("end", "   ✅ Marcado como bloqueado en la app\n")
            else:
                result_text.insert("end", "   ❌ NO marcado como bloqueado\n")
            
            if hasattr(device, 'firewall_rules') and device.firewall_rules:
                result_text.insert("end", f"   ✅ {len(device.firewall_rules)} reglas firewall\n")
            else:
                result_text.insert("end", "   ❌ Sin reglas firewall\n")
            
            if hasattr(device, 'router_managed') and device.router_managed:
                result_text.insert("end", "   ✅ Bloqueado en router\n")
            else:
                result_text.insert("end", "   ❌ NO bloqueado en router\n")
            
            # Resumen
            result_text.insert("end", f"\n{'='*40}\n")
            result_text.insert("end", "📊 RESUMEN DEL BLOQUEO:\n\n")
            
            for result in results:
                result_text.insert("end", f"{result}\n")
            
            # Recomendaciones
            result_text.insert("end", f"\n💡 RECOMENDACIONES:\n")
            if "RESPONDE AL PING" in str(results):
                result_text.insert("end", "• Ejecuta la app COMO ADMINISTRADOR\n")
                result_text.insert("end", "• Configura filtro MAC en tu router\n")
                result_text.insert("end", "• Usa ARP spoofing más agresivo\n")
            else:
                result_text.insert("end", "• El bloqueo está funcionando correctamente\n")
                result_text.insert("end", "• Mantén la app ejecutándose para ARP spoofing\n")
            
            result_text.configure(state="disabled")
        
        # Iniciar pruebas
        test_thread = threading.Thread(target=run_tests, daemon=True)
        test_thread.start()
        
        # Botón de cerrar
        close_button = ctk.CTkButton(
            main_frame,
            text="Cerrar",
            command=verify_window.destroy
        )
        close_button.pack(pady=10)
    
    def show_device_info(self, device):
        """Muestra información detallada del dispositivo en ventana compacta"""
        info_window = ctk.CTkToplevel(self)
        info_window.title(f"Info: {device.hostname}")
        info_window.geometry("450x350")
        
        # Hacer la ventana modal
        info_window.transient(self.winfo_toplevel())
        info_window.grab_set()
        
        # Frame principal
        main_frame = ctk.CTkFrame(info_window)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Título
        title = ctk.CTkLabel(
            main_frame,
            text=f"📱 {device.hostname}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=(0, 15))
        
        # Información compacta
        status_icon = "🔴" if device.is_blocked else "🟢" if device.status == "online" else "⚫"
        status_text = "BLOQUEADO" if device.is_blocked else "ONLINE" if device.status == "online" else "OFFLINE"
        
        info_text = f"""
{status_icon} Estado: {status_text}
🔢 IP: {device.ip}
🔗 MAC: {device.mac}
🏭 Fabricante: {device.vendor}
📟 Tipo: {device.get_device_type()}

📅 Primera detección: {device.first_seen.strftime('%d/%m %H:%M')}
⏰ Última vez: {device.last_seen.strftime('%d/%m %H:%M') if isinstance(device.last_seen, datetime) else 'Nunca'}

{'🔒' if device.is_blocked else '🔓'} Bloqueo: {'ACTIVO' if device.is_blocked else 'INACTIVO'}
"""
        
        if device.is_blocked and device.blocked_at:
            info_text += f"⏱️  Bloqueado desde: {device.blocked_at.strftime('%d/%m %H:%M')}\n"
            if hasattr(device, 'firewall_rules') and device.firewall_rules:
                info_text += f"🛡️  Reglas firewall: {len(device.firewall_rules)}\n"
            if hasattr(device, 'router_managed') and device.router_managed:
                info_text += "📡 Bloqueado en router: SÍ\n"
        
        info_label = ctk.CTkLabel(
            main_frame,
            text=info_text,
            justify="left",
            font=ctk.CTkFont(size=12)
        )
        info_label.pack(pady=10, padx=15, fill="both", expand=True)
        
        # Botón de cerrar
        close_button = ctk.CTkButton(
            main_frame,
            text="Cerrar",
            width=100,
            command=info_window.destroy
        )
        close_button.pack(pady=10)
    
    def on_search_changed(self, *args):
        """Filtra dispositivos según la búsqueda"""
        search_text = self.search_var.get().lower()
        
        if not search_text:
            self.display_devices(self.devices)
            return
        
        filtered = []
        for device in self.devices:
            if (search_text in device.ip.lower() or 
                search_text in device.hostname.lower() or
                search_text in device.mac.lower() or
                search_text in device.vendor.lower()):
                filtered.append(device)
        
        self.display_devices(filtered)
    
    def filter_devices(self, filter_type):
        """Filtra dispositivos por tipo"""
        if filter_type == "online":
            filtered = [d for d in self.devices if d.status == "online" and not d.is_blocked]
        elif filter_type == "blocked":
            filtered = [d for d in self.devices if d.is_blocked]
        else:  # all
            filtered = self.devices
        
        self.display_devices(filtered)