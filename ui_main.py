# -*- coding: utf-8 -*-
"""
Módulo de interfaz principal para el Sistema de Gestión Residencial.
Ventana principal con menú y botones de acceso rápido a los módulos.
"""

import customtkinter as ctk
from config import COLORES, FUENTES, DIMENSIONES
from database import Database


class VentanaPrincipal:
    """Ventana principal del sistema de gestión."""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Sistema de Gestión Residencial Toronto")
        self.root.geometry(f"{DIMENSIONES['ventana_principal']['ancho']}x{DIMENSIONES['ventana_principal']['alto']}")
        self.root.resizable(True, True)
        self.root.configure(fg_color=COLORES['fondo_principal'])
        
        self.db = Database()
        self.modulos_abiertos = {}
        
        self.configurar_ui()
        self.centrar_ventana()
    
    def centrar_ventana(self):
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        ww = self.root.winfo_width()
        wh = self.root.winfo_height()
        self.root.geometry(f"+{(sw-ww)//2}+{(sh-wh)//2}")
    
    def configurar_ui(self):
        self.crear_barra_menu()
        self.crear_encabezado()
        self.crear_area_botones()
        self.crear_barra_estado()
    
    def crear_barra_menu(self):
        menu_frame = ctk.CTkFrame(self.root, fg_color=COLORES['fondo_secundario'], height=40)
        menu_frame.pack(fill="x")
        menu_frame.pack_propagate(False)
        
        container = ctk.CTkFrame(menu_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=10, pady=5)
        
        ctk.CTkButton(container, text="📁 Archivo", command=self.mostrar_info,
                      fg_color="transparent", hover_color=COLORES['fondo_widget'],
                      text_color=COLORES['texto_principal'], font=FUENTES['cuerpo'],
                      width=80, height=28, corner_radius=5).pack(side="left", padx=2)
        
        ctk.CTkButton(container, text="❓ Ayuda", command=self.mostrar_ayuda,
                      fg_color="transparent", hover_color=COLORES['fondo_widget'],
                      text_color=COLORES['texto_principal'], font=FUENTES['cuerpo'],
                      width=80, height=28, corner_radius=5).pack(side="right", padx=2)
    
    def crear_encabezado(self):
        header = ctk.CTkFrame(self.root, fg_color="transparent")
        header.pack(fill="x", padx=30, pady=(20, 10))
        
        ctk.CTkLabel(header, text="🏢 SISTEMA DE GESTIÓN RESIDENCIAL TORONTO",
                     font=FUENTES['titulo'], text_color=COLORES['texto_principal']).pack()
        
        ctk.CTkLabel(header, text="Administración integral de conjuntos residenciales",
                     font=FUENTES['etiqueta'], text_color=COLORES['texto_secundario']).pack()
    
    def crear_area_botones(self):
        botones_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        botones_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        mods = [
            {'icono': '📋', 'titulo': 'UNIDADES', 'modulo': 'unidades', 'descripcion': 'Gestión de torres y apartamentos'},
            {'icono': '👤', 'titulo': 'PROPIETARIOS', 'modulo': 'propietarios', 'descripcion': 'Registro de dueños'},
            {'icono': '👥', 'titulo': 'RESIDENTES', 'modulo': 'residentes', 'descripcion': 'Registro de habitantes'},
            {'icono': '🔧', 'titulo': 'CONTRATISTAS', 'modulo': 'contratistas', 'descripcion': 'Personal externo'},
            {'icono': '🚗', 'titulo': 'PARQUEADEROS', 'modulo': 'parqueaderos', 'descripcion': 'Asignación de cupos'},
        ]
        
        for i, mod in enumerate(mods):
            fila = i // 3
            columna = i % 3
            
            if i >= 3:
                fila = (i - 3) // 2 + 1
                columna = (i - 3) % 3
                if i == 4:
                    columna = 1
            
            self.crear_boton_modulo(
                botones_frame, mod['icono'], mod['titulo'], mod['descripcion'], mod['modulo'],
                fila=fila if i < 3 else (i - 3) // 2 + 1,
                columna=columna if i < 3 else (i - 3) % 3,
                span=1 if i < 3 else (3 if i == 4 else 1)
            )
    
    def crear_boton_modulo(self, parent, icono, titulo, descripcion, modulo, fila=0, columna=0, span=1):
        btn_frame = ctk.CTkFrame(parent, fg_color=COLORES['fondo_secundario'], corner_radius=15,
                                  border_width=1, border_color=COLORES['acento'])
        btn_frame.grid(row=fila, column=columna, columnspan=span, padx=15, pady=15, sticky="nsew")
        
        for i in range(3):
            parent.rowconfigure(i, weight=1) if fila == 0 else None
            parent.columnconfigure(i, weight=1)
        
        btn_frame.rowconfigure(0, weight=1)
        btn_frame.rowconfigure(1, weight=1)
        btn_frame.rowconfigure(2, weight=1)
        btn_frame.columnconfigure(0, weight=1)
        
        ctk.CTkLabel(btn_frame, text=icono, font=('Segoe UI Emoji', 36)).grid(row=0, column=0, pady=(20, 5))
        ctk.CTkLabel(btn_frame, text=titulo, font=FUENTES['subtitulo'], text_color=COLORES['acento']).grid(row=1, column=0, pady=5)
        ctk.CTkLabel(btn_frame, text=descripcion, font=FUENTES['pequeno'], text_color=COLORES['texto_secundario']).grid(row=2, column=0, pady=(5, 20))
        
        ctk.CTkButton(btn_frame, text="Abrir", command=lambda m=modulo: self.abrir_modulo(m),
                      fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
                      text_color=COLORES['texto_principal'], font=FUENTES['boton'],
                      corner_radius=10, width=120, height=35).grid(row=3, column=0, pady=(5, 20))
    
    def abrir_modulo(self, modulo):
        if modulo in self.modulos_abiertos and self.modulos_abiertos[modulo].winfo_exists():
            self.modulos_abiertos[modulo].lift()
            return
        
        ventana = None
        if modulo == 'unidades':
            from ui_unidades import VentanaUnidades
            ventana = VentanaUnidades(self.root)
        elif modulo == 'propietarios':
            from ui_propietarios import VentanaPropietarios
            ventana = VentanaPropietarios(self.root)
        elif modulo == 'residentes':
            from ui_residentes import VentanaResidentes
            ventana = VentanaResidentes(self.root)
        elif modulo == 'contratistas':
            from ui_contratistas import VentanaContratistas
            ventana = VentanaContratistas(self.root)
        elif modulo == 'parqueaderos':
            from ui_parqueaderos import VentanaParqueaderos
            ventana = VentanaParqueaderos(self.root)
        
        if ventana:
            self.modulos_abiertos[modulo] = ventana
    
    def crear_barra_estado(self):
        estado_frame = ctk.CTkFrame(self.root, fg_color=COLORES['fondo_secundario'], height=35)
        estado_frame.pack(fill="x", side="bottom")
        estado_frame.pack_propagate(False)
        
        container = ctk.CTkFrame(estado_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=20, pady=5)
        
        ctk.CTkLabel(container, text="✓ Sistema listo", font=FUENTES['pequeno'],
                      text_color=COLORES['exito']).pack(side="left")
        ctk.CTkLabel(container, text="│ Base de datos: OK", font=FUENTES['pequeno'],
                      text_color=COLORES['texto_secundario']).pack(side="left", padx=10)
        ctk.CTkLabel(container, text="│ v2.0 (Refactorizado)", font=FUENTES['pequeno'],
                      text_color=COLORES['texto_secundario']).pack(side="right")
    
    def mostrar_info(self):
        from tkinter import messagebox
        messagebox.showinfo("Información del Sistema",
            "Sistema de Gestión Residencial Toronto\n\n"
            "Versión: 2.0 (Arquitectura Refactorizada)\n"
            "Base de datos: SQLite\n"
            "Interfaz: CustomTkinter\n"
            "Desarrollador: Jose Africano")
    
    def mostrar_ayuda(self):
        from tkinter import messagebox
        messagebox.showinfo("Ayuda",
            "Sistema de Gestión Residencial Toronto\n\n"
            "Use los botones del menú principal para acceder a cada módulo.\n\n"
            "Módulos disponibles:\n"
            "• Unidades: Gestione torres y apartamentos\n"
            "• Propietarios: Registre propietarios de unidades\n"
            "• Residentes: Controle habitantes del conjunto\n"
            "• Contratistas: Administre personal externo\n"
            "• Parqueaderos: Asigne cupos de estacionamiento\n\n"
            "Creado por: Jose Africano")
    
    def ejecutar(self):
        self.root.mainloop()
    
    def cerrar(self):
        self.db.cerrar()
        self.root.destroy()
