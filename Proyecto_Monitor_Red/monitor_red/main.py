#!/usr/bin/env python3
"""
Network Monitor Pro - Versión simplificada y funcional
"""
import sys
import os
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def setup_environment():
    """Configura el entorno"""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Añadir subcarpetas al path
    subfolders = ['core', 'ui', 'utils']
    for folder in subfolders:
        path = os.path.join(current_dir, folder)
        if path not in sys.path:
            sys.path.insert(0, path)
    
    logger.info("Network Monitor Pro iniciado")
    logger.info(f"Directorio: {current_dir}")

def check_dependencies():
    """Verifica dependencias"""
    try:
        import customtkinter
        logger.info("CustomTkinter - OK")
    except ImportError:
        logger.error("CustomTkinter - FALTANTE")
        return False
        
    try:
        import scapy.all
        logger.info("Scapy - OK")
    except ImportError:
        logger.error("Scapy - FALTANTE")
        return False
        
    return True

def main():
    """Función principal"""
    try:
        # Configurar entorno
        setup_environment()
        
        # Verificar dependencias
        if not check_dependencies():
            input("Instala dependencias: pip install customtkinter scapy\nPresiona Enter para salir...")
            return 1
        
        # Importar módulos
        from core.scanner import NetworkScanner
        from ui.main_window import MainApp
        from utils.helpers import is_admin
        
        logger.info("Todos los módulos cargados correctamente")
        
        # Verificar permisos
        if not is_admin():
            logger.warning("Ejecutando sin privilegios de administrador")
        
        # Iniciar aplicación
        logger.info("Iniciando interfaz de usuario...")
        app = MainApp()
        app.run()
        
        logger.info("Aplicación finalizada")
        return 0
        
    except ImportError as e:
        logger.error(f"Error importando: {e}")
        input("Presiona Enter para salir...")
        return 1
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()
        input("Presiona Enter para salir...")
        return 1

# Esta línea es IMPORTANTE para que funcione con Monitor_red.py
if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)