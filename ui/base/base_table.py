# -*- coding: utf-8 -*-
"""
BaseTable - Componente de tabla reutilizable.
"""

import customtkinter as ctk
from typing import List, Callable, Optional, Dict, Any


class BaseTable(ctk.CTkFrame):
    def __init__(
        self,
        parent,
        columns: List[tuple],
        height: int = 300,
        on_select: Optional[Callable] = None,
        on_double_click: Optional[Callable] = None,
    ):
        super().__init__(parent, fg_color="transparent")
        
        self.columns = columns
        self.on_select = on_select
        self.on_double_click = on_double_click
        self.selected_id = None
        
        self._setup_ui(columns, height)
    
    def _setup_ui(self, columns: List[tuple], height: int):
        scrollbar_y = ctk.CTkScrollbar(self, orientation="vertical")
        scrollbar_y.pack(side="right", fill="y", padx=(0, 5), pady=5)
        
        scrollbar_x = ctk.CTkScrollbar(self, orientation="horizontal")
        scrollbar_x.pack(side="bottom", fill="x", padx=5, pady=(0, 5))
        
        self.tree = ctk.CTkTreeview(
            self,
            columns=[col[0] for col in columns],
            show="tree headings",
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set,
            height=height // 20,
        )
        
        scrollbar_y.configure(command=self.tree.yview)
        scrollbar_x.configure(command=self.tree.xview)
        
        self.tree.tag_configure("evenrow", background="#252540")
        self.tree.tag_configure("oddrow", background="#1a1a2e")
        
        for col_id, col_name, col_width in columns:
            self.tree.heading(col_id, text=col_name, anchor="w")
            self.tree.column(col_id, width=col_width, minwidth=50, anchor="w")
        
        self.tree.pack(fill="both", expand=True, padx=5, pady=5)
        
        if self.on_select:
            self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        if self.on_double_click:
            self.tree.bind("<Double-Button-1>", self._handle_double_click)
    
    def _handle_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            values = item['values']
            if values and self.columns:
                first_col = self.columns[0][0]
                self.selected_id = values[0]
                if self.on_select:
                    self.on_select(values, self.selected_id)
    
    def _handle_double_click(self, event):
        if self.on_double_click:
            self.on_double_click()
    
    def load_data(self, data: List[Dict], id_key: str = "id"):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for i, row in enumerate(data):
            values = []
            for col_id, _, _ in self.columns:
                value = row.get(col_id, "")
                if value is None:
                    value = ""
                values.append(value)
            
            tag = "evenrow" if i % 2 == 0 else "oddrow"
            self.tree.insert("", "end", values=values, tags=(tag,))
    
    def clear(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.selected_id = None
    
    def get_selected_id(self):
        return self.selected_id
    
    def get_selected_values(self):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            return item['values']
        return None
