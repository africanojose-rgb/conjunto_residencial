# -*- coding: utf-8 -*-
"""
Validadores para datos de entrada.
"""

import re
from dataclasses import dataclass
from typing import Tuple


@dataclass
class ValidationResult:
    valid: bool
    message: str


class Validator:
    @staticmethod
    def required(value, field_name: str = "Campo") -> ValidationResult:
        if not value or str(value).strip() == "":
            return ValidationResult(False, f"{field_name} no puede estar vacío")
        return ValidationResult(True, "")

    @staticmethod
    def cedula(cedula: str) -> ValidationResult:
        if not cedula:
            return ValidationResult(False, "La cédula es obligatoria")
        cedula = str(cedula).strip()
        if not re.match(r'^\d{6,12}$', cedula):
            return ValidationResult(False, "La cédula debe tener entre 6 y 12 dígitos")
        return ValidationResult(True, "")

    @staticmethod
    def email(email: str) -> ValidationResult:
        if not email or email.strip() == "":
            return ValidationResult(True, "")
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, email):
            return ValidationResult(False, "Formato de email inválido")
        return ValidationResult(True, "")

    @staticmethod
    def phone(telefono: str) -> ValidationResult:
        if not telefono or telefono.strip() == "":
            return ValidationResult(True, "")
        telefono = str(telefono).replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        if not re.match(r'^\+?\d{7,15}$', telefono):
            return ValidationResult(False, "Formato de teléfono inválido")
        return ValidationResult(True, "")

    @staticmethod
    def number(value, field_name: str = "Número", min_val: int = 1, max_val: int = 999) -> ValidationResult:
        try:
            num = int(value)
            if num < min_val or num > max_val:
                return ValidationResult(False, f"{field_name} debe estar entre {min_val} y {max_val}")
            return ValidationResult(True, "")
        except (ValueError, TypeError):
            return ValidationResult(False, f"{field_name} debe ser un número válido")

    @staticmethod
    def placa(placa: str) -> ValidationResult:
        if not placa or placa.strip() == "":
            return ValidationResult(True, "")
        placa = placa.upper().replace(" ", "").replace("-", "")
        if not re.match(r'^[A-Z0-9]{5,8}$', placa):
            return ValidationResult(False, "Formato de placa inválido (ej: ABC123)")
        return ValidationResult(True, "")

    @staticmethod
    def fecha(fecha: str) -> ValidationResult:
        if not fecha or fecha.strip() == "":
            return ValidationResult(True, "")
        from datetime import datetime
        try:
            datetime.strptime(fecha, "%Y-%m-%d")
            return ValidationResult(True, "")
        except ValueError:
            return ValidationResult(False, "Formato de fecha inválido (use YYYY-MM-DD)")
