# -*- coding: utf-8 -*-
"""
Conexión a la base de datos SQLite.
Patrón Singleton para garantizar una única conexión.
"""

import sqlite3
import os
from pathlib import Path

DB_PATH = os.path.join(Path(__file__).parent.parent, "residencial.db")


class DatabaseConnection:
    _instance = None
    _conn = None
    _cursor = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._conn is None:
            self.connect()

    def connect(self):
        if self._conn is not None:
            return
        try:
            self._conn = sqlite3.connect(DB_PATH)
            self._conn.row_factory = sqlite3.Row
            self._cursor = self._conn.cursor()
        except sqlite3.Error as e:
            print(f"Error al conectar con la base de datos: {e}")
            raise

    @property
    def cursor(self):
        if self._cursor is None:
            self.connect()
        return self._cursor

    @property
    def connection(self):
        if self._conn is None:
            self.connect()
        return self._conn

    def commit(self):
        if self._conn:
            self._conn.commit()

    def rollback(self):
        if self._conn:
            self._conn.rollback()

    def close(self):
        if self._conn:
            self._conn.close()
            DatabaseConnection._conn = None
            DatabaseConnection._cursor = None
            DatabaseConnection._instance = None

    @classmethod
    def get_instance(cls):
        return cls()
