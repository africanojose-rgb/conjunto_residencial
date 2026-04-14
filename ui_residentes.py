# -*- coding: utf-8 -*-
"""
Módulo de gestión de residentes (CRUD) para el Sistema de Gestión Residencial.
Permite crear, leer, actualizar y eliminar registros de residentes.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from config import COLORES, FUENTES, DIMENSIONES
from models import ModeloResidente


class VentanaResidentes(ctk.CTkToplevel):
    """Ventana para gestionar residentes."""
    
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("👥 Gestión de Residentes")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.registro_seleccionado = None
        self.actualizando = False
        self.unidades_cache = []
        self.termino_busqueda = ""
        
        self.configurar_ui()
        self.cargar_unidades()
        self.cargar_residentes()
        self.centrar_ventana()
    
    def centrar_ventana(self):
        """Centra la ventana en la pantalla."""
        self.update_idletasks()
        ancho_pantalla = self.winfo_screenwidth()
        alto_pantalla = self.winfo_screenheight()
        ancho_ventana = self.winfo_width()
        alto_ventana = self.winfo_height()
        x = (ancho_pantalla - ancho_ventana) // 2
        y = (ancho_pantalla - ancho_ventana) // 2
        self.geometry(f"+{x}+{y}")
    
    def configurar_ui(self):
        """Configura la interfaz de usuario."""
        self.crear_barra_busqueda()
        self.crear_formulario()
        self.crear_tabla()
        self.crear_botones_accion()
    
    def crear_barra_busqueda(self):
        """Crea la barra de búsqueda."""
        busqueda_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        busqueda_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        container = ctk.CTkFrame(busqueda_frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=12)
        
        lbl_buscar = ctk.CTkLabel(
            container,
            text="🔍",
            font=('Segoe UI Emoji', 18)
        )
        lbl_buscar.pack(side="left", padx=(0, 10))
        
        self.entry_busqueda = ctk.CTkEntry(
            container,
            placeholder_text="Buscar por nombre o cédula...",
            width=350,
            height=38,
            corner_radius=8,
            font=FUENTES['cuerpo']
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar_residentes())
        
        btn_buscar = ctk.CTkButton(
            container,
            text="Buscar",
            command=self.buscar_residentes,
            fg_color=COLORES['acento'],
            hover_color=COLORES['acento_hover'],
            width=100,
            height=38,
            corner_radius=8,
            font=FUENTES['boton']
        )
        btn_buscar.pack(side="left", padx=5)
        
        btn_limpiar = ctk.CTkButton(
            container,
            text="Limpiar",
            command=self.limpiar_busqueda,
            fg_color=COLORES['fondo_widget'],
            hover_color=COLORES['fondo_hover'],
            width=100,
            height=38,
            corner_radius=8,
            font=FUENTES['boton']
        )
        btn_limpiar.pack(side="left", padx=5)
        
        self.lbl_resultados = ctk.CTkLabel(
            container,
            text="",
            font=FUENTES['pequeno'],
            text_color=COLORES['texto_secundario']
        )
        self.lbl_resultados.pack(side="right", padx=10)
    
    def crear_formulario(self):
        """Crea el formulario de entrada de datos."""
        form_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        form_frame.pack(fill="x", padx=20, pady=(10, 5))
        
        titulo_form = ctk.CTkLabel(
            form_frame,
            text="📝 Datos del Residente",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_form.pack(anchor="w", padx=15, pady=(10, 3))
        
        campos_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos_frame.pack(fill="x", padx=15, pady=5)
        
        self.entry_nombre = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Nombre completo",
            width=200,
            height=35,
            corner_radius=6
        )
        self.entry_nombre.grid(row=0, column=0, padx=3, pady=3)
        
        self.entry_cedula = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Cédula",
            width=130,
            height=35,
            corner_radius=6
        )
        self.entry_cedula.grid(row=0, column=1, padx=3, pady=3)
        
        self.entry_telefono = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Teléfono",
            width=130,
            height=35,
            corner_radius=6
        )
        self.entry_telefono.grid(row=0, column=2, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(
            campos_frame,
            values=["propietario", "inquilino", "familiar"],
            width=130,
            height=35,
            corner_radius=6
        )
        self.combo_tipo.grid(row=1, column=0, padx=3, pady=3)
        self.combo_tipo.set("propietario")
        
        self.combo_unidad = ctk.CTkComboBox(
            campos_frame,
            values=["-- Sin asignar --"],
            width=180,
            height=35,
            corner_radius=6
        )
        self.combo_unidad.grid(row=1, column=1, padx=3, pady=3)
        self.combo_unidad.set("-- Sin asignar --")
    
    def crear_tabla(self):
        """Crea la tabla para mostrar los residentes."""
        tabla_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        titulo_tabla = ctk.CTkLabel(
            tabla_frame,
            text="📋 Residentes Registrados",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_tabla.pack(anchor="w", padx=15, pady=(15, 5))
        
        separador = ctk.CTkFrame(tabla_frame, height=2, fg_color=COLORES['acento'])
        separador.pack(fill="x", padx=15, pady=(0, 10))
        
        contenedor_tabla = ctk.CTkFrame(tabla_frame, fg_color="transparent")
        contenedor_tabla.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scroll_y = ctk.CTkScrollableFrame(
            contenedor_tabla,
            orientation="vertical",
            fg_color="transparent",
            height=180
        )
        scroll_y.pack(fill="both", expand=True)
        
        estilo = ttk.Style()
        estilo.theme_use('clam')
        estilo.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'], fieldbackground=COLORES['tabla_fila'], rowheight=28)
        estilo.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'], font=FUENTES['encabezado'], rowheight=32)
        estilo.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        columnas = ('id', 'nombre', 'cedula', 'telefono', 'tipo', 'unidad')
        self.tabla = ttk.Treeview(scroll_y, columns=columnas, show='headings', height=5)
        
        self.tabla.heading('id', text='ID')
        self.tabla.heading('nombre', text='Nombre')
        self.tabla.heading('cedula', text='Cédula')
        self.tabla.heading('telefono', text='Teléfono')
        self.tabla.heading('tipo', text='Tipo')
        self.tabla.heading('unidad', text='Unidad')
        
        self.tabla.column('id', width=50, anchor='center')
        self.tabla.column('nombre', width=200)
        self.tabla.column('cedula', width=120, anchor='center')
        self.tabla.column('telefono', width=120, anchor='center')
        self.tabla.column('tipo', width=100, anchor='center')
        self.tabla.column('unidad', width=100, anchor='center')
        
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind('<<TreeviewSelect>>', self.al_seleccionar)
        self.tabla.bind('<Double-1>', self.al_doble_clic)
    
    def crear_botones_accion(self):
        """Crea los botones de acción."""
        separador = ctk.CTkFrame(self, height=3, fg_color=COLORES['acento'])
        separador.pack(fill="x", padx=20, pady=(5, 0))
        
        botones_frame = ctk.CTkFrame(self, fg_color="transparent")
        botones_frame.pack(fill="x", padx=20, pady=15)
        
        btn_nuevo = ctk.CTkButton(
            botones_frame, text="🆕 Nuevo",
            command=self.limpiar_formulario,
            fg_color=COLORES['exito'], hover_color='#00b894',
            corner_radius=10, width=140, height=45
        )
        btn_nuevo.pack(side="left", padx=5)
        
        btn_guardar = ctk.CTkButton(
            botones_frame, text="💾 Guardar",
            command=self.guardar_residente,
            fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
            corner_radius=10, width=140, height=45
        )
        btn_guardar.pack(side="left", padx=5)
        
        btn_actualizar = ctk.CTkButton(
            botones_frame, text="✏️ Actualizar",
            command=self.guardar_residente,
            fg_color='#6c5ce7', hover_color='#5b4cc4',
            corner_radius=10, width=140, height=45
        )
        btn_actualizar.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(
            botones_frame, text="🗑️ Eliminar",
            command=self.eliminar_residente,
            fg_color=COLORES['error'], hover_color='#ff6b6b',
            corner_radius=10, width=140, height=45
        )
        btn_eliminar.pack(side="left", padx=5)
        
        btn_cerrar = ctk.CTkButton(
            botones_frame, text="✖ Cerrar",
            command=self.destroy,
            fg_color=COLORES['fondo_widget'], hover_color=COLORES['fondo_hover'],
            corner_radius=10, width=140, height=45
        )
        btn_cerrar.pack(side="right", padx=5)
    
    def buscar_residentes(self):
        """Busca residentes según el término de búsqueda."""
        self.termino_busqueda = self.entry_busqueda.get().strip()
        self.cargar_residentes()
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todos los registros."""
        self.entry_busqueda.delete(0, 'end')
        self.termino_busqueda = ""
        self.cargar_residentes()
    
    def cargar_unidades(self):
        """Carga las unidades en el combobox."""
        self.unidades_cache = self.db.obtener_unidades_lista()
        valores = ["-- Sin asignar --"] + self.unidades_cache
        self.combo_unidad.configure(values=valores)
    
    def cargar_residentes(self):
        """Carga los residentes desde la base de datos."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        if self.termino_busqueda:
            residentes = self.db.buscar_general('residentes', self.termino_busqueda, ['nombre', 'cedula'])
        else:
            residentes = self.db.obtener_todos('residentes', 'nombre')
        
        total = len(residentes)
        if self.termino_busqueda:
            self.lbl_resultados.configure(text=f"📊 {total} resultado(s) para '{self.termino_busqueda}'")
        else:
            self.lbl_resultados.configure(text=f"📊 {total} residente(s) en total")
        
        for res in residentes:
            unidad_info = ""
            if res['unidad_id']:
                unidad = self.db.obtener_unidad_info(res['unidad_id'])
                if unidad:
                    unidad_info = f"{unidad['torre']}-{unidad['apartamento']}"
            
            valores = (
                res['id'],
                res['nombre'],
                res['cedula'],
                res['telefono'] or '',
                res['tipo'],
                unidad_info
            )
            self.tabla.insert('', 'end', values=valores)
    
    def al_seleccionar(self, event):
        """Evento al seleccionar una fila."""
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        
        item = self.tabla.item(seleccion[0])
        valores = item['values']
        
        if valores:
            self.registro_seleccionado = valores[0]
            self.entry_nombre.delete(0, 'end')
            self.entry_nombre.insert(0, valores[1])
            self.entry_cedula.delete(0, 'end')
            self.entry_cedula.insert(0, valores[2])
            self.entry_telefono.delete(0, 'end')
            self.entry_telefono.insert(0, valores[3])
            self.combo_tipo.set(valores[4])
            
            if valores[5]:
                self.combo_unidad.set(valores[5])
            else:
                self.combo_unidad.set("-- Sin asignar --")
            
            self.actualizando = True
    
    def al_doble_clic(self, event):
        """Evento al hacer doble clic."""
        self.al_seleccionar(event)
    
    def guardar_residente(self):
        """Guarda un nuevo residente o actualiza uno existente."""
        nombre = self.entry_nombre.get().strip()
        cedula = self.entry_cedula.get().strip()
        telefono = self.entry_telefono.get().strip()
        tipo = self.combo_tipo.get()
        unidad_str = self.combo_unidad.get()
        
        if not nombre:
            messagebox.showwarning("Campo requerido", "Ingrese el nombre")
            self.entry_nombre.focus()
            return
        
        if not cedula:
            messagebox.showwarning("Campo requerido", "Ingrese la cédula")
            self.entry_cedula.focus()
            return
        
        if not tipo:
            messagebox.showwarning("Campo requerido", "Seleccione el tipo")
            return
        
        unidad_id = None
        if unidad_str != "-- Sin asignar --":
            partes = unidad_str.split('-')
            if len(partes) == 2:
                unidad_id = self.db.obtener_unidad_id(partes[0], partes[1])
        
        modelo = ModeloResidente(nombre, cedula, telefono, tipo, unidad_id)
        valido, mensaje = modelo.validar()
        
        if not valido:
            messagebox.showwarning("Error de validación", mensaje)
            return
        
        datos = modelo.a_diccionario()
        
        try:
            if self.actualizando and self.registro_seleccionado:
                self.db.actualizar('residentes', self.registro_seleccionado, datos)
                messagebox.showinfo("Éxito", "Residente actualizado correctamente")
            else:
                self.db.insertar('residentes', datos)
                messagebox.showinfo("Éxito", "Residente creado correctamente")
            
            self.limpiar_formulario()
            self.cargar_residentes()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def eliminar_residente(self):
        """Elimina el residente seleccionado."""
        if not self.registro_seleccionado:
            messagebox.showwarning("Sin selección", "Seleccione un residente para eliminar")
            return
        
        confirmacion = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Está seguro de eliminar este residente?"
        )
        
        if not confirmacion:
            return
        
        try:
            self.db.eliminar('residentes', self.registro_seleccionado)
            messagebox.showinfo("Éxito", "Residente eliminado correctamente")
            self.limpiar_formulario()
            self.cargar_residentes()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpia el formulario."""
        self.entry_nombre.delete(0, 'end')
        self.entry_cedula.delete(0, 'end')
        self.entry_telefono.delete(0, 'end')
        self.combo_tipo.set("propietario")
        self.combo_unidad.set("-- Sin asignar --")
        self.registro_seleccionado = None
        self.actualizando = False
        
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
