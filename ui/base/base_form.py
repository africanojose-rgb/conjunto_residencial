# -*- coding: utf-8 -*-
"""
BaseForm - Componentes de formulario reutilizables.
"""

import customtkinter as ctk
from typing import List, Optional, Callable


class FormField:
    def __init__(
        self,
        name: str,
        label: str,
        widget_type: str = "entry",
        options: dict = None,
        row: int = 0,
        column: int = 0,
        span: int = 1,
    ):
        self.name = name
        self.label = label
        self.widget_type = widget_type
        self.options = options or {}
        self.row = row
        self.column = column
        self.span = span
        self.widget = None
        self.label_widget = None


class BaseForm(ctk.CTkFrame):
    def __init__(self, parent, fields: List[FormField]):
        super().__init__(parent, fg_color="transparent")
        
        self.fields = {f.name: f for f in fields}
        self._setup_fields(fields)
    
    def _setup_fields(self, fields: List[FormField]):
        for field in fields:
            label = ctk.CTkLabel(
                self,
                text=field.label,
                font=("Arial", 12, "bold"),
                text_color="#e0e0e0"
            )
            label.grid(row=field.row, column=field.column, sticky="w", padx=5, pady=(10, 2))
            
            if field.widget_type == "entry":
                widget = ctk.CTkEntry(
                    self,
                    font=("Arial", 12),
                    fg_color="#252540",
                    border_color="#404060",
                    text_color="#ffffff",
                    **(field.options.get("widget_options", {}))
                )
            elif field.widget_type == "combobox":
                widget = ctk.CTkComboBox(
                    self,
                    font=("Arial", 12),
                    fg_color="#252540",
                    border_color="#404060",
                    text_color="#ffffff",
                    button_color="#404060",
                    dropdown_fg_color="#252540",
                    **(field.options.get("widget_options", {}))
                )
            elif field.widget_type == "text":
                widget = ctk.CTkTextbox(
                    self,
                    font=("Arial", 12),
                    fg_color="#252540",
                    border_color="#404060",
                    text_color="#ffffff",
                    height=80,
                    **(field.options.get("widget_options", {}))
                )
            else:
                widget = ctk.CTkEntry(self)
            
            widget.grid(
                row=field.row + 1,
                column=field.column,
                columnspan=field.span,
                sticky="ew",
                padx=5,
                pady=(0, 5)
            )
            
            field.label_widget = label
            field.widget = widget
    
    def get_value(self, name: str):
        field = self.fields.get(name)
        if not field:
            return None
        
        if field.widget_type == "text":
            return field.widget.get("1.0", "end-1c").strip()
        elif field.widget_type == "combobox":
            return field.widget.get()
        else:
            return field.widget.get().strip()
    
    def set_value(self, name: str, value: str):
        field = self.fields.get(name)
        if not field:
            return
        
        if field.widget_type == "text":
            field.widget.delete("1.0", "end")
            if value:
                field.widget.insert("1.0", value)
        else:
            field.widget.delete(0, "end")
            if value:
                field.widget.insert(0, value)
    
    def clear(self):
        for field in self.fields.values():
            if field.widget_type == "text":
                field.widget.delete("1.0", "end")
            else:
                field.widget.delete(0, "end")
    
    def get_data(self) -> dict:
        data = {}
        for name, field in self.fields.items():
            data[name] = self.get_value(name)
        return data
    
    def set_data(self, data: dict):
        for name, value in data.items():
            if value is not None:
                self.set_value(name, str(value))


class SearchBar(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        on_search: Callable,
        on_clear: Optional[Callable] = None,
        placeholder: str = "Buscar..."
    ):
        super().__init__(parent, fg_color="transparent")
        
        self.on_search = on_search
        self.on_clear = on_clear
        
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder,
            font=("Arial", 12),
            fg_color="#252540",
            border_color="#404060",
            text_color="#ffffff",
            height=35
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.btn_search = ctk.CTkButton(
            self,
            text="Buscar",
            command=self._handle_search,
            width=80,
            height=35,
            fg_color="#e94560",
            hover_color="#c73e54",
            text_color="#ffffff"
        )
        self.btn_search.pack(side="left", padx=(0, 5))
        
        if self.on_clear:
            self.btn_clear = ctk.CTkButton(
                self,
                text="Limpiar",
                command=self._handle_clear,
                width=80,
                height=35,
                fg_color="#404060",
                hover_color="#505070",
                text_color="#ffffff"
            )
            self.btn_clear.pack(side="left")
    
    def _handle_search(self):
        term = self.entry.get().strip()
        self.on_search(term)
    
    def _handle_clear(self):
        self.entry.delete(0, "end")
        if self.on_clear:
            self.on_clear()
    
    def get_value(self):
        return self.entry.get().strip()


class ActionButtons(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        buttons: List[dict],
        side: str = "left"
    ):
        super().__init__(parent, fg_color="transparent")
        
        self.pack(side="bottom", fill="x", padx=10, pady=10)
        
        for btn_config in buttons:
            btn = ctk.CTkButton(
                self,
                text=btn_config.get("text", ""),
                command=btn_config.get("command", lambda: None),
                width=btn_config.get("width", 100),
                height=35,
                fg_color=btn_config.get("fg_color", "#404060"),
                hover_color=btn_config.get("hover_color", "#505070"),
                text_color=btn_config.get("text_color", "#ffffff"),
            )
            btn.pack(side=side, padx=5)
