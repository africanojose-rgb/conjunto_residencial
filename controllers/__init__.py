# -*- coding: utf-8 -*-
"""
Controllers - Intermediarios entre UI y Services.
Traducen entre el formato de la UI y los servicios.
"""

from services import (
    UnidadService,
    PropietarioService,
    ResidenteService,
    ContratistaService,
    ParqueaderoService,
)
from database.repositories import UnidadRepository
from typing import List, Dict, Optional, Tuple


class UnidadController:
    def __init__(self):
        self.service = UnidadService()

    def get_all(self) -> List[Dict]:
        return self.service.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.service.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str]:
        success, message, _ = self.service.create(data)
        return success, message

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        return self.service.update(id, data)

    def delete(self, id: int) -> Tuple[bool, str]:
        return self.service.delete(id)

    def search(self, term: str) -> List[Dict]:
        if not term or not term.strip():
            return self.get_all()
        return self.service.search(term)

    def get_for_combobox(self) -> List[str]:
        return self.service.get_for_combobox()

    def get_id_by_torre_apartamento(self, torre: str, apartamento: str) -> Optional[int]:
        return self.service.get_id_by_torre_apartamento(torre, apartamento)


class PropietarioController:
    def __init__(self):
        self.service = PropietarioService()
        self.unidad_repo = UnidadRepository()

    def get_all(self) -> List[Dict]:
        return self.service.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.service.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                unidad_id = self.service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        if 'unidad_id' not in data or not data['unidad_id']:
            data['unidad_id'] = None
        
        success, message, _ = self.service.create(data)
        return success, message

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                unidad_id = self.service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        return self.service.update(id, data)

    def delete(self, id: int) -> Tuple[bool, str]:
        return self.service.delete(id)

    def search(self, term: str) -> List[Dict]:
        if not term or not term.strip():
            return self.get_all()
        return self.service.search(term)


class ResidenteController:
    def __init__(self):
        self.service = ResidenteService()

    def get_all(self) -> List[Dict]:
        return self.service.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.service.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        if 'unidad_id' not in data or not data['unidad_id']:
            data['unidad_id'] = None
        
        success, message, _ = self.service.create(data)
        return success, message

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        return self.service.update(id, data)

    def delete(self, id: int) -> Tuple[bool, str]:
        return self.service.delete(id)

    def search(self, term: str) -> List[Dict]:
        if not term or not term.strip():
            return self.get_all()
        return self.service.search(term)


class ContratistaController:
    def __init__(self):
        self.service = ContratistaService()

    def get_all(self) -> List[Dict]:
        return self.service.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.service.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        if 'unidad_id' not in data or not data['unidad_id']:
            data['unidad_id'] = None
        
        success, message, _ = self.service.create(data)
        return success, message

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        return self.service.update(id, data)

    def delete(self, id: int) -> Tuple[bool, str]:
        return self.service.delete(id)

    def search(self, term: str) -> List[Dict]:
        if not term or not term.strip():
            return self.get_all()
        return self.service.search(term)

    def get_expiring_contracts(self, days: int = 30) -> List[Dict]:
        return self.service.get_expiring_with_alerts(days)


class ParqueaderoController:
    def __init__(self):
        self.service = ParqueaderoService()

    def get_all(self) -> List[Dict]:
        return self.service.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.service.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        if 'unidad_id' not in data or not data['unidad_id']:
            data['unidad_id'] = None
        
        success, message, _ = self.service.create(data)
        return success, message

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        if 'unidad_nombre' in data and data['unidad_nombre']:
            parts = data['unidad_nombre'].split('-')
            if len(parts) == 2:
                from services import UnidadService
                unidad_service = UnidadService()
                unidad_id = unidad_service.get_id_by_torre_apartamento(parts[0], parts[1])
                if unidad_id:
                    data['unidad_id'] = unidad_id
        return self.service.update(id, data)

    def delete(self, id: int) -> Tuple[bool, str]:
        return self.service.delete(id)

    def search(self, term: str) -> List[Dict]:
        if not term or not term.strip():
            return self.get_all()
        return self.service.search(term)
