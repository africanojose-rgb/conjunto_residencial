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
        """Centra la ventana en la pantalla."""
        self.root.update_idletasks()
        ancho_pantalla = self.root.winfo_screenwidth()
        alto_pantalla = self.root.winfo_screenheight()
        ancho_ventana = self.root.winfo_width()
        alto_ventana = self.root.winfo_height()
        x = (ancho_pantalla - ancho_ventana) // 2
        y = (alto_pantalla - alto_ventana) // 2
        self.root.geometry(f"+{x}+{y}")
    
    def configurar_ui(self):
        """Configura la interfaz de usuario."""
        self.crear_barra_menu()
        self.crear_encabezado()
        self.crear_area_botones()
        self.crear_barra_estado()
    
    def crear_barra_menu(self):
        """Crea la barra de menú superior."""
        menu_frame = ctk.CTkFrame(
            self.root,
            fg_color=COLORES['fondo_secundario'],
            height=40
        )
        menu_frame.pack(fill="x", padx=0, pady=0)
        menu_frame.pack_propagate(False)
        
        menu_container = ctk.CTkFrame(menu_frame, fg_color="transparent")
        menu_container.pack(fill="both", expand=True, padx=10, pady=5)
        
        btn_archivo = ctk.CTkButton(
            menu_container,
            text="📁 Archivo",
            command=self.mostrar_info,
            fg_color="transparent",
            hover_color=COLORES['fondo_widget'],
            text_color=COLORES['texto_principal'],
            font=FUENTES['cuerpo'],
            width=80,
            height=28,
            corner_radius=5
        )
        btn_archivo.pack(side="left", padx=2)
        
        btn_ayuda = ctk.CTkButton(
            menu_container,
            text="❓ Ayuda",
            command=self.mostrar_ayuda,
            fg_color="transparent",
            hover_color=COLORES['fondo_widget'],
            text_color=COLORES['texto_principal'],
            font=FUENTES['cuerpo'],
            width=80,
            height=28,
            corner_radius=5
        )
        btn_ayuda.pack(side="right", padx=2)
    
    def crear_encabezado(self):
        """Crea el encabezado con el título del sistema."""
        header_frame = ctk.CTkFrame(
            self.root,
            fg_color="transparent"
        )
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        
        titulo = ctk.CTkLabel(
            header_frame,
            text="🏢 SISTEMA DE GESTIÓN RESIDENCIAL TORONTO",
            font=FUENTES['titulo'],
            text_color=COLORES['texto_principal']
        )
        titulo.pack()
        
        subtitulo = ctk.CTkLabel(
            header_frame,
            text="Administración integral de conjuntos residenciales",
            font=FUENTES['etiqueta'],
            text_color=COLORES['texto_secundario']
        )
        subtitulo.pack()
    
    def crear_area_botones(self):
        """Crea el área con botones de acceso a los módulos."""
        botones_frame = ctk.CTkFrame(
            self.root,
            fg_color="transparent"
        )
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
                botones_frame,
                mod['icono'],
                mod['titulo'],
                mod['descripcion'],
                mod['modulo'],
                fila=fila if i < 3 else (i - 3) // 2 + 1,
                columna=columna if i < 3 else (i - 3) % 3,
                span=1 if i < 3 else (3 if i == 4 else 1)
            )
    
    def crear_boton_modulo(self, parent, icono, titulo, descripcion, modulo, fila=0, columna=0, span=1):
        """Crea un botón de acceso a un módulo."""
        btn_frame = ctk.CTkFrame(
            parent,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=15,
            border_width=1,
            border_color=COLORES['acento']
        )
        btn_frame.grid(row=fila, column=columna, columnspan=span, padx=15, pady=15, sticky="nsew")
        
        for i in range(3):
            parent.rowconfigure(i, weight=1) if fila == 0 else None
            parent.columnconfigure(i, weight=1)
        
        btn_frame.rowconfigure(0, weight=1)
        btn_frame.rowconfigure(1, weight=1)
        btn_frame.rowconfigure(2, weight=1)
        btn_frame.columnconfigure(0, weight=1)
        
        icono_label = ctk.CTkLabel(
            btn_frame,
            text=icono,
            font=('Segoe UI Emoji', 36)
        )
        icono_label.grid(row=0, column=0, pady=(20, 5))
        
        titulo_btn = ctk.CTkLabel(
            btn_frame,
            text=titulo,
            font=FUENTES['subtitulo'],
            text_color=COLORES['acento']
        )
        titulo_btn.grid(row=1, column=0, pady=5)
        
        desc_label = ctk.CTkLabel(
            btn_frame,
            text=descripcion,
            font=FUENTES['pequeno'],
            text_color=COLORES['texto_secundario']
        )
        desc_label.grid(row=2, column=0, pady=(5, 20))
        
        btn_accion = ctk.CTkButton(
            btn_frame,
            text="Abrir",
            command=lambda m=modulo: self.abrir_modulo(m),
            fg_color=COLORES['acento'],
            hover_color=COLORES['acento_hover'],
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=120,
            height=35
        )
        btn_accion.grid(row=3, column=0, pady=(5, 20))
    
    def abrir_modulo(self, modulo):
        """Abre una ventana de módulo secundaria."""
        if modulo in self.modulos_abiertos and self.modulos_abiertos[modulo].winfo_exists():
            self.modulos_abiertos[modulo].lift()
            return
        
        if modulo == 'unidades':
            from ui_unidades import VentanaUnidades
            ventana = VentanaUnidades(self.root, self.db)
        elif modulo == 'propietarios':
            from ui_propietarios import VentanaPropietarios
            ventana = VentanaPropietarios(self.root, self.db)
        elif modulo == 'residentes':
            from ui_residentes import VentanaResidentes
            ventana = VentanaResidentes(self.root, self.db)
        elif modulo == 'contratistas':
            from ui_contratistas import VentanaContratistas
            ventana = VentanaContratistas(self.root, self.db)
        elif modulo == 'parqueaderos':
            from ui_parqueaderos import VentanaParqueaderos
            ventana = VentanaParqueaderos(self.root, self.db)
        else:
            return
        
        self.modulos_abiertos[modulo] = ventana
    
    def crear_barra_estado(self):
        """Crea la barra de estado inferior."""
        estado_frame = ctk.CTkFrame(
            self.root,
            fg_color=COLORES['fondo_secundario'],
            height=35
        )
        estado_frame.pack(fill="x", side="bottom", padx=0, pady=0)
        estado_frame.pack_propagate(False)
        
        estado_container = ctk.CTkFrame(estado_frame, fg_color="transparent")
        estado_container.pack(fill="both", expand=True, padx=20, pady=5)
        
        estado_label = ctk.CTkLabel(
            estado_container,
            text="✓ Sistema listo",
            font=FUENTES['pequeno'],
            text_color=COLORES['exito']
        )
        estado_label.pack(side="left")
        
        bd_label = ctk.CTkLabel(
            estado_container,
            text="│ Base de datos: OK",
            font=FUENTES['pequeno'],
            text_color=COLORES['texto_secundario']
        )
        bd_label.pack(side="left", padx=10)
        
        version_label = ctk.CTkLabel(
            estado_container,
            text="│ v1.0",
            font=FUENTES['pequeno'],
            text_color=COLORES['texto_secundario']
        )
        version_label.pack(side="right")
    
    def mostrar_info(self):
        """Muestra información del sistema."""
        from tkinter import messagebox
        messagebox.showinfo(
            "Información del Sistema",
            "Sistema de Gestión Residencial Toronto\n\n"
            "Versión: 1.0\n"
            "Base de datos: SQLite\n"
            "Interfaz: CustomTkinter\n"
            "Desarrollador Jose Africano"
        )
    
    def mostrar_ayuda(self):
        """Muestra la ayuda del sistema."""
        from tkinter import messagebox
        messagebox.showinfo(
            "Ayuda",
            "Sistema de Gestión Residencial Toronto\n\n"
            "Use los botones del menú principal para acceder a cada módulo.\n\n"
            "Módulos disponibles:\n"
            "• Unidades: Gestione torres y apartamentos\n"
            "• Propietarios: Registre propietarios de unidades\n"
            "• Residentes: Controle habitantes del conjunto\n"
            "• Contratistas: Administre personal externo\n"
            "• Parqueaderos: Asigne cupos de estacionamiento\n"
            "• Creado por: Jose Africano"
        )
    
    def ejecutar(self):
        """Ejecuta la aplicación."""
        self.root.mainloop()
    
    def cerrar(self):
        """Cierra la aplicación."""
        self.db.cerrar()
        self.root.destroy()
