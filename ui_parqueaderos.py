# -*- coding: utf-8 -*-
"""
Gestión de Parqueaderos - Refactorizado con Controller.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers import ParqueaderoController, UnidadController
from config import COLORES, FUENTES, DIMENSIONES


class VentanaParqueaderos(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.controller = ParqueaderoController()
        self.unidad_controller = UnidadController()
        self.entity_name = "parqueadero"
        self.title("🚗 Gestión de Parqueaderos")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.selected_id = None
        self.updating = False
        self.search_term = ""
        
        self._setup_ui()
        self._load_data()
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
        container.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(container, text="🔍", font=('Segoe UI Emoji', 18)).pack(side="left", padx=(0, 10))
        
        self.search_entry = ctk.CTkEntry(container, placeholder_text="Buscar por número o placa...",
                                          width=350, height=38, corner_radius=8, font=FUENTES['cuerpo'])
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self._on_search())
        
        ctk.CTkButton(container, text="Buscar", command=self._on_search,
                      fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
                      width=100, height=38, font=FUENTES['boton']).pack(side="left", padx=5)
        
        ctk.CTkButton(container, text="Limpiar", command=self._on_clear_search,
                      fg_color=COLORES['fondo_widget'], hover_color=COLORES['fondo_hover'],
                      width=100, height=38, font=FUENTES['boton']).pack(side="left", padx=5)
        
        self.search_label = ctk.CTkLabel(container, text="", font=FUENTES['pequeno'], text_color=COLORES['texto_secundario'])
        self.search_label.pack(side="right", padx=10)
    
    def _create_form(self):
        form_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        form_frame.pack(fill="x", padx=20, pady=(10, 5))
        
        ctk.CTkLabel(form_frame, text="📝 Datos del Parqueadero",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(10, 3))
        
        campos = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos.pack(fill="x", padx=15, pady=5)
        
        self.entry_numero = ctk.CTkEntry(campos, placeholder_text="Número", width=100, height=35, corner_radius=6)
        self.entry_numero.grid(row=0, column=0, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(campos, values=["cubierto", "descubierto"],
                                           width=110, height=35, corner_radius=6)
        self.combo_tipo.grid(row=0, column=1, padx=3, pady=3)
        self.combo_tipo.set("cubierto")
        
        self.combo_estado = ctk.CTkComboBox(campos, values=["disponible", "ocupado", "reservado", "mantenimiento"],
                                             width=110, height=35, corner_radius=6)
        self.combo_estado.grid(row=0, column=2, padx=3, pady=3)
        self.combo_estado.set("disponible")
        
        self.combo_unidad = ctk.CTkComboBox(campos, values=["-- Sin asignar --"], width=130, height=35, corner_radius=6)
        self.combo_unidad.grid(row=0, column=3, padx=3, pady=3)
        self.combo_unidad.set("-- Sin asignar --")
        
        vehiculo_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        vehiculo_frame.pack(fill="x", padx=15, pady=(3, 8))
        
        ctk.CTkLabel(vehiculo_frame, text="🚗 Vehículo:", font=FUENTES['etiqueta']).pack(side="left", padx=(0, 5))
        
        self.entry_placa = ctk.CTkEntry(vehiculo_frame, placeholder_text="Placa", width=100, height=32, corner_radius=6)
        self.entry_placa.pack(side="left", padx=3)
        
        self.entry_marca = ctk.CTkEntry(vehiculo_frame, placeholder_text="Marca", width=100, height=32, corner_radius=6)
        self.entry_marca.pack(side="left", padx=3)
        
        self.entry_color = ctk.CTkEntry(vehiculo_frame, placeholder_text="Color", width=90, height=32, corner_radius=6)
        self.entry_color.pack(side="left", padx=3)
    
    def _create_table(self):
        tabla_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(tabla_frame, text="📋 Parqueaderos Registrados",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(15, 5))
        
        ctk.CTkFrame(tabla_frame, height=2, fg_color=COLORES['acento']).pack(fill="x", padx=15, pady=(0, 10))
        
        container = ctk.CTkFrame(tabla_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scroll = ctk.CTkScrollableFrame(container, orientation="vertical", fg_color="transparent", height=150)
        scroll.pack(fill="both", expand=True)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'],
                        fieldbackground=COLORES['tabla_fila'], rowheight=28, font=FUENTES['cuerpo'])
        style.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'],
                        font=FUENTES['encabezado'], rowheight=32)
        style.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        cols = [('id', 'ID', 40), ('numero', 'Número', 80), ('tipo', 'Tipo', 90),
                ('estado', 'Estado', 100), ('unidad', 'Unidad', 80), ('placa', 'Placa', 90),
                ('marca', 'Marca', 100), ('color', 'Color', 90)]
        
        self.table = ttk.Treeview(scroll, columns=[c[0] for c in cols], show='headings', height=4)
        for col_id, col_name, width in cols:
            self.table.heading(col_id, text=col_name)
            self.table.column(col_id, width=width, anchor='center' if col_id in ('id', 'numero', 'tipo', 'estado', 'unidad', 'placa') else 'w')
        
        self.table.pack(fill="both", expand=True)
        self.table.bind('<<TreeviewSelect>>', lambda e: self._on_select())
        self.table.bind('<Double-1>', lambda e: self._on_select())
    
    def _create_buttons(self):
        ctk.CTkFrame(self, height=3, fg_color=COLORES['acento']).pack(fill="x", padx=20, pady=(5, 0))
        
        btns = ctk.CTkFrame(self, fg_color="transparent")
        btns.pack(fill="x", padx=20, pady=15)
        
        for text, cmd, fg, hover in [
            ("🆕 Nuevo", self._on_clear, COLORES['exito'], '#00b894'),
            ("💾 Guardar", self._on_save, COLORES['acento'], COLORES['acento_hover']),
            ("🗑️ Eliminar", self._on_delete, COLORES['error'], '#ff6b6b'),
        ]:
            ctk.CTkButton(btns, text=text, command=cmd, fg_color=fg, hover_color=hover,
                          corner_radius=10, width=140, height=45, font=FUENTES['boton']).pack(side="left", padx=5)
        
        ctk.CTkButton(btns, text="✖ Cerrar", command=self.destroy, fg_color=COLORES['fondo_widget'],
                      hover_color=COLORES['fondo_hover'], corner_radius=10, width=140, height=45,
                      font=FUENTES['boton']).pack(side="right", padx=5)
    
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
                self.entry_numero.delete(0, 'end')
                self.entry_numero.insert(0, data.get('numero', ''))
                self.combo_tipo.set(data.get('tipo', 'cubierto'))
                self.combo_estado.set(data.get('estado', 'disponible'))
                self.combo_unidad.set(data.get('unidad_nombre', '') or "-- Sin asignar --")
                self.entry_placa.delete(0, 'end')
                self.entry_placa.insert(0, data.get('placa', '') or '')
                self.entry_marca.delete(0, 'end')
                self.entry_marca.insert(0, data.get('marca', '') or '')
                self.entry_color.delete(0, 'end')
                self.entry_color.insert(0, data.get('color', '') or '')
            self.updating = True
    
    def _on_save(self):
        data = {
            'numero': self.entry_numero.get().strip(),
            'tipo': self.combo_tipo.get(),
            'estado': self.combo_estado.get(),
            'unidad_nombre': self.combo_unidad.get(),
            'placa': self.entry_placa.get().strip(),
            'marca': self.entry_marca.get().strip(),
            'color': self.entry_color.get().strip(),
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
            messagebox.showwarning("Sin selección", "Seleccione un parqueadero")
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
        self.entry_numero.delete(0, 'end')
        self.combo_tipo.set("cubierto")
        self.combo_estado.set("disponible")
        self.combo_unidad.set("-- Sin asignar --")
        self.entry_placa.delete(0, 'end')
        self.entry_marca.delete(0, 'end')
        self.entry_color.delete(0, 'end')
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
            self.search_label.configure(text=f"📊 {len(data)} parqueadero(s)")
        
        for row in data:
            self.table.insert('', 'end', values=(
                row.get('id', ''), row.get('numero', ''), row.get('tipo', ''),
                row.get('estado', ''), row.get('unidad_nombre', ''),
                row.get('placa', ''), row.get('marca', ''), row.get('color', '')
            ))
