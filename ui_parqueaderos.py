# -*- coding: utf-8 -*-
"""
Módulo de gestión de parqueaderos (CRUD) para el Sistema de Gestión Residencial.
Permite crear, leer, actualizar y eliminar registros de parqueaderos.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from config import COLORES, FUENTES, DIMENSIONES
from models import ModeloParqueadero


class VentanaParqueaderos(ctk.CTkToplevel):
    """Ventana para gestionar parqueaderos."""
    
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("🚗 Gestión de Parqueaderos")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.registro_seleccionado = None
        self.actualizando = False
        self.unidades_cache = []
        self.termino_busqueda = ""
        
        self.configurar_ui()
        self.cargar_unidades()
        self.cargar_parqueaderos()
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
            placeholder_text="Buscar por número o placa...",
            width=350,
            height=38,
            corner_radius=8,
            font=FUENTES['cuerpo']
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar_parqueaderos())
        
        btn_buscar = ctk.CTkButton(
            container,
            text="Buscar",
            command=self.buscar_parqueaderos,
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
            text="📝 Datos del Parqueadero",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_form.pack(anchor="w", padx=15, pady=(10, 3))
        
        campos_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos_frame.pack(fill="x", padx=15, pady=5)
        
        self.entry_numero = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Número",
            width=100,
            height=35,
            corner_radius=6
        )
        self.entry_numero.grid(row=0, column=0, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(
            campos_frame,
            values=["cubierto", "descubierto"],
            width=110,
            height=35,
            corner_radius=6
        )
        self.combo_tipo.grid(row=0, column=1, padx=3, pady=3)
        self.combo_tipo.set("cubierto")
        
        self.combo_estado = ctk.CTkComboBox(
            campos_frame,
            values=["disponible", "ocupado", "reservado", "mantenimiento"],
            width=110,
            height=35,
            corner_radius=6
        )
        self.combo_estado.grid(row=0, column=2, padx=3, pady=3)
        self.combo_estado.set("disponible")
        self.combo_estado.configure(command=self.al_cambiar_estado)
        
        self.combo_unidad = ctk.CTkComboBox(
            campos_frame,
            values=["-- Sin asignar --"],
            width=130,
            height=35,
            corner_radius=6
        )
        self.combo_unidad.grid(row=0, column=3, padx=3, pady=3)
        self.combo_unidad.set("-- Sin asignar --")
        
        vehiculo_frame = ctk.CTkFrame(form_frame, fg_color="transparent", corner_radius=8)
        vehiculo_frame.pack(fill="x", padx=15, pady=(3, 8))
        
        ctk.CTkLabel(vehiculo_frame, text="🚗 Vehículo:", font=FUENTES['etiqueta']).pack(side="left", padx=(0, 5))
        
        self.entry_placa = ctk.CTkEntry(
            vehiculo_frame,
            placeholder_text="Placa",
            width=100,
            height=32,
            corner_radius=6
        )
        self.entry_placa.pack(side="left", padx=3)
        
        self.entry_marca = ctk.CTkEntry(
            vehiculo_frame,
            placeholder_text="Marca",
            width=100,
            height=32,
            corner_radius=6
        )
        self.entry_marca.pack(side="left", padx=3)
        
        self.entry_color = ctk.CTkEntry(
            vehiculo_frame,
            placeholder_text="Color",
            width=90,
            height=32,
            corner_radius=6
        )
        self.entry_color.pack(side="left", padx=3)
    
    def crear_tabla(self):
        """Crea la tabla para mostrar los parqueaderos."""
        tabla_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        titulo_tabla = ctk.CTkLabel(
            tabla_frame,
            text="📋 Parqueaderos Registrados",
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
            height=150
        )
        scroll_y.pack(fill="both", expand=True)
        
        estilo = ttk.Style()
        estilo.theme_use('clam')
        estilo.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'], fieldbackground=COLORES['tabla_fila'], rowheight=28)
        estilo.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'], font=FUENTES['encabezado'], rowheight=32)
        estilo.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        columnas = ('id', 'numero', 'tipo', 'estado', 'unidad', 'placa', 'marca', 'color')
        self.tabla = ttk.Treeview(scroll_y, columns=columnas, show='headings', height=4)
        
        self.tabla.heading('id', text='ID')
        self.tabla.heading('numero', text='Número')
        self.tabla.heading('tipo', text='Tipo')
        self.tabla.heading('estado', text='Estado')
        self.tabla.heading('unidad', text='Unidad')
        self.tabla.heading('placa', text='Placa')
        self.tabla.heading('marca', text='Marca')
        self.tabla.heading('color', text='Color')
        
        self.tabla.column('id', width=40, anchor='center')
        self.tabla.column('numero', width=80, anchor='center')
        self.tabla.column('tipo', width=90, anchor='center')
        self.tabla.column('estado', width=100, anchor='center')
        self.tabla.column('unidad', width=80, anchor='center')
        self.tabla.column('placa', width=90, anchor='center')
        self.tabla.column('marca', width=100)
        self.tabla.column('color', width=90)
        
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
            command=self.guardar_parqueadero,
            fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
            corner_radius=10, width=140, height=45
        )
        btn_guardar.pack(side="left", padx=5)
        
        btn_actualizar = ctk.CTkButton(
            botones_frame, text="✏️ Actualizar",
            command=self.guardar_parqueadero,
            fg_color='#6c5ce7', hover_color='#5b4cc4',
            corner_radius=10, width=140, height=45
        )
        btn_actualizar.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(
            botones_frame, text="🗑️ Eliminar",
            command=self.eliminar_parqueadero,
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
    
    def buscar_parqueaderos(self):
        """Busca parqueaderos según el término de búsqueda."""
        self.termino_busqueda = self.entry_busqueda.get().strip()
        self.cargar_parqueaderos()
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todos los registros."""
        self.entry_busqueda.delete(0, 'end')
        self.termino_busqueda = ""
        self.cargar_parqueaderos()
    
    def cargar_unidades(self):
        """Carga las unidades en el combobox."""
        self.unidades_cache = self.db.obtener_unidades_lista()
        valores = ["-- Sin asignar --"] + self.unidades_cache
        self.combo_unidad.configure(values=valores)
    
    def cargar_parqueaderos(self):
        """Carga los parqueaderos desde la base de datos."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        if self.termino_busqueda:
            parqueaderos = self.db.buscar_general('parqueaderos', self.termino_busqueda, ['numero', 'placa'])
        else:
            parqueaderos = self.db.obtener_todos('parqueaderos', 'numero')
        
        total = len(parqueaderos)
        if self.termino_busqueda:
            self.lbl_resultados.configure(text=f"📊 {total} resultado(s) para '{self.termino_busqueda}'")
        else:
            self.lbl_resultados.configure(text=f"📊 {total} parqueadero(s) en total")
        
        for parq in parqueaderos:
            unidad_info = ""
            if parq['unidad_id']:
                unidad = self.db.obtener_unidad_info(parq['unidad_id'])
                if unidad:
                    unidad_info = f"{unidad['torre']}-{unidad['apartamento']}"
            
            valores = (
                parq['id'],
                parq['numero'],
                parq['tipo'],
                parq['estado'],
                unidad_info,
                parq['placa'] or '',
                parq['marca'] or '',
                parq['color'] or ''
            )
            self.tabla.insert('', 'end', values=valores)
    
    def al_cambiar_estado(self, event=None):
        """Evento al cambiar el estado del parqueadero."""
        estado = self.combo_estado.get()
        
        if estado == 'disponible':
            self.combo_unidad.set("-- Sin asignar --")
            self.entry_placa.delete(0, 'end')
            self.entry_marca.delete(0, 'end')
            self.entry_color.delete(0, 'end')
    
    def al_seleccionar(self, event):
        """Evento al seleccionar una fila."""
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        
        item = self.tabla.item(seleccion[0])
        valores = item['values']
        
        if valores:
            self.registro_seleccionado = valores[0]
            self.entry_numero.delete(0, 'end')
            self.entry_numero.insert(0, valores[1])
            self.combo_tipo.set(valores[2])
            self.combo_estado.set(valores[3])
            
            if valores[4]:
                self.combo_unidad.set(valores[4])
            else:
                self.combo_unidad.set("-- Sin asignar --")
            
            self.entry_placa.delete(0, 'end')
            self.entry_placa.insert(0, valores[5])
            self.entry_marca.delete(0, 'end')
            self.entry_marca.insert(0, valores[6])
            self.entry_color.delete(0, 'end')
            self.entry_color.insert(0, valores[7])
            
            self.actualizando = True
    
    def al_doble_clic(self, event):
        """Evento al hacer doble clic."""
        self.al_seleccionar(event)
    
    def guardar_parqueadero(self):
        """Guarda un nuevo parqueadero o actualiza uno existente."""
        numero = self.entry_numero.get().strip()
        tipo = self.combo_tipo.get()
        estado = self.combo_estado.get()
        unidad_str = self.combo_unidad.get()
        placa = self.entry_placa.get().strip()
        marca = self.entry_marca.get().strip()
        color = self.entry_color.get().strip()
        
        if not numero:
            messagebox.showwarning("Campo requerido", "Ingrese el número del parqueadero")
            self.entry_numero.focus()
            return
        
        unidad_id = None
        if unidad_str != "-- Sin asignar --":
            partes = unidad_str.split('-')
            if len(partes) == 2:
                unidad_id = self.db.obtener_unidad_id(partes[0], partes[1])
        
        if estado != 'disponible':
            if not unidad_id:
                messagebox.showwarning("Campo requerido", "Seleccione una unidad para asignar")
                return
        
        modelo = ModeloParqueadero(numero, tipo, estado, unidad_id, placa, marca, color)
        valido, mensaje = modelo.validar()
        
        if not valido:
            messagebox.showwarning("Error de validación", mensaje)
            return
        
        datos = modelo.a_diccionario()
        
        try:
            if self.actualizando and self.registro_seleccionado:
                self.db.actualizar('parqueaderos', self.registro_seleccionado, datos)
                messagebox.showinfo("Éxito", "Parqueadero actualizado correctamente")
            else:
                self.db.insertar('parqueaderos', datos)
                messagebox.showinfo("Éxito", "Parqueadero creado correctamente")
            
            self.limpiar_formulario()
            self.cargar_parqueaderos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def eliminar_parqueadero(self):
        """Elimina el parqueadero seleccionado."""
        if not self.registro_seleccionado:
            messagebox.showwarning("Sin selección", "Seleccione un parqueadero para eliminar")
            return
        
        confirmacion = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Está seguro de eliminar este parqueadero?"
        )
        
        if not confirmacion:
            return
        
        try:
            self.db.eliminar('parqueaderos', self.registro_seleccionado)
            messagebox.showinfo("Éxito", "Parqueadero eliminado correctamente")
            self.limpiar_formulario()
            self.cargar_parqueaderos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpia el formulario."""
        self.entry_numero.delete(0, 'end')
        self.combo_tipo.set("cubierto")
        self.combo_estado.set("disponible")
        self.combo_unidad.set("-- Sin asignar --")
        self.entry_placa.delete(0, 'end')
        self.entry_marca.delete(0, 'end')
        self.entry_color.delete(0, 'end')
        self.registro_seleccionado = None
        self.actualizando = False
        
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
