# -*- coding: utf-8 -*-
"""
Gestión de Contratistas - Refactorizado con Controller.
Incluye sistema de alertas de vencimiento.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
from controllers import ContratistaController, UnidadController
from config import COLORES, FUENTES, DIMENSIONES


class VentanaContratistas(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.controller = ContratistaController()
        self.unidad_controller = UnidadController()
        self.entity_name = "contratista"
        self.title("🔧 Gestión de Contratistas")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.selected_id = None
        self.updating = False
        self.search_term = ""
        
        self._setup_ui()
        self._load_data()
        self._check_expiring()
        self._center_window()
        self.grab_set()
    
    def _center_window(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        ww = self.winfo_width()
        wh = self.winfo_height()
        self.geometry(f"+{(sw-ww)//2}+{(sh-wh)//2}")
    
    def _setup_ui(self):
        self._create_search_bar()
        self._create_form()
        self._create_table()
        self._create_buttons()
    
    def _create_search_bar(self):
        frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        frame.pack(fill="x", padx=20, pady=(20, 10))
        
        container = ctk.CTkFrame(frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=10)
        
        ctk.CTkLabel(container, text="🔍", font=('Segoe UI Emoji', 18)).pack(side="left", padx=(0, 10))
        
        self.search_entry = ctk.CTkEntry(container, placeholder_text="Buscar por nombre o empresa...",
                                          width=300, height=35, corner_radius=8, font=FUENTES['cuerpo'])
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self._on_search())
        
        ctk.CTkButton(container, text="Buscar", command=self._on_search,
                      fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
                      width=90, height=35, font=FUENTES['boton']).pack(side="left", padx=3)
        
        ctk.CTkButton(container, text="Limpiar", command=self._on_clear_search,
                      fg_color=COLORES['fondo_widget'], hover_color=COLORES['fondo_hover'],
                      width=90, height=35, font=FUENTES['boton']).pack(side="left", padx=3)
        
        ctk.CTkButton(container, text="⚠️ Alertas", command=self._show_alerts,
                      fg_color=COLORES['advertencia'], hover_color='#e6ac00',
                      width=90, height=35, font=FUENTES['boton']).pack(side="left", padx=3)
        
        self.search_label = ctk.CTkLabel(container, text="", font=FUENTES['pequeno'], text_color=COLORES['texto_secundario'])
        self.search_label.pack(side="right", padx=10)
    
    def _create_form(self):
        form_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        form_frame.pack(fill="x", padx=20, pady=(10, 5))
        
        ctk.CTkLabel(form_frame, text="📝 Datos del Contratista",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(10, 3))
        
        campos = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos.pack(fill="x", padx=15, pady=5)
        
        self.entry_nombre = ctk.CTkEntry(campos, placeholder_text="Nombre completo", width=160, height=32, corner_radius=6)
        self.entry_nombre.grid(row=0, column=0, padx=2, pady=2)
        
        self.entry_cedula = ctk.CTkEntry(campos, placeholder_text="Cédula", width=110, height=32, corner_radius=6)
        self.entry_cedula.grid(row=0, column=1, padx=2, pady=2)
        
        self.entry_empresa = ctk.CTkEntry(campos, placeholder_text="Empresa", width=130, height=32, corner_radius=6)
        self.entry_empresa.grid(row=0, column=2, padx=2, pady=2)
        
        self.entry_telefono = ctk.CTkEntry(campos, placeholder_text="Teléfono", width=100, height=32, corner_radius=6)
        self.entry_telefono.grid(row=0, column=3, padx=2, pady=2)
        
        self.combo_especialidad = ctk.CTkComboBox(campos,
            values=["plomería", "electricidad", "pintura", "albañilería", "jardinería", "limpieza",
                    "seguridad", "mantenimiento general", "aire acondicionado", "ascensores", "cerrajería", "otro"],
            width=150, height=32, corner_radius=6)
        self.combo_especialidad.grid(row=1, column=0, padx=2, pady=2)
        self.combo_especialidad.set("mantenimiento general")
        
        self.combo_unidad = ctk.CTkComboBox(campos, values=["-- Sin asignar --"], width=130, height=32, corner_radius=6)
        self.combo_unidad.grid(row=1, column=1, padx=2, pady=2)
        self.combo_unidad.set("-- Sin asignar --")
        
        self.entry_fecha_inicio = ctk.CTkEntry(campos, placeholder_text="Inicio (AAAA-MM-DD)", width=120, height=32, corner_radius=6)
        self.entry_fecha_inicio.grid(row=1, column=2, padx=2, pady=2)
        
        self.entry_fecha_fin = ctk.CTkEntry(campos, placeholder_text="Culminación (AAAA-MM-DD)", width=140, height=32, corner_radius=6)
        self.entry_fecha_fin.grid(row=1, column=3, padx=2, pady=2)
        
        self.entry_observaciones = ctk.CTkEntry(campos, placeholder_text="Observaciones...", width=300, height=32, corner_radius=6)
        self.entry_observaciones.grid(row=2, column=0, columnspan=4, padx=2, pady=2, sticky="ew")
    
    def _create_table(self):
        tabla_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(tabla_frame, text="📋 Contratistas Registrados",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(10, 3))
        
        container = ctk.CTkFrame(tabla_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=(0, 10))
        
        scroll = ctk.CTkScrollableFrame(container, orientation="vertical", fg_color="transparent", height=150)
        scroll.pack(fill="both", expand=True)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'],
                        fieldbackground=COLORES['tabla_fila'], rowheight=28, font=FUENTES['cuerpo'])
        style.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'],
                        font=FUENTES['encabezado'], rowheight=32)
        style.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        cols = [('id', 'ID', 40), ('nombre', 'Nombre', 150), ('especialidad', 'Especialidad', 110),
                ('unidad', 'Unidad', 80), ('inicio', 'Inicio', 85), ('fin', 'Culminación', 85),
                ('estado', 'Estado', 80), ('dias', 'Días', 70)]
        
        self.table = ttk.Treeview(scroll, columns=[c[0] for c in cols], show='headings', height=4)
        for col_id, col_name, width in cols:
            self.table.heading(col_id, text=col_name)
            self.table.column(col_id, width=width, anchor='center' if col_id != 'nombre' else 'w')
        
        self.table.pack(fill="both", expand=True)
        self.table.bind('<<TreeviewSelect>>', lambda e: self._on_select())
        self.table.bind('<Double-1>', lambda e: self._on_select())
    
    def _create_buttons(self):
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=10)
        
        for text, cmd, fg, hover in [
            ("🆕 Nuevo", self._on_clear, COLORES['exito'], '#00b894'),
            ("💾 Guardar", self._on_save, COLORES['acento'], COLORES['acento_hover']),
            ("🔄 Renovar", self._on_renew, '#6c5ce7', '#5b4cc4'),
            ("🗑️ Eliminar", self._on_delete, COLORES['error'], '#ff6b6b'),
        ]:
            ctk.CTkButton(btns, text=text, command=cmd, fg_color=fg, hover_color=hover,
                          corner_radius=8, width=120, height=40, font=FUENTES['boton']).pack(side="left", padx=3)
        
        ctk.CTkButton(btns, text="✖ Cerrar", command=self.destroy, fg_color=COLORES['fondo_widget'],
                      hover_color=COLORES['fondo_hover'], corner_radius=8, width=100, height=40,
                      font=FUENTES['boton']).pack(side="right", padx=3)
    
    def _check_expiring(self):
        alertas = self.controller.get_expiring_contracts(days=3)
        if alertas:
            msg = "⚠️ CONTRATOS POR VENCER:\n\n"
            for a in alertas:
                dias = a.get('dias_restantes', 0)
                if dias == 0:
                    msg += f"• {a['nombre']}: VENCE HOY\n"
                elif dias == 1:
                    msg += f"• {a['nombre']}: Vence mañana\n"
                else:
                    msg += f"• {a['nombre']}: {dias} días restantes\n"
            msg += "\n¿Desea ver las alertas?"
            if messagebox.askyesno("⚠️ Alerta de Vencimiento", msg):
                self._show_alerts()
    
    def _show_alerts(self):
        alertas_win = ctk.CTkToplevel(self)
        alertas_win.title("⚠️ Alertas de Vencimiento")
        alertas_win.geometry("500x400")
        alertas_win.configure(fg_color=COLORES['fondo_principal'])
        alertas_win.transient(self)
        alertas_win.grab_set()
        
        ctk.CTkLabel(alertas_win, text="⚠️ CONTRATOS POR VENCER",
                      font=FUENTES['encabezado'], text_color=COLORES['advertencia']).pack(pady=15)
        
        scroll = ctk.CTkScrollableFrame(alertas_win, fg_color="transparent", height=300)
        scroll.pack(fill="both", expand=True, padx=20, pady=10)
        
        contratistas = self.controller.get_expiring_contracts(days=7)
        
        if not contratistas:
            ctk.CTkLabel(scroll, text="✅ No hay contratos por vencer en los próximos 7 días",
                         font=FUENTES['cuerpo'], text_color=COLORES['exito']).pack(pady=20)
        else:
            for c in sorted(contratistas, key=lambda x: x.get('dias_restantes', 999)):
                dias = c.get('dias_restantes', 0)
                
                if dias <= 2:
                    color = COLORES['error']
                    estado = "🔴 URGENTE"
                elif dias <= 5:
                    color = COLORES['advertencia']
                    estado = "🟡 PRÓXIMO"
                else:
                    color = COLORES['texto_secundario']
                    estado = "🟢 OK"
                
                if dias < 0:
                    dias_txt = f"Venció hace {abs(dias)} día(s)"
                elif dias == 0:
                    dias_txt = "VENCE HOY"
                elif dias == 1:
                    dias_txt = "Vence mañana"
                else:
                    dias_txt = f"{dias} días restantes"
                
                card = ctk.CTkFrame(scroll, fg_color=COLORES['fondo_widget'], corner_radius=8)
                card.pack(fill="x", pady=5, padx=5)
                
                unidad = c.get('unidad_nombre', '') or c.get('torre', '')
                if c.get('apartamento'):
                    unidad = f"{unidad}-{c.get('apartamento', '')}"
                
                ctk.CTkLabel(card,
                    text=f"{c.get('nombre', '')} ({c.get('especialidad', '')}\n"
                         f"Unidad: {unidad or 'N/A'} | Fin: {c.get('fecha_fin', '')}\n{dias_txt}",
                    font=FUENTES['cuerpo'], text_color=COLORES['texto_principal'], justify="left").pack(anchor="w", padx=10, pady=8)
                
                ctk.CTkLabel(card, text=estado, font=FUENTES['boton'], text_color=color).pack(side="right", padx=10)
        
        ctk.CTkButton(alertas_win, text="Cerrar", command=alertas_win.destroy,
                      fg_color=COLORES['fondo_widget'], width=100, height=35).pack(pady=15)
    
    def _on_renew(self):
        if not self.selected_id:
            messagebox.showwarning("Sin selección", "Seleccione un contratista")
            return
        
        dialog = ctk.CTkInputDialog(text="Nueva fecha de culminación (AAAA-MM-DD):", title="Renovar Contrato")
        nueva_fecha = dialog.get_input()
        
        if nueva_fecha:
            try:
                datetime.strptime(nueva_fecha, '%Y-%m-%d')
                self.entry_fecha_fin.delete(0, 'end')
                self.entry_fecha_fin.insert(0, nueva_fecha)
                self._on_save()
                messagebox.showinfo("Éxito", "Contrato renovado correctamente")
            except ValueError:
                messagebox.showerror("Error", "Formato inválido. Use AAAA-MM-DD")
    
    def _on_select(self):
        sel = self.table.selection()
        if not sel:
            return
        item = self.table.item(sel[0])
        vals = item['values']
        if vals:
            self.selected_id = vals[0]
            data = self.controller.get_by_id(vals[0])
            if data:
                self.entry_nombre.delete(0, 'end')
                self.entry_nombre.insert(0, data.get('nombre', ''))
                self.entry_cedula.delete(0, 'end')
                self.entry_cedula.insert(0, data.get('cedula', '') or '')
                self.entry_empresa.delete(0, 'end')
                self.entry_empresa.insert(0, data.get('empresa', '') or '')
                self.entry_telefono.delete(0, 'end')
                self.entry_telefono.insert(0, data.get('telefono', '') or '')
                self.combo_especialidad.set(data.get('especialidad', 'mantenimiento general'))
                self.combo_unidad.set(data.get('unidad_nombre', '') or "-- Sin asignar --")
                self.entry_fecha_inicio.delete(0, 'end')
                self.entry_fecha_inicio.insert(0, data.get('fecha_inicio', '') or '')
                self.entry_fecha_fin.delete(0, 'end')
                self.entry_fecha_fin.insert(0, data.get('fecha_fin', '') or '')
                self.entry_observaciones.delete(0, 'end')
                self.entry_observaciones.insert(0, data.get('observaciones', '') or '')
            self.updating = True
    
    def _on_save(self):
        data = {
            'nombre': self.entry_nombre.get().strip(),
            'cedula': self.entry_cedula.get().strip(),
            'empresa': self.entry_empresa.get().strip(),
            'telefono': self.entry_telefono.get().strip(),
            'especialidad': self.combo_especialidad.get(),
            'unidad_nombre': self.combo_unidad.get(),
            'fecha_inicio': self.entry_fecha_inicio.get().strip(),
            'fecha_fin': self.entry_fecha_fin.get().strip(),
            'observaciones': self.entry_observaciones.get().strip(),
        }
        
        if data['unidad_nombre'] == "-- Sin asignar --":
            data['unidad_nombre'] = ""
        
        success, message = self.controller.create(data) if not self.updating else self.controller.update(self.selected_id, data)
        
        if success:
            messagebox.showinfo("Éxito", message)
            self._on_clear()
            self._load_data()
        else:
            messagebox.showwarning("Error", message)
    
    def _on_delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sin selección", "Seleccione un contratista")
            return
        if not messagebox.askyesno("Confirmar", "¿Está seguro de eliminar?"):
            return
        
        success, message = self.controller.delete(self.selected_id)
        if success:
            messagebox.showinfo("Éxito", message)
            self._on_clear()
            self._load_data()
        else:
            messagebox.showerror("Error", message)
    
    def _on_clear(self):
        self.entry_nombre.delete(0, 'end')
        self.entry_cedula.delete(0, 'end')
        self.entry_empresa.delete(0, 'end')
        self.entry_telefono.delete(0, 'end')
        self.combo_especialidad.set("mantenimiento general")
        self.combo_unidad.set("-- Sin asignar --")
        self.entry_fecha_inicio.delete(0, 'end')
        self.entry_fecha_fin.delete(0, 'end')
        self.entry_observaciones.delete(0, 'end')
        self.selected_id = None
        self.updating = False
        for item in self.table.selection():
            self.table.selection_remove(item)
    
    def _on_search(self):
        self.search_term = self.search_entry.get().strip()
        self._load_data()
    
    def _on_clear_search(self):
        self.search_entry.delete(0, 'end')
        self.search_term = ""
        self._load_data()
    
    def _load_data(self):
        for item in self.table.get_children():
            self.table.delete(item)
        
        unidades = self.unidad_controller.get_for_combobox()
        self.combo_unidad.configure(values=["-- Sin asignar --"] + unidades)
        
        data = self.controller.search(self.search_term) if self.search_term else self.controller.get_all()
        
        if self.search_term:
            self.search_label.configure(text=f"📊 {len(data)} resultado(s)")
        else:
            self.search_label.configure(text=f"📊 {len(data)} contratista(s)")
        
        hoy = datetime.now().date()
        
        for row in data:
            unidad = row.get('unidad_nombre', '') or (f"{row.get('torre', '')}-{row.get('apartamento', '')}" if row.get('torre') else '-')
            estado = row.get('estado_contrato', 'activo')
            dias = ""
            
            if row.get('fecha_fin') and estado == 'activo':
                try:
                    fin = datetime.strptime(row['fecha_fin'], '%Y-%m-%d').date()
                    d = (fin - hoy).days
                    if d < 0:
                        dias = f"⚠️-{abs(d)}"
                    elif d == 0:
                        dias = "⚠️ 0"
                    elif d <= 2:
                        dias = f"⚠️ {d}"
                    else:
                        dias = str(d)
                except:
                    pass
            
            self.table.insert('', 'end', values=(
                row.get('id', ''), row.get('nombre', ''), row.get('especialidad', ''),
                unidad, row.get('fecha_inicio', '') or '', row.get('fecha_fin', '') or '',
                estado, dias
            ))
