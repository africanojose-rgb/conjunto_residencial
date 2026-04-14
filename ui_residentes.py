# -*- coding: utf-8 -*-
"""
Gestión de Residentes - Refactorizado con Controller.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from controllers import ResidenteController, UnidadController
from config import COLORES, FUENTES, DIMENSIONES


class VentanaResidentes(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.controller = ResidenteController()
        self.unidad_controller = UnidadController()
        self.entity_name = "residente"
        self.title("👥 Gestión de Residentes")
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
        
        self.search_entry = ctk.CTkEntry(container, placeholder_text="Buscar por nombre o cédula...",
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
        
        ctk.CTkLabel(form_frame, text="📝 Datos del Residente",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(10, 3))
        
        campos = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos.pack(fill="x", padx=15, pady=5)
        
        self.entry_nombre = ctk.CTkEntry(campos, placeholder_text="Nombre completo", width=200, height=35, corner_radius=6)
        self.entry_nombre.grid(row=0, column=0, padx=3, pady=3)
        
        self.entry_cedula = ctk.CTkEntry(campos, placeholder_text="Cédula", width=130, height=35, corner_radius=6)
        self.entry_cedula.grid(row=0, column=1, padx=3, pady=3)
        
        self.entry_telefono = ctk.CTkEntry(campos, placeholder_text="Teléfono", width=130, height=35, corner_radius=6)
        self.entry_telefono.grid(row=0, column=2, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(campos, values=["propietario", "inquilino", "familiar"],
                                           width=130, height=35, corner_radius=6)
        self.combo_tipo.grid(row=1, column=0, padx=3, pady=3)
        self.combo_tipo.set("propietario")
        
        self.combo_unidad = ctk.CTkComboBox(campos, values=["-- Sin asignar --"], width=180, height=35, corner_radius=6)
        self.combo_unidad.grid(row=1, column=1, padx=3, pady=3)
        self.combo_unidad.set("-- Sin asignar --")
    
    def _create_table(self):
        tabla_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(tabla_frame, text="📋 Residentes Registrados",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(15, 5))
        
        ctk.CTkFrame(tabla_frame, height=2, fg_color=COLORES['acento']).pack(fill="x", padx=15, pady=(0, 10))
        
        container = ctk.CTkFrame(tabla_frame, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scroll = ctk.CTkScrollableFrame(container, orientation="vertical", fg_color="transparent", height=180)
        scroll.pack(fill="both", expand=True)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'],
                        fieldbackground=COLORES['tabla_fila'], rowheight=28, font=FUENTES['cuerpo'])
        style.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'],
                        font=FUENTES['encabezado'], rowheight=32)
        style.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        cols = [('id', 'ID', 50), ('nombre', 'Nombre', 200), ('cedula', 'Cédula', 120),
                ('telefono', 'Teléfono', 120), ('tipo', 'Tipo', 100), ('unidad', 'Unidad', 100)]
        
        self.table = ttk.Treeview(scroll, columns=[c[0] for c in cols], show='headings', height=5)
        for col_id, col_name, width in cols:
            self.table.heading(col_id, text=col_name)
            self.table.column(col_id, width=width, anchor='center' if col_id == 'id' else 'w')
        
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
                self.entry_nombre.delete(0, 'end')
                self.entry_nombre.insert(0, data.get('nombre', ''))
                self.entry_cedula.delete(0, 'end')
                self.entry_cedula.insert(0, data.get('cedula', ''))
                self.entry_telefono.delete(0, 'end')
                self.entry_telefono.insert(0, data.get('telefono', '') or '')
                self.combo_tipo.set(data.get('tipo', 'propietario'))
                self.combo_unidad.set(data.get('unidad_nombre', '') or "-- Sin asignar --")
            self.updating = True
    
    def _on_save(self):
        data = {
            'nombre': self.entry_nombre.get().strip(),
            'cedula': self.entry_cedula.get().strip(),
            'telefono': self.entry_telefono.get().strip(),
            'tipo': self.combo_tipo.get(),
            'unidad_nombre': self.combo_unidad.get(),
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
            messagebox.showwarning("Sin selección", "Seleccione un residente")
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
        self.entry_telefono.delete(0, 'end')
        self.combo_tipo.set("propietario")
        self.combo_unidad.set("-- Sin asignar --")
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
            self.search_label.configure(text=f"📊 {len(data)} residente(s)")
        
        for row in data:
            self.table.insert('', 'end', values=(
                row.get('id', ''), row.get('nombre', ''), row.get('cedula', ''),
                row.get('telefono', ''), row.get('tipo', ''), row.get('unidad_nombre', '')
            ))
