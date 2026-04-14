# -*- coding: utf-8 -*-
"""
Punto de entrada principal del Sistema de Gestión Residencial.
Inicializa la aplicación y muestra la ventana principal.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import customtkinter as ctk
    from ui_main import VentanaPrincipal
    
    def main():
        """Función principal que inicia la aplicación."""
        print("=" * 50)
        print("  SISTEMA DE GESTIÓN RESIDENCIAL TORONTO")
        print("=" * 50)
        print()
        print("Iniciando aplicación...")
        print()
        
        app = VentanaPrincipal()
        app.ejecutar()
    
    if __name__ == "__main__":
        main()

except ImportError as e:
    print("ERROR: No se pudo importar customtkinter")
    print()
    print("Por favor, instale las dependencias ejecutando:")
    print("  pip install -r requirements.txt")
    print()
    print(f"Error específico: {e}")
    input("\nPresione Enter para salir...")

except Exception as e:
    print(f"ERROR: {e}")
    input("\nPresione Enter para salir...")
