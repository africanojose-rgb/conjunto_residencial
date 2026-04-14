# -*- coding: utf-8 -*-
"""
Repositorios para acceso a datos.
Cada repositorio maneja una entidad específica con queries parametrizadas.
"""

from typing import Optional, List, Dict, Any, Tuple
from .connection import DatabaseConnection


class BaseRepository:
    def __init__(self, table_name: str):
        self.table_name = table_name
        self.db = DatabaseConnection.get_instance()

    def _row_to_dict(self, row) -> Optional[Dict]:
        if row is None:
            return None
        return dict(row)

    def _rows_to_list(self, rows) -> List[Dict]:
        return [dict(row) for row in rows] if rows else []


class UnidadRepository(BaseRepository):
    def __init__(self):
        super().__init__("unidades")

    def get_all(self, order: str = "id") -> List[Dict]:
        self.db.cursor.execute(
            "SELECT * FROM unidades ORDER BY ?",
            (order,)
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_by_id(self, id: int) -> Optional[Dict]:
        self.db.cursor.execute(
            "SELECT * FROM unidades WHERE id = ?",
            (id,)
        )
        return self._row_to_dict(self.db.cursor.fetchone())

    def create(self, data: Dict) -> int:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        self.db.cursor.execute(
            f"INSERT INTO unidades ({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )
        self.db.commit()
        return self.db.cursor.lastrowid

    def update(self, id: int, data: Dict) -> bool:
        set_clause = ' = ?, '.join(data.keys()) + ' = ?'
        values = list(data.values()) + [id]
        self.db.cursor.execute(
            f"UPDATE unidades SET {set_clause} WHERE id = ?",
            values
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        self.db.cursor.execute(
            "DELETE FROM unidades WHERE id = ?",
            (id,)
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def search(self, term: str, columns: List[str]) -> List[Dict]:
        conditions = ' OR '.join([f"{col} LIKE ?" for col in columns])
        values = [f'%{term}%'] * len(columns)
        self.db.cursor.execute(
            f"SELECT * FROM unidades WHERE {conditions}",
            values
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_for_combobox(self) -> List[str]:
        self.db.cursor.execute("SELECT torre, apartamento FROM unidades")
        return [f"{u['torre']}-{u['apartamento']}" for u in self.db.cursor.fetchall()]

    def get_id_by_torre_apartamento(self, torre: str, apartamento: str) -> Optional[int]:
        self.db.cursor.execute(
            "SELECT id FROM unidades WHERE torre = ? AND apartamento = ?",
            (torre, apartamento)
        )
        result = self.db.cursor.fetchone()
        return result[0] if result else None


class PropietarioRepository(BaseRepository):
    def __init__(self):
        super().__init__("propietarios")

    def get_all(self, order: str = "id") -> List[Dict]:
        self.db.cursor.execute(
            "SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM propietarios p "
            "LEFT JOIN unidades u ON p.unidad_id = u.id "
            "ORDER BY p.id"
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_by_id(self, id: int) -> Optional[Dict]:
        self.db.cursor.execute(
            "SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM propietarios p "
            "LEFT JOIN unidades u ON p.unidad_id = u.id "
            "WHERE p.id = ?",
            (id,)
        )
        return self._row_to_dict(self.db.cursor.fetchone())

    def create(self, data: Dict) -> int:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        self.db.cursor.execute(
            f"INSERT INTO propietarios ({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )
        self.db.commit()
        return self.db.cursor.lastrowid

    def update(self, id: int, data: Dict) -> bool:
        set_clause = ' = ?, '.join(data.keys()) + ' = ?'
        values = list(data.values()) + [id]
        self.db.cursor.execute(
            f"UPDATE propietarios SET {set_clause} WHERE id = ?",
            values
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        self.db.cursor.execute(
            "DELETE FROM propietarios WHERE id = ?",
            (id,)
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def search(self, term: str, columns: List[str]) -> List[Dict]:
        conditions = ' OR '.join([f"p.{col} LIKE ?" for col in columns])
        values = [f'%{term}%'] * len(columns)
        self.db.cursor.execute(
            f"SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            f"FROM propietarios p "
            f"LEFT JOIN unidades u ON p.unidad_id = u.id "
            f"WHERE {conditions}",
            values
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_residents_by_owner(self, owner_id: int) -> List[Dict]:
        self.db.cursor.execute(
            "SELECT * FROM residentes WHERE unidad_id IN "
            "(SELECT unidad_id FROM propietarios WHERE id = ?)",
            (owner_id,)
        )
        return self._rows_to_list(self.db.cursor.fetchall())


class ResidenteRepository(BaseRepository):
    def __init__(self):
        super().__init__("residentes")

    def get_all(self, order: str = "id") -> List[Dict]:
        self.db.cursor.execute(
            "SELECT r.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM residentes r "
            "LEFT JOIN unidades u ON r.unidad_id = u.id "
            "ORDER BY r.id"
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_by_id(self, id: int) -> Optional[Dict]:
        self.db.cursor.execute(
            "SELECT r.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM residentes r "
            "LEFT JOIN unidades u ON r.unidad_id = u.id "
            "WHERE r.id = ?",
            (id,)
        )
        return self._row_to_dict(self.db.cursor.fetchone())

    def create(self, data: Dict) -> int:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        self.db.cursor.execute(
            f"INSERT INTO residentes ({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )
        self.db.commit()
        return self.db.cursor.lastrowid

    def update(self, id: int, data: Dict) -> bool:
        set_clause = ' = ?, '.join(data.keys()) + ' = ?'
        values = list(data.values()) + [id]
        self.db.cursor.execute(
            f"UPDATE residentes SET {set_clause} WHERE id = ?",
            values
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        self.db.cursor.execute(
            "DELETE FROM residentes WHERE id = ?",
            (id,)
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def search(self, term: str, columns: List[str]) -> List[Dict]:
        conditions = ' OR '.join([f"r.{col} LIKE ?" for col in columns])
        values = [f'%{term}%'] * len(columns)
        self.db.cursor.execute(
            f"SELECT r.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            f"FROM residentes r "
            f"LEFT JOIN unidades u ON r.unidad_id = u.id "
            f"WHERE {conditions}",
            values
        )
        return self._rows_to_list(self.db.cursor.fetchall())


class ContratistaRepository(BaseRepository):
    def __init__(self):
        super().__init__("contratistas")

    def get_all(self, order: str = "id") -> List[Dict]:
        self.db.cursor.execute(
            "SELECT c.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM contratistas c "
            "LEFT JOIN unidades u ON c.unidad_id = u.id "
            "ORDER BY c.id"
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_by_id(self, id: int) -> Optional[Dict]:
        self.db.cursor.execute(
            "SELECT c.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM contratistas c "
            "LEFT JOIN unidades u ON c.unidad_id = u.id "
            "WHERE c.id = ?",
            (id,)
        )
        return self._row_to_dict(self.db.cursor.fetchone())

    def create(self, data: Dict) -> int:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        self.db.cursor.execute(
            f"INSERT INTO contratistas ({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )
        self.db.commit()
        return self.db.cursor.lastrowid

    def update(self, id: int, data: Dict) -> bool:
        set_clause = ' = ?, '.join(data.keys()) + ' = ?'
        values = list(data.values()) + [id]
        self.db.cursor.execute(
            f"UPDATE contratistas SET {set_clause} WHERE id = ?",
            values
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        self.db.cursor.execute(
            "DELETE FROM contratistas WHERE id = ?",
            (id,)
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def search(self, term: str, columns: List[str]) -> List[Dict]:
        conditions = ' OR '.join([f"c.{col} LIKE ?" for col in columns])
        values = [f'%{term}%'] * len(columns)
        self.db.cursor.execute(
            f"SELECT c.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            f"FROM contratistas c "
            f"LEFT JOIN unidades u ON c.unidad_id = u.id "
            f"WHERE {conditions}",
            values
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_expiring(self, days: int = 30) -> List[Dict]:
        self.db.cursor.execute(
            "SELECT c.*, u.torre, u.apartamento "
            "FROM contratistas c "
            "LEFT JOIN unidades u ON c.unidad_id = u.id "
            "WHERE c.fecha_fin IS NOT NULL "
            "AND c.estado_contrato = 'activo' "
            "ORDER BY c.fecha_fin ASC"
        )
        return self._rows_to_list(self.db.cursor.fetchall())


class ParqueaderoRepository(BaseRepository):
    def __init__(self):
        super().__init__("parqueaderos")

    def get_all(self, order: str = "id") -> List[Dict]:
        self.db.cursor.execute(
            "SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM parqueaderos p "
            "LEFT JOIN unidades u ON p.unidad_id = u.id "
            "ORDER BY p.id"
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def get_by_id(self, id: int) -> Optional[Dict]:
        self.db.cursor.execute(
            "SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            "FROM parqueaderos p "
            "LEFT JOIN unidades u ON p.unidad_id = u.id "
            "WHERE p.id = ?",
            (id,)
        )
        return self._row_to_dict(self.db.cursor.fetchone())

    def create(self, data: Dict) -> int:
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['?' for _ in data])
        self.db.cursor.execute(
            f"INSERT INTO parqueaderos ({columns}) VALUES ({placeholders})",
            tuple(data.values())
        )
        self.db.commit()
        return self.db.cursor.lastrowid

    def update(self, id: int, data: Dict) -> bool:
        set_clause = ' = ?, '.join(data.keys()) + ' = ?'
        values = list(data.values()) + [id]
        self.db.cursor.execute(
            f"UPDATE parqueaderos SET {set_clause} WHERE id = ?",
            values
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def delete(self, id: int) -> bool:
        self.db.cursor.execute(
            "DELETE FROM parqueaderos WHERE id = ?",
            (id,)
        )
        self.db.commit()
        return self.db.cursor.rowcount > 0

    def search(self, term: str, columns: List[str]) -> List[Dict]:
        conditions = ' OR '.join([f"p.{col} LIKE ?" for col in columns])
        values = [f'%{term}%'] * len(columns)
        self.db.cursor.execute(
            f"SELECT p.*, u.torre || '-' || u.apartamento AS unidad_nombre "
            f"FROM parqueaderos p "
            f"LEFT JOIN unidades u ON p.unidad_id = u.id "
            f"WHERE {conditions}",
            values
        )
        return self._rows_to_list(self.db.cursor.fetchall())

    def check_usage(self, id: int) -> Tuple[bool, List[str]]:
        tables_with_unidad = {
            'propietarios': 'propietario_id',
            'residentes': 'residente_id',
            'parqueaderos': 'parqueadero_id'
        }
        used_in = []
        for table, column in tables_with_unidad.items():
            self.db.cursor.execute(
                f"SELECT COUNT(*) FROM {table} WHERE {column} = ?",
                (id,)
            )
            if self.db.cursor.fetchone()[0] > 0:
                used_in.append(table)
        return len(used_in) > 0, used_in


def get_unidad_info(unidad_id: int) -> Optional[Dict]:
    db = DatabaseConnection.get_instance()
    db.cursor.execute("SELECT * FROM unidades WHERE id = ?", (unidad_id,))
    row = db.cursor.fetchone()
    return dict(row) if row else None


def check_entity_usage(entity: str, id: int) -> Tuple[bool, List[str]]:
    db = DatabaseConnection.get_instance()
    
    usage_map = {
        'unidades': {
            'tables': ['propietarios', 'residentes', 'parqueaderos'],
            'column': 'unidad_id'
        },
        'propietarios': {
            'tables': ['residentes'],
            'column': 'propietario_id'
        }
    }
    
    if entity not in usage_map:
        return False, []
    
    config = usage_map[entity]
    used_in = []
    
    for table in config['tables']:
        db.cursor.execute(
            f"SELECT COUNT(*) FROM {table} WHERE {config['column']} = ?",
            (id,)
        )
        if db.cursor.fetchone()[0] > 0:
            used_in.append(table)
    
    return len(used_in) > 0, used_in
