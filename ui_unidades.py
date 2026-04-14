# -*- coding: utf-8 -*-
"""
Gestión de Unidades - Refactorizado con Controller y componentes base.
"""

import customtkinter as ctk
from tkinter import messagebox
from controllers import UnidadController
from config import COLORES, FUENTES, DIMENSIONES


class VentanaUnidades(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.controller = UnidadController()
        self.entity_name = "unidad"
        self.title("📋 Gestión de Unidades Toronto")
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
        
        self.search_entry = ctk.CTkEntry(container, placeholder_text="Buscar por torre, apartamento...",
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
        
        ctk.CTkLabel(form_frame, text="📝 Datos de la Unidad",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(10, 3))
        
        campos = ctk.CTkFrame(form_frame, fg_color="transparent")
        campos.pack(fill="x", padx=15, pady=5)
        
        self.entry_torre = ctk.CTkEntry(campos, placeholder_text="Torre", width=100, height=35, corner_radius=6)
        self.entry_torre.grid(row=0, column=0, padx=3, pady=3)
        
        self.entry_apartamento = ctk.CTkEntry(campos, placeholder_text="Apartamento", width=100, height=35, corner_radius=6)
        self.entry_apartamento.grid(row=0, column=1, padx=3, pady=3)
        
        self.entry_piso = ctk.CTkEntry(campos, placeholder_text="Piso", width=80, height=35, corner_radius=6)
        self.entry_piso.grid(row=0, column=2, padx=3, pady=3)
        
        self.combo_tipo = ctk.CTkComboBox(campos, values=["residencial", "comercial", "mixto"],
                                          width=120, height=35, corner_radius=6)
        self.combo_tipo.grid(row=0, column=3, padx=3, pady=3)
        self.combo_tipo.set("residencial")
        
        self.combo_estado = ctk.CTkComboBox(campos, values=["disponible", "ocupado", "mantenimiento"],
                                             width=120, height=35, corner_radius=6)
        self.combo_estado.grid(row=0, column=4, padx=3, pady=3)
        self.combo_estado.set("disponible")
    
    def _create_table(self):
        tabla_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        tabla_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(tabla_frame, text="📋 Unidades Registradas",
                     font=FUENTES['encabezado'], text_color=COLORES['acento']).pack(anchor="w", padx=15, pady=(15, 5))
        
        ctk.CTkFrame(tabla_frame, height=2, fg_color=COLORES['acento']).pack(fill="x", padx=15, pady=(0, 10))
        
        from tkinter import ttk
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
        
        self.table = ttk.Treeview(scroll, columns=('id', 'torre', 'apartamento', 'piso', 'tipo', 'estado'),
                                   show='headings', height=5)
        
        for col, name, width in [('id', 'ID', 50), ('torre', 'Torre', 100), ('apartamento', 'Apartamento', 120),
                                  ('piso', 'Piso', 80), ('tipo', 'Tipo', 120), ('estado', 'Estado', 120)]:
            self.table.heading(col, text=name)
            self.table.column(col, width=width, anchor='center')
        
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
            self.entry_torre.delete(0, 'end')
            self.entry_torre.insert(0, vals[1])
            self.entry_apartamento.delete(0, 'end')
            self.entry_apartamento.insert(0, vals[2])
            self.entry_piso.delete(0, 'end')
            self.entry_piso.insert(0, vals[3] or '')
            self.combo_tipo.set(vals[4])
            self.combo_estado.set(vals[5])
            self.updating = True
    
    def _on_save(self):
        data = {
            'torre': self.entry_torre.get().strip(),
            'apartamento': self.entry_apartamento.get().strip(),
            'piso': self.entry_piso.get().strip(),
            'tipo': self.combo_tipo.get(),
            'estado': self.combo_estado.get(),
        }
        
        success, message = self.controller.create(data) if not self.updating else self.controller.update(self.selected_id, data)
        
        if success:
            messagebox.showinfo("Éxito", message)
            self._on_clear()
            self._load_data()
        else:
            messagebox.showwarning("Error", message)
    
    def _on_delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sin selección", "Seleccione una unidad")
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
        self.entry_torre.delete(0, 'end')
        self.entry_apartamento.delete(0, 'end')
        self.entry_piso.delete(0, 'end')
        self.combo_tipo.set("residencial")
        self.combo_estado.set("disponible")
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
        
        data = self.controller.search(self.search_term) if self.search_term else self.controller.get_all()
        
        if self.search_term:
            self.search_label.configure(text=f"📊 {len(data)} resultado(s)")
        else:
            self.search_label.configure(text=f"📊 {len(data)} unidad(es)")
        
        for row in data:
            self.table.insert('', 'end', values=(
                row.get('id', ''), row.get('torre', ''), row.get('apartamento', ''),
                row.get('piso', ''), row.get('tipo', ''), row.get('estado', '')
            ))
