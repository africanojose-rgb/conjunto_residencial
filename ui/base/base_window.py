# -*- coding: utf-8 -*-
"""
BaseWindow - Clase base para todas las ventanas.
Contiene métodos comunes y configuración.
"""

import customtkinter as ctk
from typing import Optional, Callable
from config import VENTANA_ANCHO, VENTANA_ALTO, COLOR_FUENTE, COLOR_BORDE


class BaseWindow(ctk.CTkToplevel):
    def __init__(self, title: str = "Ventana", width: int = None, height: int = None):
        super().__init__()
        
        self.title(title)
        w = width or VENTANA_ANCHO
        h = height or VENTANA_ALTO
        self.geometry(f"{w}x{h}")
        self.resizable(False, False)
        
        self.centrar_ventana(w, h)
        self.configure(fg_color="#1a1a2e")
        
        self.result = None
        self.grab_set()
        
    def centrar_ventana(self, width: int, height: int):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        self.geometry(f"{width}x{height}+{x}+{y}")
    
    def show_error(self, message: str):
        from tkinter import messagebox
        messagebox.showerror("Error", message)
    
    def show_info(self, message: str):
        from tkinter import messagebox
        messagebox.showinfo("Información", message)
    
    def show_warning(self, message: str):
        from tkinter import messagebox
        messagebox.showwarning("Advertencia", message)
    
    def confirm(self, message: str) -> bool:
        from tkinter import messagebox
        return messagebox.askyesno("Confirmar", message)
