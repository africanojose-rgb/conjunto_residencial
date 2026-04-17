# -*- coding: utf-8 -*-
"""
Servicios del dominio.
Contienen la lógica de negocio y usan repositorios.
"""

from database.repositories import (
    UnidadRepository,
    PropietarioRepository,
    ResidenteRepository,
    ContratistaRepository,
    ParqueaderoRepository,
    check_entity_usage,
    get_unidad_info,
)
from models.entities import (
    Unidad,
    Propietario,
    Residente,
    Contratista,
    Parqueadero,
)
from models.validators import Validator
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime


class UnidadService:
    def __init__(self):
        self.repo = UnidadRepository()

    def get_all(self) -> List[Dict]:
        return self.repo.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.repo.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str, int]:
        unidad = Unidad.from_dict(data)
        
        result = Validator.required(unidad.torre, "Torre")
        if not result.valid:
            return False, result.message, 0
        result = Validator.required(unidad.apartamento, "Apartamento")
        if not result.valid:
            return False, result.message, 0
        if unidad.piso:
            result = Validator.number(unidad.piso, "Piso", 1, 100)
            if not result.valid:
                return False, result.message, 0

        try:
            unidad_dict = unidad.to_dict()
            if 'id' in unidad_dict:
                del unidad_dict['id']
            id = self.repo.create(unidad_dict)
            return True, "Unidad creada exitosamente", id
        except Exception as e:
            return False, f"Error al crear: {str(e)}", 0

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        unidad = Unidad.from_dict(data)
        
        result = Validator.required(unidad.torre, "Torre")
        if not result.valid:
            return False, result.message
        result = Validator.required(unidad.apartamento, "Apartamento")
        if not result.valid:
            return False, result.message

        try:
            self.repo.update(id, unidad.to_dict())
            return True, "Unidad actualizada exitosamente"
        except Exception as e:
            return False, f"Error al actualizar: {str(e)}"

    def delete(self, id: int) -> Tuple[bool, str]:
        in_use, tables = check_entity_usage('unidades', id)
        if in_use:
            return False, f"No se puede eliminar. Está en uso en: {', '.join(tables)}"
        
        try:
            self.repo.delete(id)
            return True, "Unidad eliminada exitosamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"

    def search(self, term: str) -> List[Dict]:
        return self.repo.search(term, ['torre', 'apartamento'])

    def get_for_combobox(self) -> List[str]:
        return self.repo.get_for_combobox()

    def get_id_by_torre_apartamento(self, torre: str, apartamento: str) -> Optional[int]:
        return self.repo.get_id_by_torre_apartamento(torre, apartamento)


class PropietarioService:
    def __init__(self):
        self.repo = PropietarioRepository()

    def get_all(self) -> List[Dict]:
        return self.repo.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.repo.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str, int]:
        prop = Propietario.from_dict(data)
        
        result = Validator.required(prop.nombre, "Nombre")
        if not result.valid:
            return False, result.message, 0
        result = Validator.cedula(prop.cedula)
        if not result.valid:
            return False, result.message, 0
        if prop.email:
            result = Validator.email(prop.email)
            if not result.valid:
                return False, result.message, 0
        if prop.telefono:
            result = Validator.phone(prop.telefono)
            if not result.valid:
                return False, result.message, 0

        try:
            prop_dict = prop.to_dict()
            if 'id' in prop_dict:
                del prop_dict['id']
            id = self.repo.create(prop_dict)
            return True, "Propietario creado exitosamente", id
        except Exception as e:
            return False, f"Error al crear: {str(e)}", 0

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        prop = Propietario.from_dict(data)
        
        result = Validator.required(prop.nombre, "Nombre")
        if not result.valid:
            return False, result.message
        result = Validator.cedula(prop.cedula)
        if not result.valid:
            return False, result.message

        try:
            self.repo.update(id, prop.to_dict())
            return True, "Propietario actualizado exitosamente"
        except Exception as e:
            return False, f"Error al actualizar: {str(e)}"

    def delete(self, id: int) -> Tuple[bool, str]:
        try:
            self.repo.delete(id)
            return True, "Propietario eliminado exitosamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"

    def search(self, term: str) -> List[Dict]:
        return self.repo.search(term, ['nombre', 'cedula', 'telefono'])


class ResidenteService:
    def __init__(self):
        self.repo = ResidenteRepository()

    def get_all(self) -> List[Dict]:
        return self.repo.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.repo.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str, int]:
        res = Residente.from_dict(data)
        
        result = Validator.required(res.nombre, "Nombre")
        if not result.valid:
            return False, result.message, 0
        result = Validator.cedula(res.cedula)
        if not result.valid:
            return False, result.message, 0
        result = Validator.required(res.tipo, "Tipo")
        if not result.valid:
            return False, result.message, 0
        if res.telefono:
            result = Validator.phone(res.telefono)
            if not result.valid:
                return False, result.message, 0

        try:
            res_dict = res.to_dict()
            if 'id' in res_dict:
                del res_dict['id']
            id = self.repo.create(res_dict)
            return True, "Residente creado exitosamente", id
        except Exception as e:
            return False, f"Error al crear: {str(e)}", 0

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        res = Residente.from_dict(data)
        
        result = Validator.required(res.nombre, "Nombre")
        if not result.valid:
            return False, result.message
        result = Validator.cedula(res.cedula)
        if not result.valid:
            return False, result.message

        try:
            self.repo.update(id, res.to_dict())
            return True, "Residente actualizado exitosamente"
        except Exception as e:
            return False, f"Error al actualizar: {str(e)}"

    def delete(self, id: int) -> Tuple[bool, str]:
        try:
            self.repo.delete(id)
            return True, "Residente eliminado exitosamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"

    def search(self, term: str) -> List[Dict]:
        return self.repo.search(term, ['nombre', 'cedula', 'telefono'])


class ContratistaService:
    def __init__(self):
        self.repo = ContratistaRepository()

    def get_all(self) -> List[Dict]:
        return self.repo.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.repo.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str, int]:
        cont = Contratista.from_dict(data)
        
        result = Validator.required(cont.nombre, "Nombre")
        if not result.valid:
            return False, result.message, 0
        if cont.cedula:
            result = Validator.cedula(cont.cedula)
            if not result.valid:
                return False, result.message, 0
        if cont.telefono:
            result = Validator.phone(cont.telefono)
            if not result.valid:
                return False, result.message, 0

        if cont.fecha_fin:
            cont.estado_contrato = self._calculate_status(cont.fecha_fin)

        try:
            cont_dict = cont.to_dict()
            if 'id' in cont_dict:
                del cont_dict['id']
            id = self.repo.create(cont_dict)
            return True, "Contratista creado exitosamente", id
        except Exception as e:
            return False, f"Error al crear: {str(e)}", 0

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        cont = Contratista.from_dict(data)
        
        result = Validator.required(cont.nombre, "Nombre")
        if not result.valid:
            return False, result.message

        if cont.fecha_fin:
            cont.estado_contrato = self._calculate_status(cont.fecha_fin)

        try:
            self.repo.update(id, cont.to_dict())
            return True, "Contratista actualizado exitosamente"
        except Exception as e:
            return False, f"Error al actualizar: {str(e)}"

    def delete(self, id: int) -> Tuple[bool, str]:
        try:
            self.repo.delete(id)
            return True, "Contratista eliminado exitosamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"

    def search(self, term: str) -> List[Dict]:
        return self.repo.search(term, ['nombre', 'cedula', 'empresa', 'especialidad'])

    def get_expiring(self) -> List[Dict]:
        return self.repo.get_expiring()

    def get_expiring_with_alerts(self, days: int = 30) -> List[Dict]:
        contratistas = self.repo.get_expiring()
        alerts = []
        today = datetime.now()
        
        for c in contratistas:
            if c.get('fecha_fin'):
                try:
                    fin = datetime.strptime(c['fecha_fin'], "%Y-%m-%d")
                    dias = (fin - today).days
                    if dias <= days:
                        c['dias_restantes'] = dias
                        alerts.append(c)
                except ValueError:
                    pass
        
        return alerts

    def _calculate_status(self, fecha_fin: str) -> str:
        if not fecha_fin:
            return 'activo'
        try:
            fin = datetime.strptime(fecha_fin, "%Y-%m-%d")
            hoy = datetime.now()
            return 'activo' if fin >= hoy else 'vencido'
        except ValueError:
            return 'activo'


class ParqueaderoService:
    def __init__(self):
        self.repo = ParqueaderoRepository()

    def get_all(self) -> List[Dict]:
        return self.repo.get_all()

    def get_by_id(self, id: int) -> Optional[Dict]:
        return self.repo.get_by_id(id)

    def create(self, data: Dict) -> Tuple[bool, str, int]:
        park = Parqueadero.from_dict(data)
        
        result = Validator.required(park.numero, "Número")
        if not result.valid:
            return False, result.message, 0
        if park.placa:
            result = Validator.placa(park.placa)
            if not result.valid:
                return False, result.message, 0

        try:
            park_dict = park.to_dict()
            if 'id' in park_dict:
                del park_dict['id']
            id = self.repo.create(park_dict)
            return True, "Parqueadero creado exitosamente", id
        except Exception as e:
            return False, f"Error al crear: {str(e)}", 0

    def update(self, id: int, data: Dict) -> Tuple[bool, str]:
        park = Parqueadero.from_dict(data)
        
        result = Validator.required(park.numero, "Número")
        if not result.valid:
            return False, result.message

        try:
            self.repo.update(id, park.to_dict())
            return True, "Parqueadero actualizado exitosamente"
        except Exception as e:
            return False, f"Error al actualizar: {str(e)}"

    def delete(self, id: int) -> Tuple[bool, str]:
        try:
            self.repo.delete(id)
            return True, "Parqueadero eliminado exitosamente"
        except Exception as e:
            return False, f"Error al eliminar: {str(e)}"

    def search(self, term: str) -> List[Dict]:
        return self.repo.search(term, ['numero', 'placa', 'marca'])
