"""
MONITOR DE RED - APLICACIÓN PRINCIPAL
"""
import os
import sys
import tkinter as tk
from tkinter import messagebox
import traceback

#  CONFIGURACIÓN DE RUTAS PARA EJECUTABLE
if getattr(sys, 'frozen', False):
    # Si estamos en un ejecutable de PyInstaller
    application_path = sys._MEIPASS
else:
    # Si estamos en desarrollo
    application_path = os.path.dirname(os.path.abspath(__file__))

# Añadir rutas al path para importaciones
sys.path.insert(0, application_path)
sys.path.insert(0, os.path.join(application_path, 'monitor_red'))

def check_dependencies():
    """Verifica que todas las dependencias estén instaladas"""
    missing_deps = []
    
    try:
        import customtkinter
    except ImportError:
        missing_deps.append("customtkinter")
    
    try:
        import scapy
    except ImportError:
        missing_deps.append("scapy")
    
    try:
        import packaging
    except ImportError:
        missing_deps.append("packaging")
    
    return missing_deps

def main():
    """Función principal de la aplicación"""
    try:
        print("🚀 Iniciando Network Monitor Pro...")
        
        # Verificar dependencias primero
        missing = check_dependencies()
        if missing:
            error_msg = f"Faltan las siguientes dependencias:\n{', '.join(missing)}\n\n"
            error_msg += "Instala con:\n"
            for dep in missing:
                error_msg += f"pip install {dep}\n"
            
            print(f"❌ {error_msg}")
            
            # Mostrar mensaje de error
            root = tk.Tk()
            root.withdraw()  # Ocultar ventana principal
            messagebox.showerror("Dependencias Faltantes", error_msg)
            root.destroy()
            return 1
        
        print("✅ Todas las dependencias están instaladas")
        
        # Importar los módulos principales
        import customtkinter as ctk
        from monitor_red.ui.main_window import MainWindow
        
        print("✅ Módulos importados correctamente")
        
        # Configurar CustomTkinter
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        
        print("🎨 Creando aplicación principal...")
        
        # Crear y ejecutar la aplicación - USANDO run() en lugar de mainloop()
        app = MainWindow()
        print("✅ Aplicación creada, iniciando...")
        app.run()  # ✅ CORRECCIÓN: Usar run() en lugar de mainloop()
        
        print("👋 Aplicación cerrada correctamente")
        return 0
        
    except ImportError as e:
        error_msg = f"Error de importación:\n{str(e)}\n\n"
        error_msg += "Asegúrate de que la estructura de carpetas es correcta:\n"
        error_msg += "monitor_red/\n  core/\n  ui/\n    components/"
        
        print(f"❌ {error_msg}")
        print("Traceback completo:")
        traceback.print_exc()
        
        # Mostrar error
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error de Importación", error_msg)
        root.destroy()
        return 1
        
    except Exception as e:
        error_msg = f"Error inesperado:\n{str(e)}"
        
        print(f"❌ {error_msg}")
        print("Traceback completo:")
        traceback.print_exc()
        
        # Mostrar error detallado
        detailed_error = f"{error_msg}\n\nTraceback:\n{traceback.format_exc()}"
        
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Error Inesperado", error_msg)
        root.destroy()
        return 1

if __name__ == "__main__":
    # Ejecutar la aplicación y devolver código de salida
    exit_code = main()
    sys.exit(exit_code)