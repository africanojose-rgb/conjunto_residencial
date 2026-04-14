# -*- coding: utf-8 -*-
"""
Entidades del dominio.
Data classes que representan los modelos de datos.
"""

from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime


@dataclass
class Unidad:
    torre: str = ""
    apartamento: str = ""
    piso: Optional[int] = None
    tipo: str = "residencial"
    estado: str = "disponible"
    id: Optional[int] = None
    fecha_creacion: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'torre': self.torre.strip().upper(),
            'apartamento': self.apartamento.strip(),
            'piso': int(self.piso) if self.piso else None,
            'tipo': self.tipo,
            'estado': self.estado,
        }
        if self.id:
            data['id'] = self.id
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Unidad':
        return cls(
            id=data.get('id'),
            torre=data.get('torre', ''),
            apartamento=data.get('apartamento', ''),
            piso=data.get('piso'),
            tipo=data.get('tipo', 'residencial'),
            estado=data.get('estado', 'disponible'),
            fecha_creacion=data.get('fecha_creacion'),
        )


@dataclass
class Propietario:
    nombre: str = ""
    cedula: str = ""
    telefono: str = ""
    email: str = ""
    unidad_id: Optional[int] = None
    id: Optional[int] = None
    fecha_registro: Optional[str] = None
    unidad_nombre: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip(),
            'telefono': self.telefono.strip() if self.telefono else None,
            'email': self.email.strip() if self.email else None,
            'unidad_id': self.unidad_id,
        }
        if self.id:
            data['id'] = self.id
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Propietario':
        return cls(
            id=data.get('id'),
            nombre=data.get('nombre', ''),
            cedula=data.get('cedula', ''),
            telefono=data.get('telefono', ''),
            email=data.get('email', ''),
            unidad_id=data.get('unidad_id'),
            fecha_registro=data.get('fecha_registro'),
            unidad_nombre=data.get('unidad_nombre'),
        )


@dataclass
class Residente:
    nombre: str = ""
    cedula: str = ""
    telefono: str = ""
    tipo: str = ""
    unidad_id: Optional[int] = None
    id: Optional[int] = None
    fecha_registro: Optional[str] = None
    unidad_nombre: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip(),
            'telefono': self.telefono.strip() if self.telefono else None,
            'tipo': self.tipo,
            'unidad_id': self.unidad_id,
        }
        if self.id:
            data['id'] = self.id
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Residente':
        return cls(
            id=data.get('id'),
            nombre=data.get('nombre', ''),
            cedula=data.get('cedula', ''),
            telefono=data.get('telefono', ''),
            tipo=data.get('tipo', ''),
            unidad_id=data.get('unidad_id'),
            fecha_registro=data.get('fecha_registro'),
            unidad_nombre=data.get('unidad_nombre'),
        )


@dataclass
class Contratista:
    nombre: str = ""
    cedula: str = ""
    empresa: str = ""
    telefono: str = ""
    especialidad: str = ""
    unidad_id: Optional[int] = None
    fecha_inicio: Optional[str] = None
    fecha_fin: Optional[str] = None
    fecha_contrato: Optional[str] = None
    observaciones: str = ""
    estado_contrato: str = "activo"
    id: Optional[int] = None
    fecha_registro: Optional[str] = None
    unidad_nombre: Optional[str] = None
    torre: Optional[str] = None
    apartamento: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip() if self.cedula else None,
            'empresa': self.empresa.strip().upper() if self.empresa else None,
            'telefono': self.telefono.strip() if self.telefono else None,
            'especialidad': self.especialidad.strip().upper() if self.especialidad else None,
            'unidad_id': self.unidad_id,
            'fecha_inicio': self.fecha_inicio,
            'fecha_fin': self.fecha_fin,
            'fecha_contrato': self.fecha_contrato,
            'observaciones': self.observaciones.strip() if self.observaciones else None,
            'estado_contrato': self.estado_contrato,
        }
        if self.id:
            data['id'] = self.id
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Contratista':
        return cls(
            id=data.get('id'),
            nombre=data.get('nombre', ''),
            cedula=data.get('cedula', ''),
            empresa=data.get('empresa', ''),
            telefono=data.get('telefono', ''),
            especialidad=data.get('especialidad', ''),
            unidad_id=data.get('unidad_id'),
            fecha_inicio=data.get('fecha_inicio'),
            fecha_fin=data.get('fecha_fin'),
            fecha_contrato=data.get('fecha_contrato'),
            observaciones=data.get('observaciones', ''),
            estado_contrato=data.get('estado_contrato', 'activo'),
            fecha_registro=data.get('fecha_registro'),
            unidad_nombre=data.get('unidad_nombre'),
            torre=data.get('torre'),
            apartamento=data.get('apartamento'),
        )

    def get_dias_restantes(self) -> Optional[int]:
        if not self.fecha_fin:
            return None
        try:
            from datetime import datetime
            fin = datetime.strptime(self.fecha_fin, "%Y-%m-%d")
            hoy = datetime.now()
            return (fin - hoy).days
        except (ValueError, TypeError):
            return None


@dataclass
class Parqueadero:
    numero: str = ""
    tipo: str = "cubierto"
    estado: str = "disponible"
    unidad_id: Optional[int] = None
    placa: str = ""
    marca: str = ""
    color: str = ""
    id: Optional[int] = None
    fecha_asignacion: Optional[str] = None
    fecha_registro: Optional[str] = None
    unidad_nombre: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'numero': self.numero.strip().upper(),
            'tipo': self.tipo,
            'estado': self.estado,
            'unidad_id': self.unidad_id,
            'placa': self.placa.strip().upper() if self.placa else None,
            'marca': self.marca.strip().upper() if self.marca else None,
            'color': self.color.strip().upper() if self.color else None,
        }
        
        if self.estado == 'ocupado' and self.unidad_id:
            data['fecha_asignacion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        elif self.estado == 'disponible':
            data['fecha_asignacion'] = None
            data['unidad_id'] = None
            data['placa'] = None
            data['marca'] = None
            data['color'] = None
        
        if self.id:
            data['id'] = self.id
        return data

    @classmethod
    def from_dict(cls, data: Dict) -> 'Parqueadero':
        return cls(
            id=data.get('id'),
            numero=data.get('numero', ''),
            tipo=data.get('tipo', 'cubierto'),
            estado=data.get('estado', 'disponible'),
            unidad_id=data.get('unidad_id'),
            placa=data.get('placa', ''),
            marca=data.get('marca', ''),
            color=data.get('color', ''),
            fecha_asignacion=data.get('fecha_asignacion'),
            fecha_registro=data.get('fecha_registro'),
            unidad_nombre=data.get('unidad_nombre'),
        )
