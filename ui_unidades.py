# -*- coding: utf-8 -*-
"""
Módulo de gestión de unidades (CRUD) para el Sistema de Gestión Residencial.
Permite crear, leer, actualizar y eliminar torres y apartamentos.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from config import COLORES, FUENTES, DIMENSIONES
from models import ModeloUnidad


class VentanaUnidades(ctk.CTkToplevel):
    """Ventana para gestionar unidades (torres y apartamentos)."""
    
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("📋 Gestión de Unidades Toronto")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.registro_seleccionado = None
        self.actualizando = False
        self.termino_busqueda = ""
        
        self.configurar_ui()
        self.cargar_unidades()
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
            placeholder_text="Buscar por torre, apartamento o piso...",
            width=350,
            height=38,
            corner_radius=8,
            font=FUENTES['cuerpo']
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar_unidades())
        
        btn_buscar = ctk.CTkButton(
            container,
            text="Buscar",
            command=self.buscar_unidades,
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
            text="📝 Datos de la Unidad",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_form.pack(anchor="w", padx=15, pady=(10, 3))
        
        campos_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos_frame.pack(fill="x", padx=15, pady=5)
        
        self.entry_torre = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Torre",
            width=100,
            height=35,
            corner_radius=6,
            font=FUENTES['cuerpo']
        )
        self.entry_torre.grid(row=0, column=0, padx=3, pady=3)
        
        self.entry_apartamento = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Apartamento",
            width=100,
            height=35,
            corner_radius=6,
            font=FUENTES['cuerpo']
        )
        self.entry_apartamento.grid(row=0, column=1, padx=3, pady=3)
        
        self.entry_piso = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Piso",
            width=80,
            height=35,
            corner_radius=6,
            font=FUENTES['cuerpo']
        )
        self.entry_piso.grid(row=0, column=2, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(
            campos_frame,
            values=["residencial", "comercial", "mixto"],
            width=120,
            height=35,
            corner_radius=6,
            font=FUENTES['cuerpo']
        )
        self.combo_tipo.grid(row=0, column=3, padx=3, pady=3)
        self.combo_tipo.set("residencial")
        
        self.combo_estado = ctk.CTkComboBox(
            campos_frame,
            values=["disponible", "ocupado", "mantenimiento"],
            width=120,
            height=35,
            corner_radius=6,
            font=FUENTES['cuerpo']
        )
        self.combo_estado.grid(row=0, column=4, padx=3, pady=3)
        self.combo_estado.set("disponible")
    
    def crear_tabla(self):
        """Crea la tabla para mostrar las unidades."""
        tabla_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        titulo_tabla = ctk.CTkLabel(
            tabla_frame,
            text="📋 Unidades Registradas",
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
        estilo.configure(
            "Treeview",
            background=COLORES['tabla_fila'],
            foreground=COLORES['texto_principal'],
            fieldbackground=COLORES['tabla_fila'],
            rowheight=28,
            font=FUENTES['cuerpo']
        )
        estilo.configure(
            "Treeview.Heading",
            background=COLORES['tabla_encabezado'],
            foreground=COLORES['texto_principal'],
            font=FUENTES['encabezado'],
            rowheight=32
        )
        estilo.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        columnas = ('id', 'torre', 'apartamento', 'piso', 'tipo', 'estado')
        self.tabla = ttk.Treeview(scroll_y, columns=columnas, show='headings', height=5)
        
        self.tabla.heading('id', text='ID')
        self.tabla.heading('torre', text='Torre')
        self.tabla.heading('apartamento', text='Apartamento')
        self.tabla.heading('piso', text='Piso')
        self.tabla.heading('tipo', text='Tipo')
        self.tabla.heading('estado', text='Estado')
        
        self.tabla.column('id', width=50, anchor='center')
        self.tabla.column('torre', width=100, anchor='center')
        self.tabla.column('apartamento', width=120, anchor='center')
        self.tabla.column('piso', width=80, anchor='center')
        self.tabla.column('tipo', width=120, anchor='center')
        self.tabla.column('estado', width=120, anchor='center')
        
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
            botones_frame,
            text="🆕 Nuevo",
            command=self.limpiar_formulario,
            fg_color=COLORES['exito'],
            hover_color='#00b894',
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=140,
            height=45
        )
        btn_nuevo.pack(side="left", padx=5)
        
        btn_guardar = ctk.CTkButton(
            botones_frame,
            text="💾 Guardar",
            command=self.guardar_unidad,
            fg_color=COLORES['acento'],
            hover_color=COLORES['acento_hover'],
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=140,
            height=45
        )
        btn_guardar.pack(side="left", padx=5)
        
        btn_actualizar = ctk.CTkButton(
            botones_frame,
            text="✏️ Actualizar",
            command=self.guardar_unidad,
            fg_color='#6c5ce7',
            hover_color='#5b4cc4',
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=140,
            height=45
        )
        btn_actualizar.pack(side="left", padx=5)
        
        btn_eliminar = ctk.CTkButton(
            botones_frame,
            text="🗑️ Eliminar",
            command=self.eliminar_unidad,
            fg_color=COLORES['error'],
            hover_color='#ff6b6b',
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=140,
            height=45
        )
        btn_eliminar.pack(side="left", padx=5)
        
        btn_cerrar = ctk.CTkButton(
            botones_frame,
            text="✖ Cerrar",
            command=self.destroy,
            fg_color=COLORES['fondo_widget'],
            hover_color=COLORES['fondo_hover'],
            text_color=COLORES['texto_principal'],
            font=FUENTES['boton'],
            corner_radius=10,
            width=140,
            height=45
        )
        btn_cerrar.pack(side="right", padx=5)
    
    def buscar_unidades(self):
        """Busca unidades según el término de búsqueda."""
        self.termino_busqueda = self.entry_busqueda.get().strip()
        self.cargar_unidades()
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todos los registros."""
        self.entry_busqueda.delete(0, 'end')
        self.termino_busqueda = ""
        self.cargar_unidades()
    
    def cargar_unidades(self):
        """Carga las unidades desde la base de datos."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        if self.termino_busqueda:
            unidades = self.db.buscar_general('unidades', self.termino_busqueda, ['torre', 'apartamento'])
        else:
            unidades = self.db.obtener_todos('unidades', 'torre, apartamento')
        
        total = len(unidades)
        if self.termino_busqueda:
            self.lbl_resultados.configure(text=f"📊 {total} resultado(s) para '{self.termino_busqueda}'")
        else:
            self.lbl_resultados.configure(text=f"📊 {total} unidad(es) en total")
        
        for i, unidad in enumerate(unidades):
            valores = (
                unidad['id'],
                unidad['torre'],
                unidad['apartamento'],
                unidad['piso'] or '',
                unidad['tipo'],
                unidad['estado']
            )
            self.tabla.insert('', 'end', values=valores, tags=('par' if i % 2 == 0 else 'impar'))
    
    def al_seleccionar(self, event):
        """Evento al seleccionar una fila de la tabla."""
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        
        item = self.tabla.item(seleccion[0])
        valores = item['values']
        
        if valores:
            self.registro_seleccionado = valores[0]
            self.entry_torre.delete(0, 'end')
            self.entry_torre.insert(0, valores[1])
            self.entry_apartamento.delete(0, 'end')
            self.entry_apartamento.insert(0, valores[2])
            self.entry_piso.delete(0, 'end')
            if valores[3]:
                self.entry_piso.insert(0, valores[3])
            self.combo_tipo.set(valores[4])
            self.combo_estado.set(valores[5])
            self.actualizando = True
    
    def al_doble_clic(self, event):
        """Evento al hacer doble clic en una fila."""
        self.al_seleccionar(event)
    
    def guardar_unidad(self):
        """Guarda una nueva unidad o actualiza una existente."""
        torre = self.entry_torre.get().strip()
        apartamento = self.entry_apartamento.get().strip()
        piso = self.entry_piso.get().strip()
        tipo = self.combo_tipo.get()
        estado = self.combo_estado.get()
        
        if not torre:
            messagebox.showwarning("Campo requerido", "Ingrese la torre")
            self.entry_torre.focus()
            return
        
        if not apartamento:
            messagebox.showwarning("Campo requerido", "Ingrese el apartamento")
            self.entry_apartamento.focus()
            return
        
        modelo = ModeloUnidad(torre, apartamento, piso, tipo, estado)
        valido, mensaje = modelo.validar()
        
        if not valido:
            messagebox.showwarning("Error de validación", mensaje)
            return
        
        datos = modelo.a_diccionario()
        
        try:
            if self.actualizando and self.registro_seleccionado:
                self.db.actualizar('unidades', self.registro_seleccionado, datos)
                messagebox.showinfo("Éxito", "Unidad actualizada correctamente")
            else:
                self.db.insertar('unidades', datos)
                messagebox.showinfo("Éxito", "Unidad creada correctamente")
            
            self.limpiar_formulario()
            self.cargar_unidades()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def eliminar_unidad(self):
        """Elimina la unidad seleccionada."""
        if not self.registro_seleccionado:
            messagebox.showwarning("Sin selección", "Seleccione una unidad para eliminar")
            return
        
        confirmacion = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Está seguro de eliminar esta unidad?\n"
            "Esta acción puede afectar a propietarios, residentes y parqueaderos asociados."
        )
        
        if not confirmacion:
            return
        
        try:
            en_uso, tablas = self.db.verificar_uso('unidades', self.registro_seleccionado)
            
            if en_uso:
                messagebox.showwarning(
                    "Unidad en uso",
                    f"La unidad está siendo usada en:\n" + "\n".join(f"• {t}" for t in tablas)
                )
                return
            
            self.db.eliminar('unidades', self.registro_seleccionado)
            messagebox.showinfo("Éxito", "Unidad eliminada correctamente")
            self.limpiar_formulario()
            self.cargar_unidades()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpia el formulario."""
        self.entry_torre.delete(0, 'end')
        self.entry_apartamento.delete(0, 'end')
        self.entry_piso.delete(0, 'end')
        self.combo_tipo.set("residencial")
        self.combo_estado.set("disponible")
        self.registro_seleccionado = None
        self.actualizando = False
        
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
