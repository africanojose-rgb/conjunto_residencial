# -*- coding: utf-8 -*-
"""
Módulo de base de datos para el Sistema de Gestión Residencial.
Maneja la conexión SQLite, creación de tablas y operaciones CRUD.

NOTA: Este archivo mantiene compatibilidad hacia atrás.
Para código nuevo, usar: from database import DatabaseConnection, UnitRepository, etc.
"""

import sqlite3
import os
from config import DB_PATH


class Database:
    """Clase para manejar operaciones de base de datos SQLite.
    
    DEPRECADO: Usar los repositorios del módulo 'database' directamente.
    Esta clase se mantiene solo para compatibilidad con código existente.
    """
    
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self, db_path=None):
        if self._initialized:
            return
        self.db_path = db_path or DB_PATH
        self.conn = None
        self.cursor = None
        self.conectar()
        self.crear_tablas()
        self._initialized = True
    
    def conectar(self):
        """Establece conexión con la base de datos SQLite."""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
        except sqlite3.Error as e:
            print(f"Error al conectar con la base de datos: {e}")
            raise
    
    def cerrar(self):
        """Cierra la conexión con la base de datos."""
        if self.conn:
            self.conn.close()
            Database._instance = None
            self._initialized = False
    
    def crear_tablas(self):
        """Crea todas las tablas necesarias si no existen."""
        try:
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS unidades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    torre TEXT NOT NULL,
                    apartamento TEXT NOT NULL,
                    piso INTEGER,
                    tipo TEXT DEFAULT 'residencial',
                    estado TEXT DEFAULT 'disponible',
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE(torre, apartamento)
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS propietarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cedula TEXT UNIQUE NOT NULL,
                    telefono TEXT,
                    email TEXT,
                    unidad_id INTEGER,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS residentes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cedula TEXT UNIQUE NOT NULL,
                    telefono TEXT,
                    tipo TEXT NOT NULL,
                    unidad_id INTEGER,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
                )
            ''')
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS contratistas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    cedula TEXT UNIQUE,
                    empresa TEXT,
                    telefono TEXT,
                    especialidad TEXT,
                    unidad_id INTEGER,
                    fecha_inicio TEXT,
                    fecha_fin TEXT,
                    fecha_contrato TEXT,
                    observaciones TEXT,
                    estado_contrato TEXT DEFAULT 'activo',
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
                )
            ''')
            
            self.migrar_contratistas()
            
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS parqueaderos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    numero TEXT UNIQUE NOT NULL,
                    tipo TEXT DEFAULT 'cubierto',
                    estado TEXT DEFAULT 'disponible',
                    unidad_id INTEGER,
                    placa TEXT,
                    marca TEXT,
                    color TEXT,
                    fecha_asignacion TIMESTAMP,
                    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (unidad_id) REFERENCES unidades(id)
                )
            ''')
            
            self.conn.commit()
        except sqlite3.Error as e:
            print(f"Error al crear tablas: {e}")
            self.conn.rollback()
            raise
    
    def migrar_contratistas(self):
        """Migra la tabla contratistas agregando campos faltantes."""
        columnas_requeridas = ['unidad_id', 'fecha_inicio', 'fecha_fin', 'estado_contrato']
        
        for col in columnas_requeridas:
            try:
                self.cursor.execute(f"ALTER TABLE contratistas ADD COLUMN {col}")
            except sqlite3.OperationalError:
                pass
    
    def obtener_todos(self, tabla, orden='id'):
        """Obtiene todos los registros de una tabla."""
        try:
            self.cursor.execute(f"SELECT * FROM {tabla} ORDER BY {orden}")
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error al obtener registros: {e}")
            return []
    
    def obtener_por_id(self, tabla, id):
        """Obtiene un registro específico por ID."""
        try:
            self.cursor.execute(f"SELECT * FROM {tabla} WHERE id = ?", (id,))
            return self.cursor.fetchone()
        except sqlite3.Error as e:
            print(f"Error al obtener registro: {e}")
            return None
    
    def insertar(self, tabla, datos):
        """Inserta un nuevo registro en la tabla especificada."""
        try:
            columnas = ', '.join(datos.keys())
            placeholders = ', '.join(['?' for _ in datos])
            sql = f"INSERT INTO {tabla} ({columnas}) VALUES ({placeholders})"
            self.cursor.execute(sql, tuple(datos.values()))
            self.conn.commit()
            return self.cursor.lastrowid
        except sqlite3.IntegrityError as e:
            print(f"Error de integridad: {e}")
            self.conn.rollback()
            raise
        except sqlite3.Error as e:
            print(f"Error al insertar: {e}")
            self.conn.rollback()
            raise
    
    def actualizar(self, tabla, id, datos):
        """Actualiza un registro existente."""
        try:
            columnas = ' = ?, '.join(datos.keys()) + ' = ?'
            valores = list(datos.values()) + [id]
            sql = f"UPDATE {tabla} SET {columnas} WHERE id = ?"
            self.cursor.execute(sql, valores)
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error al actualizar: {e}")
            self.conn.rollback()
            raise
    
    def eliminar(self, tabla, id):
        """Elimina un registro por ID."""
        try:
            self.cursor.execute(f"DELETE FROM {tabla} WHERE id = ?", (id,))
            self.conn.commit()
            return self.cursor.rowcount > 0
        except sqlite3.IntegrityError as e:
            print(f"Error: el registro tiene dependencias: {e}")
            self.conn.rollback()
            raise
        except sqlite3.Error as e:
            print(f"Error al eliminar: {e}")
            self.conn.rollback()
            raise
    
    def buscar(self, tabla, columna, valor):
        """Busca registros por columna y valor."""
        try:
            sql = f"SELECT * FROM {tabla} WHERE {columna} LIKE ?"
            self.cursor.execute(sql, (f'%{valor}%',))
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error al buscar: {e}")
            return []
    
    def buscar_general(self, tabla, termino, columnas):
        """Busca registros en múltiples columnas con OR."""
        try:
            condiciones = ' OR '.join([f"{col} LIKE ?" for col in columnas])
            valores = [f'%{termino}%'] * len(columnas)
            sql = f"SELECT * FROM {tabla} WHERE {condiciones}"
            self.cursor.execute(sql, valores)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error al buscar: {e}")
            return []
    
    def obtener_con_relacion(self, tabla_principal, tabla_relacion, id_relacion, valor_relacion=None):
        """Obtiene registros con información de tabla relacionada."""
        try:
            if valor_relacion:
                sql = f'''
                    SELECT p.*, r.{tabla_relacion} as rel_nombre 
                    FROM {tabla_principal} p
                    LEFT JOIN {tabla_relacion} r ON p.{id_relacion} = r.id
                    WHERE p.{id_relacion} = ?
                '''
                self.cursor.execute(sql, (valor_relacion,))
            else:
                sql = f'''
                    SELECT p.*, r.{tabla_relacion} as rel_nombre 
                    FROM {tabla_principal} p
                    LEFT JOIN {tabla_relacion} r ON p.{id_relacion} = r.id
                '''
                self.cursor.execute(sql)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error al obtener con relación: {e}")
            return []
    
    def verificar_uso(self, tabla, id):
        """Verifica si un ID está siendo usado en otras tablas."""
        relaciones = {
            'unidades': ['propietarios', 'residentes', 'parqueaderos', 'contratistas'],
        }
        
        if tabla not in relaciones:
            return False, []
        
        usadas_en = []
        for tabla_rel in relaciones[tabla]:
            try:
                self.cursor.execute(f"SELECT COUNT(*) FROM {tabla_rel} WHERE unidad_id = ?", (id,))
                if self.cursor.fetchone()[0] > 0:
                    usadas_en.append(tabla_rel)
            except sqlite3.Error:
                pass
        
        return len(usadas_en) > 0, usadas_en
    
    def obtener_unidades_lista(self):
        """Obtiene lista formateada de unidades para combobox."""
        unidades = self.obtener_todos('unidades')
        return [f"{u['torre']}-{u['apartamento']}" for u in unidades]
    
    def obtener_unidad_id(self, torre, apartamento):
        """Obtiene el ID de una unidad por torre y apartamento."""
        try:
            self.cursor.execute(
                "SELECT id FROM unidades WHERE torre = ? AND apartamento = ?",
                (torre, apartamento)
            )
            resultado = self.cursor.fetchone()
            return resultado[0] if resultado else None
        except sqlite3.Error as e:
            print(f"Error al obtener ID de unidad: {e}")
            return None
    
    def obtener_unidad_info(self, unidad_id):
        """Obtiene información completa de una unidad."""
        try:
            self.cursor.execute("SELECT * FROM unidades WHERE id = ?", (unidad_id,))
            return self.cursor.fetchone()
        except sqlite3.Error:
            return None
    
    def obtener_contratistas_por_vencer(self, dias=2):
        """Obtiene contratistas cuya fecha de fin está próxima a vencer."""
        try:
            sql = '''
                SELECT c.*, u.torre, u.apartamento 
                FROM contratistas c
                LEFT JOIN unidades u ON c.unidad_id = u.id
                WHERE c.fecha_fin IS NOT NULL 
                AND c.estado_contrato = 'activo'
                ORDER BY c.fecha_fin ASC
            '''
            self.cursor.execute(sql)
            return self.cursor.fetchall()
        except sqlite3.Error as e:
            print(f"Error al obtener contratistas: {e}")
            return []
