# -*- coding: utf-8 -*-
"""
CRUDWindow - Ventana base para operaciones CRUD.
Reduce código duplicado en todos los módulos UI.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
from typing import List, Tuple, Callable, Optional, Dict, Any
from config import COLORES, FUENTES, DIMENSIONES


class CRUDWindow(ctk.CTkToplevel):
    """Ventana base para operaciones CRUD con toda la funcionalidad común."""
    
    table_columns: List[Tuple[str, str, int]] = []
    form_fields: List[Dict[str, Any]] = []
    entity_name: str = "registro"
    
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.title(f"Gestión de {self.entity_name.title()}")
        self.geometry(f"{DIMENSIONES['ventana_secundaria']['ancho']}x{DIMENSIONES['ventana_secundaria']['alto']}")
        self.configure(fg_color=COLORES['fondo_principal'])
        self.resizable(True, True)
        
        self.selected_id: Optional[int] = None
        self.updating: bool = False
        self.search_term: str = ""
        
        self._setup_ui()
        self._load_data()
        self._center_window()
        self.grab_set()
    
    def _setup_ui(self):
        self._create_search_bar()
        self._create_form()
        self._create_table()
        self._create_action_buttons()
    
    def _center_window(self):
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        win_w = self.winfo_width()
        win_h = self.winfo_height()
        x = (screen_w - win_w) // 2
        y = (screen_h - win_h) // 2
        self.geometry(f"+{x}+{y}")
    
    def _create_search_bar(self):
        self.search_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        self.search_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        container = ctk.CTkFrame(self.search_frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=12)
        
        ctk.CTkLabel(container, text="🔍", font=('Segoe UI Emoji', 18)).pack(side="left", padx=(0, 10))
        
        self.search_entry = ctk.CTkEntry(
            container, placeholder_text=f"Buscar {self.entity_name}...",
            width=350, height=38, corner_radius=8, font=FUENTES['cuerpo']
        )
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self._on_search())
        
        ctk.CTkButton(
            container, text="Buscar", command=self._on_search,
            fg_color=COLORES['acento'], hover_color=COLORES['acento_hover'],
            width=100, height=38, font=FUENTES['boton']
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            container, text="Limpiar", command=self._on_clear_search,
            fg_color=COLORES['fondo_widget'], hover_color=COLORES['fondo_hover'],
            width=100, height=38, font=FUENTES['boton']
        ).pack(side="left", padx=5)
        
        self.search_label = ctk.CTkLabel(container, text="", font=FUENTES['pequeno'], text_color=COLORES['texto_secundario'])
        self.search_label.pack(side="right", padx=10)
    
    def _create_form(self):
        self.form_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        self.form_frame.pack(fill="x", padx=20, pady=(10, 5))
        
        ctk.CTkLabel(
            self.form_frame, text=f"📝 Datos del {self.entity_name.title()}",
            font=FUENTES['encabezado'], text_color=COLORES['acento']
        ).pack(anchor="w", padx=15, pady=(10, 3))
        
        self.form_fields_widgets: Dict[str, Any] = {}
        fields_container = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        fields_container.pack(fill="x", padx=15, pady=5)
        
        row, col = 0, 0
        for field in self.form_fields:
            if field.get('type') == 'separator':
                row += 1
                col = 0
                continue
            
            lbl = ctk.CTkLabel(
                fields_container, text=field.get('label', ''),
                font=FUENTES['cuerpo'], text_color=COLORES['texto_principal']
            )
            lbl.grid(row=row, column=col, sticky="w", padx=3, pady=(5, 2))
            
            widget = self._create_form_widget(fields_container, field)
            widget.grid(row=row+1, column=col, padx=3, pady=(0, 5), sticky="ew")
            self.form_fields_widgets[field['name']] = widget
            
            col += 1
            if col >= 4:
                col = 0
                row += 2
    
    def _create_form_widget(self, parent, field: Dict) -> Any:
        opts = {
            'height': field.get('height', 35),
            'corner_radius': 6,
            'font': FUENTES['cuerpo']
        }
        
        ftype = field.get('type', 'entry')
        
        if ftype == 'entry':
            return ctk.CTkEntry(parent, placeholder_text=field.get('label', ''), width=field.get('width', 150), **opts)
        elif ftype == 'text':
            widget = ctk.CTkEntry(parent, width=field.get('width', 300), **opts)
            return widget
        elif ftype == 'combobox':
            widget = ctk.CTkComboBox(
                parent, width=field.get('width', 150),
                values=field.get('values', []),
                **opts
            )
            widget.set(field.get('default', ''))
            return widget
        
        return ctk.CTkEntry(parent, width=field.get('width', 150), **opts)
    
    def _create_table(self):
        self.table_frame = ctk.CTkFrame(self, fg_color=COLORES['fondo_secundario'], corner_radius=10)
        self.table_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            self.table_frame, text=f"📋 {self.entity_name.title()}s Registrados",
            font=FUENTES['encabezado'], text_color=COLORES['acento']
        ).pack(anchor="w", padx=15, pady=(15, 5))
        
        ctk.CTkFrame(self.table_frame, height=2, fg_color=COLORES['acento']).pack(fill="x", padx=15, pady=(0, 10))
        
        table_container = ctk.CTkFrame(self.table_frame, fg_color="transparent")
        table_container.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        scroll_y = ctk.CTkScrollableFrame(table_container, orientation="vertical", fg_color="transparent", height=180)
        scroll_y.pack(fill="both", expand=True)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", background=COLORES['tabla_fila'], foreground=COLORES['texto_principal'],
                        fieldbackground=COLORES['tabla_fila'], rowheight=28, font=FUENTES['cuerpo'])
        style.configure("Treeview.Heading", background=COLORES['tabla_encabezado'], foreground=COLORES['texto_principal'],
                        font=FUENTES['encabezado'], rowheight=32)
        style.map("Treeview", background=[('selected', COLORES['tabla_seleccion'])])
        
        self.table = ttk.Treeview(scroll_y, columns=[c[0] for c in self.table_columns], show='headings', height=5)
        
        for col_id, col_name, col_width in self.table_columns:
            self.table.heading(col_id, text=col_name, anchor='w')
            self.table.column(col_id, width=col_width, anchor='center' if col_id == 'id' else 'w')
        
        self.table.pack(fill="both", expand=True)
        self.table.bind('<<TreeviewSelect>>', lambda e: self._on_select())
        self.table.bind('<Double-1>', lambda e: self._on_select())
    
    def _create_action_buttons(self):
        ctk.CTkFrame(self, height=3, fg_color=COLORES['acento']).pack(fill="x", padx=20, pady=(5, 0))
        
        btns_frame = ctk.CTkFrame(self, fg_color="transparent")
        btns_frame.pack(fill="x", padx=20, pady=15)
        
        buttons_config = self._get_buttons_config()
        for btn in buttons_config:
            ctk.CTkButton(
                btns_frame, text=btn['text'], command=btn['command'],
                fg_color=btn.get('fg', COLORES['acento']),
                hover_color=btn.get('hover', COLORES['acento_hover']),
                corner_radius=10, width=140, height=45, font=FUENTES['boton']
            ).pack(side="left" if btn.get('side', 'left') != 'right' else "right", padx=5)
    
    def _get_buttons_config(self) -> List[Dict]:
        return [
            {'text': '🆕 Nuevo', 'command': self._on_clear_form, 'fg': COLORES['exito'], 'hover': '#00b894'},
            {'text': '💾 Guardar', 'command': self._on_save},
            {'text': '🗑️ Eliminar', 'command': self._on_delete, 'fg': COLORES['error'], 'hover': '#ff6b6b'},
            {'text': '✖ Cerrar', 'command': self.destroy, 'side': 'right'},
        ]
    
    def _get_form_data(self) -> Dict:
        data = {}
        for name, widget in self.form_fields_widgets.items():
            value = widget.get() if hasattr(widget, 'get') else widget.get("1.0", "end-1c").strip()
            data[name] = value.strip() if isinstance(value, str) else value
        return data
    
    def _set_form_data(self, data: Dict):
        for name, value in data.items():
            if name in self.form_fields_widgets:
                widget = self.form_fields_widgets[name]
                if hasattr(widget, 'delete') and hasattr(widget, 'insert'):
                    widget.delete(0, 'end')
                    widget.insert(0, str(value) if value else '')
                elif hasattr(widget, 'set'):
                    widget.set(value if value else '')
    
    def _on_clear_form(self):
        for widget in self.form_fields_widgets.values():
            if hasattr(widget, 'delete') and hasattr(widget, 'insert'):
                widget.delete(0, 'end')
            elif hasattr(widget, 'set'):
                widget.set('')
        self.selected_id = None
        self.updating = False
        for item in self.table.selection():
            self.table.selection_remove(item)
    
    def _on_save(self):
        data = self._get_form_data()
        success, message = self.controller.create(data) if not self.updating else self.controller.update(self.selected_id, data)
        
        if success:
            messagebox.showinfo("Éxito", message)
            self._on_clear_form()
            self._load_data()
        else:
            messagebox.showwarning("Error", message)
    
    def _on_delete(self):
        if not self.selected_id:
            messagebox.showwarning("Sin selección", f"Seleccione un {self.entity_name} para eliminar")
            return
        
        if not messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar este {self.entity_name}?"):
            return
        
        success, message = self.controller.delete(self.selected_id)
        if success:
            messagebox.showinfo("Éxito", message)
            self._on_clear_form()
            self._load_data()
        else:
            messagebox.showerror("Error", message)
    
    def _on_select(self):
        selection = self.table.selection()
        if not selection:
            return
        item = self.table.item(selection[0])
        values = item['values']
        if values:
            self.selected_id = values[0]
            self.updating = True
            self._fill_form_from_table(values)
    
    def _fill_form_from_table(self, values: List):
        pass
    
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
        total = len(data)
        
        if self.search_term:
            self.search_label.configure(text=f"📊 {total} resultado(s)")
        else:
            self.search_label.configure(text=f"📊 {total} {self.entity_name}(s)")
        
        for i, row in enumerate(data):
            values = self._format_row_for_table(row)
            self.table.insert('', 'end', values=values, tags=('par' if i % 2 == 0 else 'impar',))
    
    def _format_row_for_table(self, row: Dict) -> List:
        return [row.get(col[0], '') for col in self.table_columns]
