# -*- coding: utf-8 -*-
"""
Módulo de configuración global del Sistema de Gestión Residencial.
Contiene constantes, paleta de colores y estilos para la interfaz.
"""

import customtkinter as ctk

# =============================================================================
# CONFIGURACIÓN DE TEMA OSCURO
# =============================================================================

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# =============================================================================
# PALETA DE COLORES - TEMA OSCURO MODERNO
# =============================================================================

COLORES = {
    'fondo_principal': '#1a1a2e',
    'fondo_secundario': '#16213e',
    'fondo_widget': '#0f3460',
    'fondo_hover': '#1a4a7a',
    'acento': '#e94560',
    'acento_hover': '#ff6b6b',
    'exito': '#00d9a5',
    'advertencia': '#ffc107',
    'error': '#ff4757',
    'texto_principal': '#ffffff',
    'texto_secundario': '#a0a0a0',
    'borde': '#e94560',
    'entrada_fondo': '#0f3460',
    'entrada_texto': '#ffffff',
    'tabla_encabezado': '#e94560',
    'tabla_fila': '#16213e',
    'tabla_fila_alternada': '#1a2a4e',
    'tabla_seleccion': '#0f3460',
}

# =============================================================================
# ESTILOS DE FUENTES
# =============================================================================

FUENTES = {
    'titulo': ('Segoe UI', 24, 'bold'),
    'subtitulo': ('Segoe UI', 18, 'bold'),
    'encabezado': ('Segoe UI', 14, 'bold'),
    'cuerpo': ('Segoe UI', 12),
    'etiqueta': ('Segoe UI', 11),
    'boton': ('Segoe UI', 12, 'bold'),
    'pequeno': ('Segoe UI', 10),
}

# =============================================================================
# DIMENSIONES ESTÁNDAR
# =============================================================================

DIMENSIONES = {
    'ventana_principal': {'ancho': 1000, 'alto': 700},
    'ventana_secundaria': {'ancho': 1000, 'alto': 750},
    'boton_alto': 40,
    'boton_ancho': 180,
    'entrada_alto': 40,
    'margen': 20,
    'margen_chico': 10,
    'margen_grande': 30,
    'borde_redondo': 10,
}

# =============================================================================
# CONFIGURACIÓN DE VENTANAS
# =============================================================================

ICONOS = {
    'unidades': '📋',
    'propietarios': '👤',
    'residentes': '👥',
    'contratistas': '🔧',
    'parqueaderos': '🚗',
    'agregar': '➕',
    'editar': '✏️',
    'eliminar': '🗑️',
    'guardar': '💾',
    'cancelar': '❌',
    'buscar': '🔍',
    'actualizar': '🔄',
}

# =============================================================================
# RUTA DE BASE DE DATOS
# =============================================================================

DB_PATH = 'residencial.db'
