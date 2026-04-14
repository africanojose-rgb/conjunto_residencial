# -*- coding: utf-8 -*-
"""
Módulo de modelos y validaciones para el Sistema de Gestión Residencial.
Contiene funciones de validación para los diferentes módulos.
"""

import re
from datetime import datetime


class Validador:
    """Clase para validar datos de entrada."""
    
    @staticmethod
    def validar_no_vacio(valor, nombre_campo="Campo"):
        """Valida que un campo no esté vacío."""
        if not valor or str(valor).strip() == "":
            return False, f"{nombre_campo} no puede estar vacío"
        return True, ""
    
    @staticmethod
    def validar_cedula(cedula):
        """Valida formato de cédula (números, 6-12 dígitos)."""
        if not cedula:
            return False, "La cédula es obligatoria"
        cedula = str(cedula).strip()
        if not re.match(r'^\d{6,12}$', cedula):
            return False, "La cédula debe tener entre 6 y 12 dígitos"
        return True, ""
    
    @staticmethod
    def validar_email(email):
        """Valida formato de email."""
        if not email or email.strip() == "":
            return True, ""
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, email):
            return False, "Formato de email inválido"
        return True, ""
    
    @staticmethod
    def validar_telefono(telefono):
        """Valida formato de teléfono."""
        if not telefono or telefono.strip() == "":
            return True, ""
        telefono = str(telefono).replace(" ", "").replace("-", "").replace("(", "").replace(")", "")
        if not re.match(r'^\+?\d{7,15}$', telefono):
            return False, "Formato de teléfono inválido"
        return True, ""
    
    @staticmethod
    def validar_numero(valor, nombre_campo="Número", minimo=1, maximo=999):
        """Valida que sea un número dentro del rango."""
        try:
            num = int(valor)
            if num < minimo or num > maximo:
                return False, f"{nombre_campo} debe estar entre {minimo} y {maximo}"
            return True, ""
        except (ValueError, TypeError):
            return False, f"{nombre_campo} debe ser un número válido"
    
    @staticmethod
    def validar_placa(placa):
        """Valida formato de placa de vehículo."""
        if not placa or placa.strip() == "":
            return True, ""
        placa = placa.upper().replace(" ", "").replace("-", "")
        if not re.match(r'^[A-Z0-9]{5,8}$', placa):
            return False, "Formato de placa inválido (ej: ABC123)"
        return True, ""


class ModeloUnidad:
    """Modelo de datos para unidades (torres y apartamentos)."""
    
    def __init__(self, torre=None, apartamento=None, piso=None, tipo='residencial', estado='disponible'):
        self.torre = torre
        self.apartamento = apartamento
        self.piso = piso
        self.tipo = tipo
        self.estado = estado
    
    def validar(self):
        """Valida los datos de la unidad."""
        valido, mensaje = Validador.validar_no_vacio(self.torre, "Torre")
        if not valido:
            return False, mensaje
        
        valido, mensaje = Validador.validar_no_vacio(self.apartamento, "Apartamento")
        if not valido:
            return False, mensaje
        
        if self.piso:
            valido, mensaje = Validador.validar_numero(self.piso, "Piso", 1, 100)
            if not valido:
                return False, mensaje
        
        return True, ""
    
    def a_diccionario(self):
        """Convierte a diccionario para la base de datos."""
        return {
            'torre': self.torre.strip().upper(),
            'apartamento': self.apartamento.strip(),
            'piso': int(self.piso) if self.piso else None,
            'tipo': self.tipo,
            'estado': self.estado,
        }


class ModeloPropietario:
    """Modelo de datos para propietarios."""
    
    def __init__(self, nombre=None, cedula=None, telefono=None, email=None, unidad_id=None):
        self.nombre = nombre
        self.cedula = cedula
        self.telefono = telefono
        self.email = email
        self.unidad_id = unidad_id
    
    def validar(self):
        """Valida los datos del propietario."""
        valido, mensaje = Validador.validar_no_vacio(self.nombre, "Nombre")
        if not valido:
            return False, mensaje
        
        valido, mensaje = Validador.validar_cedula(self.cedula)
        if not valido:
            return False, mensaje
        
        if self.email:
            valido, mensaje = Validador.validar_email(self.email)
            if not valido:
                return False, mensaje
        
        if self.telefono:
            valido, mensaje = Validador.validar_telefono(self.telefono)
            if not valido:
                return False, mensaje
        
        return True, ""
    
    def a_diccionario(self):
        """Convierte a diccionario para la base de datos."""
        return {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip(),
            'telefono': self.telefono.strip() if self.telefono else None,
            'email': self.email.strip() if self.email else None,
            'unidad_id': self.unidad_id,
        }


class ModeloResidente:
    """Modelo de datos para residentes."""
    
    def __init__(self, nombre=None, cedula=None, telefono=None, tipo=None, unidad_id=None):
        self.nombre = nombre
        self.cedula = cedula
        self.telefono = telefono
        self.tipo = tipo
        self.unidad_id = unidad_id
    
    def validar(self):
        """Valida los datos del residente."""
        valido, mensaje = Validador.validar_no_vacio(self.nombre, "Nombre")
        if not valido:
            return False, mensaje
        
        valido, mensaje = Validador.validar_cedula(self.cedula)
        if not valido:
            return False, mensaje
        
        valido, mensaje = Validador.validar_no_vacio(self.tipo, "Tipo")
        if not valido:
            return False, mensaje
        
        if self.telefono:
            valido, mensaje = Validador.validar_telefono(self.telefono)
            if not valido:
                return False, mensaje
        
        return True, ""
    
    def a_diccionario(self):
        """Convierte a diccionario para la base de datos."""
        return {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip(),
            'telefono': self.telefono.strip() if self.telefono else None,
            'tipo': self.tipo,
            'unidad_id': self.unidad_id,
        }


class ModeloContratista:
    """Modelo de datos para contratistas."""
    
    def __init__(self, nombre=None, cedula=None, empresa=None, telefono=None, 
                 especialidad=None, unidad_id=None, fecha_inicio=None, fecha_fin=None,
                 fecha_contrato=None, observaciones=None, estado_contrato='activo'):
        self.nombre = nombre
        self.cedula = cedula
        self.empresa = empresa
        self.telefono = telefono
        self.especialidad = especialidad
        self.unidad_id = unidad_id
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.fecha_contrato = fecha_contrato
        self.observaciones = observaciones
        self.estado_contrato = estado_contrato
    
    def validar(self):
        """Valida los datos del contratista."""
        valido, mensaje = Validador.validar_no_vacio(self.nombre, "Nombre")
        if not valido:
            return False, mensaje
        
        if self.cedula:
            valido, mensaje = Validador.validar_cedula(self.cedula)
            if not valido:
                return False, mensaje
        
        if self.telefono:
            valido, mensaje = Validador.validar_telefono(self.telefono)
            if not valido:
                return False, mensaje
        
        return True, ""
    
    def a_diccionario(self):
        """Convierte a diccionario para la base de datos."""
        return {
            'nombre': self.nombre.strip().upper(),
            'cedula': str(self.cedula).strip() if self.cedula else None,
            'empresa': self.empresa.strip().upper() if self.empresa else None,
            'telefono': self.telefono.strip() if self.telefono else None,
            'especialidad': self.especialidad.strip().upper() if self.especialidad else None,
            'unidad_id': self.unidad_id,
            'fecha_inicio': self.fecha_inicio if self.fecha_inicio else None,
            'fecha_fin': self.fecha_fin if self.fecha_fin else None,
            'fecha_contrato': self.fecha_contrato if self.fecha_contrato else None,
            'observaciones': self.observaciones.strip() if self.observaciones else None,
            'estado_contrato': self.estado_contrato,
        }


class ModeloParqueadero:
    """Modelo de datos para parqueaderos."""
    
    def __init__(self, numero=None, tipo='cubierto', estado='disponible', 
                 unidad_id=None, placa=None, marca=None, color=None):
        self.numero = numero
        self.tipo = tipo
        self.estado = estado
        self.unidad_id = unidad_id
        self.placa = placa
        self.marca = marca
        self.color = color
    
    def validar(self):
        """Valida los datos del parqueadero."""
        valido, mensaje = Validador.validar_no_vacio(self.numero, "Número")
        if not valido:
            return False, mensaje
        
        if self.placa:
            valido, mensaje = Validador.validar_placa(self.placa)
            if not valido:
                return False, mensaje
        
        return True, ""
    
    def a_diccionario(self):
        """Convierte a diccionario para la base de datos."""
        datos = {
            'numero': self.numero.strip().upper(),
            'tipo': self.tipo,
            'estado': self.estado,
            'unidad_id': self.unidad_id,
            'placa': self.placa.strip().upper() if self.placa else None,
            'marca': self.marca.strip().upper() if self.marca else None,
            'color': self.color.strip().upper() if self.color else None,
        }
        
        if self.estado == 'ocupado' and self.unidad_id:
            datos['fecha_asignacion'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        elif self.estado == 'disponible':
            datos['fecha_asignacion'] = None
            datos['unidad_id'] = None
            datos['placa'] = None
            datos['marca'] = None
            datos['color'] = None
        
        return datos
