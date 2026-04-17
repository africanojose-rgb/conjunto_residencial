# -*- coding: utf-8 -*-
"""
Módulo de base de datos.
Provee acceso centralizado a datos con queries parametrizadas.
"""

from .connection import DatabaseConnection, DB_PATH
from .repositories import (
    UnidadRepository,
    PropietarioRepository,
    ResidenteRepository,
    ContratistaRepository,
    ParqueaderoRepository,
    get_unidad_info,
    check_entity_usage,
)

from database_legacy import Database

__all__ = [
    'DatabaseConnection',
    'DB_PATH',
    'UnidadRepository',
    'PropietarioRepository',
    'ResidenteRepository',
    'ContratistaRepository',
    'ParqueaderoRepository',
    'get_unidad_info',
    'check_entity_usage',
    'Database',
]
