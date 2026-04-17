# -*- coding: utf-8 -*-
"""
Módulo de modelos del dominio.
"""

from .entities import (
    Unidad,
    Propietario,
    Residente,
    Contratista,
    Parqueadero,
)
from .validators import Validator, ValidationResult

__all__ = [
    'Unidad',
    'Propietario',
    'Residente',
    'Contratista',
    'Parqueadero',
    'Validator',
    'ValidationResult',
]
