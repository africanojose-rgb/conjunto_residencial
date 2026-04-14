# -*- coding: utf-8 -*-
"""
Módulo de gestión de contratistas (CRUD) para el Sistema de Gestión Residencial.
Permite crear, leer, actualizar y eliminar registros de contratistas.
Incluye gestión de fechas de trabajo y advertencias de vencimiento.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from config import COLORES, FUENTES, DIMENSIONES
from models import ModeloContratista


class VentanaContratistas(ctk.CTkToplevel):
    """Ventana para gestionar contratistas."""
    
    def __init__(self, parent, db):
        super().__init__(parent)
        self.db = db
        self.title("🔧 Gestión de Contratistas")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.registro_seleccionado = None
        self.actualizando = False
        self.termino_busqueda = ""
        self.unidades_cache = []
        
        self.configurar_ui()
        self.cargar_unidades()
        self.cargar_contratistas()
        self.verificar_vencimientos()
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
        container.pack(fill="x", padx=15, pady=10)
        
        lbl_buscar = ctk.CTkLabel(
            container,
            text="🔍",
            font=('Segoe UI Emoji', 18)
        )
        lbl_buscar.pack(side="left", padx=(0, 10))
        
        self.entry_busqueda = ctk.CTkEntry(
            container,
            placeholder_text="Buscar por nombre o empresa...",
            width=300,
            height=35,
            corner_radius=8,
            font=FUENTES['cuerpo']
        )
        self.entry_busqueda.pack(side="left", padx=(0, 10))
        self.entry_busqueda.bind('<Return>', lambda e: self.buscar_contratistas())
        
        btn_buscar = ctk.CTkButton(
            container,
            text="Buscar",
            command=self.buscar_contratistas,
            fg_color=COLORES['acento'],
            hover_color=COLORES['acento_hover'],
            width=90,
            height=35,
            corner_radius=8,
            font=FUENTES['boton']
        )
        btn_buscar.pack(side="left", padx=3)
        
        btn_limpiar = ctk.CTkButton(
            container,
            text="Limpiar",
            command=self.limpiar_busqueda,
            fg_color=COLORES['fondo_widget'],
            hover_color=COLORES['fondo_hover'],
            width=90,
            height=35,
            corner_radius=8,
            font=FUENTES['boton']
        )
        btn_limpiar.pack(side="left", padx=3)
        
        btn_alertas = ctk.CTkButton(
            container,
            text="⚠️ Alertas",
            command=self.mostrar_alertas,
            fg_color=COLORES['advertencia'],
            hover_color='#e6ac00',
            width=90,
            height=35,
            corner_radius=8,
            font=FUENTES['boton']
        )
        btn_alertas.pack(side="left", padx=3)
        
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
            text="📝 Datos del Contratista",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_form.pack(anchor="w", padx=15, pady=(10, 3))
        
        campos_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos_frame.pack(fill="x", padx=15, pady=5)
        
        self.entry_nombre = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Nombre completo",
            width=160,
            height=32,
            corner_radius=6
        )
        self.entry_nombre.grid(row=0, column=0, padx=2, pady=2)
        
        self.entry_cedula = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Cédula",
            width=110,
            height=32,
            corner_radius=6
        )
        self.entry_cedula.grid(row=0, column=1, padx=2, pady=2)
        
        self.entry_empresa = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Empresa",
            width=130,
            height=32,
            corner_radius=6
        )
        self.entry_empresa.grid(row=0, column=2, padx=2, pady=2)
        
        self.entry_telefono = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Teléfono",
            width=100,
            height=32,
            corner_radius=6
        )
        self.entry_telefono.grid(row=0, column=3, padx=2, pady=2)
        
        self.combo_especialidad = ctk.CTkComboBox(
            campos_frame,
            values=[
                "plomería", "electricidad", "pintura", "albañilería",
                "jardinería", "limpieza", "seguridad", "mantenimiento general",
                "aire acondicionado", "ascensores", "cerrajería", "otro"
            ],
            width=150,
            height=32,
            corner_radius=6
        )
        self.combo_especialidad.grid(row=1, column=0, padx=2, pady=2)
        self.combo_especialidad.set("mantenimiento general")
        
        self.combo_unidad = ctk.CTkComboBox(
            campos_frame,
            values=["-- Sin asignar --"],
            width=130,
            height=32,
            corner_radius=6
        )
        self.combo_unidad.grid(row=1, column=1, padx=2, pady=2)
        self.combo_unidad.set("-- Sin asignar --")
        
        self.entry_fecha_inicio = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Inicio (AAAA-MM-DD)",
            width=120,
            height=32,
            corner_radius=6
        )
        self.entry_fecha_inicio.grid(row=1, column=2, padx=2, pady=2)
        
        self.entry_fecha_fin = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Culminación (AAAA-MM-DD)",
            width=140,
            height=32,
            corner_radius=6
        )
        self.entry_fecha_fin.grid(row=1, column=3, padx=2, pady=2)
        
        self.text_observaciones = ctk.CTkEntry(
            campos_frame,
            placeholder_text="Observaciones...",
            width=300,
            height=32,
            corner_radius=6
        )
        self.text_observaciones.grid(row=2, column=0, columnspan=4, padx=2, pady=2, sticky="ew")
    
    def crear_tabla(self):
        """Crea la tabla para mostrar los contratistas."""
        tabla_frame = ctk.CTkFrame(
            self,
            fg_color=COLORES['fondo_secundario'],
            corner_radius=10
        )
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        titulo_tabla = ctk.CTkLabel(
            tabla_frame,
            text="📋 Contratistas Registrados",
            font=FUENTES['encabezado'],
            text_color=COLORES['acento']
        )
        titulo_tabla.pack(anchor="w", padx=15, pady=(10, 3))
        
        contenedor_tabla = ctk.CTkFrame(tabla_frame, fg_color="transparent")
        contenedor_tabla.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        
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
        
        columnas = ('id', 'nombre', 'especialidad', 'unidad', 'inicio', 'fin', 'estado', 'dias')
        self.tabla = ttk.Treeview(scroll_y, columns=columnas, show='headings', height=4)
        
        self.tabla.heading('id', text='ID')
        self.tabla.heading('nombre', text='Nombre')
        self.tabla.heading('especialidad', text='Especialidad')
        self.tabla.heading('unidad', text='Unidad')
        self.tabla.heading('inicio', text='Inicio')
        self.tabla.heading('fin', text='Culminación')
        self.tabla.heading('estado', text='Estado')
        self.tabla.heading('dias', text='Días Rest.')
        
        self.tabla.column('id', width=40, anchor='center')
        self.tabla.column('nombre', width=150)
        self.tabla.column('especialidad', width=110)
        self.tabla.column('unidad', width=80, anchor='center')
        self.tabla.column('inicio', width=85, anchor='center')
        self.tabla.column('fin', width=85, anchor='center')
        self.tabla.column('estado', width=80, anchor='center')
        self.tabla.column('dias', width=70, anchor='center')
        
        self.tabla.pack(fill="both", expand=True)
        self.tabla.bind('<<TreeviewSelect>>', self.al_seleccionar)
        self.tabla.bind('<Double-1>', self.al_doble_clic)
    
    def crear_botones_accion(self):
        """Crea los botones de acción."""
        botones_frame = ctk.CTkFrame(self, fg_color="transparent")
        botones_frame.pack(fill="x", padx=20, pady=10)
        
        btn_nuevo = ctk.CTkButton(
            botones_frame, text="🆕 Nuevo",
            command=self.limpiar_formulario,
            fg_color=COLORES['exito'], hover_color='#00b894',
            corner_radius=8, width=120, height=40
        )
        btn_nuevo.pack(side="left", padx=3)
        
        btn_guardar = ctk.CTkButton(
            botones_frame, text="💾 Guardar",
            command=self.guardar_contratista,
            fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
            corner_radius=8, width=120, height=40
        )
        btn_guardar.pack(side="left", padx=3)
        
        btn_renovar = ctk.CTkButton(
            botones_frame, text="🔄 Renovar",
            command=self.renovar_contrato,
            fg_color='#6c5ce7', hover_color='#5b4cc4',
            corner_radius=8, width=120, height=40
        )
        btn_renovar.pack(side="left", padx=3)
        
        btn_eliminar = ctk.CTkButton(
            botones_frame, text="🗑️ Eliminar",
            command=self.eliminar_contratista,
            fg_color=COLORES['error'], hover_color='#ff6b6b',
            corner_radius=8, width=120, height=40
        )
        btn_eliminar.pack(side="left", padx=3)
        
        btn_cerrar = ctk.CTkButton(
            botones_frame, text="✖ Cerrar",
            command=self.destroy,
            fg_color=COLORES['fondo_widget'], hover_color=COLORES['fondo_hover'],
            corner_radius=8, width=100, height=40
        )
        btn_cerrar.pack(side="right", padx=3)
    
    def cargar_unidades(self):
        """Carga las unidades en el combobox."""
        self.unidades_cache = self.db.obtener_unidades_lista()
        valores = ["-- Sin asignar --"] + self.unidades_cache
        self.combo_unidad.configure(values=valores)
    
    def verificar_vencimientos(self):
        """Verifica contratos próximos a vencer y muestra advertencia."""
        contratistas = self.db.obtener_todos('contratistas', 'fecha_fin')
        hoy = datetime.now().date()
        proximos = []
        
        for con in contratistas:
            if con['fecha_fin'] and con['estado_contrato'] == 'activo':
                try:
                    fecha_fin = datetime.strptime(con['fecha_fin'], '%Y-%m-%d').date()
                    dias_restantes = (fecha_fin - hoy).days
                    
                    if 0 <= dias_restantes <= 2:
                        proximos.append({
                            'nombre': con['nombre'],
                            'fecha_fin': con['fecha_fin'],
                            'dias': dias_restantes,
                            'id': con['id']
                        })
                except:
                    pass
        
        if proximos:
            mensaje = "⚠️ CONTRATOS POR VENCER:\n\n"
            for p in proximos:
                if p['dias'] == 0:
                    msj_dias = "VENCE HOY"
                elif p['dias'] == 1:
                    msj_dias = "Vence mañana"
                else:
                    msj_dias = f"{p['dias']} días restantes"
                mensaje += f"• {p['nombre']}: {msj_dias}\n"
            mensaje += "\n¿Desea renovar alguno?"
            
            respuesta = messagebox.askyesno("⚠️ Alerta de Vencimiento", mensaje)
            if respuesta:
                self.mostrar_alertas()
    
    def mostrar_alertas(self):
        """Muestra ventana con todos los contratos próximos a vencer."""
        contratistas = self.db.obtener_todos('contratistas', 'fecha_fin')
        hoy = datetime.now().date()
        
        alert_window = ctk.CTkToplevel(self)
        alert_window.title("⚠️ Alertas de Vencimiento")
        alert_window.geometry("500x400")
        alert_window.configure(fg_color=COLORES['fondo_principal'])
        alert_window.transient(self)
        alert_window.grab_set()
        
        titulo = ctk.CTkLabel(
            alert_window,
            text="⚠️ CONTRATOS POR VENCER",
            font=FUENTES['encabezado'],
            text_color=COLORES['advertencia']
        )
        titulo.pack(pady=15)
        
        scroll_frame = ctk.CTkScrollableFrame(alert_window, fg_color="transparent", height=300)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        proximos = []
        for con in contratistas:
            if con['fecha_fin'] and con['estado_contrato'] == 'activo':
                try:
                    fecha_fin = datetime.strptime(con['fecha_fin'], '%Y-%m-%d').date()
                    dias_restantes = (fecha_fin - hoy).days
                    
                    if dias_restantes <= 7:
                        unidad_info = ""
                        if con['unidad_id']:
                            unidad = self.db.obtener_unidad_info(con['unidad_id'])
                            if unidad:
                                unidad_info = f"{unidad['torre']}-{unidad['apartamento']}"
                        
                        proximos.append({
                            'id': con['id'],
                            'nombre': con['nombre'],
                            'especialidad': con['especialidad'] or '',
                            'unidad': unidad_info or 'N/A',
                            'fecha_fin': con['fecha_fin'],
                            'dias': dias_restantes
                        })
                except:
                    pass
        
        if not proximos:
            sin_alertas = ctk.CTkLabel(
                scroll_frame,
                text="✅ No hay contratos por vencer en los próximos 7 días",
                font=FUENTES['cuerpo'],
                text_color=COLORES['exito']
            )
            sin_alertas.pack(pady=20)
        else:
            for p in sorted(proximos, key=lambda x: x['dias']):
                if p['dias'] <= 2:
                    color_estado = COLORES['error']
                    msj_estado = "🔴 URGENTE"
                elif p['dias'] <= 5:
                    color_estado = COLORES['advertencia']
                    msj_estado = "🟡 PRÓXIMO"
                else:
                    color_estado = COLORES['texto_secundario']
                    msj_estado = "🟢 OK"
                
                if p['dias'] < 0:
                    dias_txt = f"Venció hace {abs(p['dias'])} día(s)"
                elif p['dias'] == 0:
                    dias_txt = "VENCE HOY"
                elif p['dias'] == 1:
                    dias_txt = "Vence mañana"
                else:
                    dias_txt = f"{p['dias']} días restantes"
                
                card = ctk.CTkFrame(scroll_frame, fg_color=COLORES['fondo_widget'], corner_radius=8)
                card.pack(fill="x", pady=5, padx=5)
                
                info = ctk.CTkLabel(
                    card,
                    text=f"{p['nombre']} ({p['especialidad']})\nUnidad: {p['unidad']} | Fin: {p['fecha_fin']}\n{dias_txt}",
                    font=FUENTES['cuerpo'],
                    text_color=COLORES['texto_principal'],
                    justify="left"
                )
                info.pack(anchor="w", padx=10, pady=8)
                
                estado_lbl = ctk.CTkLabel(
                    card,
                    text=msj_estado,
                    font=FUENTES['boton'],
                    text_color=color_estado
                )
                estado_lbl.pack(side="right", padx=10)
        
        btn_cerrar = ctk.CTkButton(
            alert_window,
            text="Cerrar",
            command=alert_window.destroy,
            fg_color=COLORES['fondo_widget'],
            width=100,
            height=35
        )
        btn_cerrar.pack(pady=15)
    
    def renovar_contrato(self):
        """Permite renovar la fecha de un contrato seleccionado."""
        if not self.registro_seleccionado:
            messagebox.showwarning("Sin selección", "Seleccione un contratista de la tabla")
            return
        
        dialog = ctk.CTkInputDialog(
            text="Ingrese nueva fecha de culminación (AAAA-MM-DD):",
            title="Renovar Contrato"
        )
        nueva_fecha = dialog.get_input()
        
        if nueva_fecha:
            try:
                datetime.strptime(nueva_fecha, '%Y-%m-%d')
                self.entry_fecha_fin.delete(0, 'end')
                self.entry_fecha_fin.insert(0, nueva_fecha)
                self.guardar_contratista()
                messagebox.showinfo("Éxito", "Contrato renovado correctamente")
            except ValueError:
                messagebox.showerror("Error", "Formato de fecha inválido. Use AAAA-MM-DD")
    
    def buscar_contratistas(self):
        """Busca contratistas según el término de búsqueda."""
        self.termino_busqueda = self.entry_busqueda.get().strip()
        self.cargar_contratistas()
    
    def limpiar_busqueda(self):
        """Limpia la búsqueda y muestra todos los registros."""
        self.entry_busqueda.delete(0, 'end')
        self.termino_busqueda = ""
        self.cargar_contratistas()
    
    def cargar_contratistas(self):
        """Carga los contratistas desde la base de datos."""
        for item in self.tabla.get_children():
            self.tabla.delete(item)
        
        if self.termino_busqueda:
            contratistas = self.db.buscar_general('contratistas', self.termino_busqueda, ['nombre', 'empresa'])
        else:
            contratistas = self.db.obtener_todos('contratistas', 'nombre')
        
        total = len(contratistas)
        if self.termino_busqueda:
            self.lbl_resultados.configure(text=f"📊 {total} resultado(s)")
        else:
            self.lbl_resultados.configure(text=f"📊 {total} contratista(s)")
        
        hoy = datetime.now().date()
        
        for con in contratistas:
            unidad_info = ""
            if con['unidad_id']:
                unidad = self.db.obtener_unidad_info(con['unidad_id'])
                if unidad:
                    unidad_info = f"{unidad['torre']}-{unidad['apartamento']}"
            
            fecha_inicio = con['fecha_inicio'] or ''
            fecha_fin = con['fecha_fin'] or ''
            estado = con['estado_contrato'] or 'activo'
            
            dias_restantes = ""
            if fecha_fin and estado == 'activo':
                try:
                    fecha_fin_dt = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
                    dias = (fecha_fin_dt - hoy).days
                    if dias < 0:
                        dias_restantes = f"⚠️-{abs(dias)}"
                    elif dias == 0:
                        dias_restantes = "⚠️ 0"
                    elif dias <= 2:
                        dias_restantes = f"⚠️ {dias}"
                    else:
                        dias_restantes = str(dias)
                except:
                    dias_restantes = ""
            
            valores = (
                con['id'],
                con['nombre'],
                con['especialidad'] or '',
                unidad_info or '-',
                fecha_inicio,
                fecha_fin,
                estado,
                dias_restantes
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
            if valores[2]:
                con = self.db.obtener_por_id('contratistas', valores[0])
                if con:
                    self.entry_cedula.insert(0, con['cedula'] or '')
                    self.entry_empresa.delete(0, 'end')
                    self.entry_empresa.insert(0, con['empresa'] or '')
                    self.entry_telefono.delete(0, 'end')
                    self.entry_telefono.insert(0, con['telefono'] or '')
                    self.combo_especialidad.set(con['especialidad'] or 'mantenimiento general')
                    
                    unidad_str = "-- Sin asignar --"
                    if con['unidad_id']:
                        unidad = self.db.obtener_unidad_info(con['unidad_id'])
                        if unidad:
                            unidad_str = f"{unidad['torre']}-{unidad['apartamento']}"
                    self.combo_unidad.set(unidad_str)
            
            self.entry_fecha_inicio.delete(0, 'end')
            self.entry_fecha_inicio.insert(0, valores[4])
            self.entry_fecha_fin.delete(0, 'end')
            self.entry_fecha_fin.insert(0, valores[5])
            
            if valores[6]:
                self.text_observaciones.delete(0, 'end')
                con = self.db.obtener_por_id('contratistas', valores[0])
                if con:
                    self.text_observaciones.insert(0, con['observaciones'] or '')
            
            self.actualizando = True
    
    def al_doble_clic(self, event):
        """Evento al hacer doble clic."""
        self.al_seleccionar(event)
    
    def guardar_contratista(self):
        """Guarda un nuevo contratista o actualiza uno existente."""
        nombre = self.entry_nombre.get().strip()
        cedula = self.entry_cedula.get().strip()
        empresa = self.entry_empresa.get().strip()
        telefono = self.entry_telefono.get().strip()
        especialidad = self.combo_especialidad.get()
        unidad_str = self.combo_unidad.get()
        fecha_inicio = self.entry_fecha_inicio.get().strip()
        fecha_fin = self.entry_fecha_fin.get().strip()
        observaciones = self.text_observaciones.get().strip()
        
        if not nombre:
            messagebox.showwarning("Campo requerido", "Ingrese el nombre")
            self.entry_nombre.focus()
            return
        
        unidad_id = None
        if unidad_str != "-- Sin asignar --":
            partes = unidad_str.split('-')
            if len(partes) == 2:
                unidad_id = self.db.obtener_unidad_id(partes[0], partes[1])
        
        estado_contrato = 'activo'
        if fecha_fin:
            try:
                fecha_fin_dt = datetime.strptime(fecha_fin, '%Y-%m-%d').date()
                if fecha_fin_dt < datetime.now().date():
                    estado_contrato = 'vencido'
            except:
                pass
        
        modelo = ModeloContratista(
            nombre, cedula, empresa, telefono, especialidad,
            unidad_id, fecha_inicio, fecha_fin, None, observaciones, estado_contrato
        )
        valido, mensaje = modelo.validar()
        
        if not valido:
            messagebox.showwarning("Error de validación", mensaje)
            return
        
        datos = modelo.a_diccionario()
        
        try:
            if self.actualizando and self.registro_seleccionado:
                self.db.actualizar('contratistas', self.registro_seleccionado, datos)
                messagebox.showinfo("Éxito", "Contratista actualizado correctamente")
            else:
                self.db.insertar('contratistas', datos)
                messagebox.showinfo("Éxito", "Contratista creado correctamente")
            
            self.limpiar_formulario()
            self.cargar_contratistas()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {str(e)}")
    
    def eliminar_contratista(self):
        """Elimina el contratista seleccionado."""
        if not self.registro_seleccionado:
            messagebox.showwarning("Sin selección", "Seleccione un contratista para eliminar")
            return
        
        confirmacion = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Está seguro de eliminar este contratista?"
        )
        
        if not confirmacion:
            return
        
        try:
            self.db.eliminar('contratistas', self.registro_seleccionado)
            messagebox.showinfo("Éxito", "Contratista eliminado correctamente")
            self.limpiar_formulario()
            self.cargar_contratistas()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")
    
    def limpiar_formulario(self):
        """Limpia el formulario."""
        self.entry_nombre.delete(0, 'end')
        self.entry_cedula.delete(0, 'end')
        self.entry_empresa.delete(0, 'end')
        self.entry_telefono.delete(0, 'end')
        self.combo_especialidad.set("mantenimiento general")
        self.combo_unidad.set("-- Sin asignar --")
        self.entry_fecha_inicio.delete(0, 'end')
        self.entry_fecha_fin.delete(0, 'end')
        self.text_observaciones.delete(0, 'end')
        self.registro_seleccionado = None
        self.actualizando = False
        
        for item in self.tabla.selection():
            self.tabla.selection_remove(item)
