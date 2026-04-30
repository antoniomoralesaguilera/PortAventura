"""
Módulo de gestión de base de datos
Implementa conexión, consultas y transacciones con SQLite
"""

import sqlite3
import os
from contextlib import contextmanager
from datetime import datetime
from src.exceptions import BaseDatosError
from src.logger import logger_instance
from src.config import DATABASE_PATH, SCHEMA_PATH

class DatabaseManager:
    """Gestor centralizado de la base de datos con patrón Singleton"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.schema_path = SCHEMA_PATH
        self._initialize_database()
    
    def _initialize_database(self):
        """Inicializa la BD con el esquema si no existe"""
        try:
            if not os.path.exists(self.db_path):
                logger_instance.info(f"Creando base de datos en {self.db_path}")
                conn = sqlite3.connect(self.db_path)
                conn.close()
                self._load_schema()
            else:
                logger_instance.info(f"Base de datos existente: {self.db_path}")
        except Exception as e:
            logger_instance.error(f"Error inicializando BD: {str(e)}")
            raise BaseDatosError(f"No se pudo inicializar la base de datos: {str(e)}")
    
    def _load_schema(self):
        """Carga el esquema SQL inicial"""
        try:
            if os.path.exists(self.schema_path):
                with open(self.schema_path, 'r', encoding='utf-8') as f:
                    sql_script = f.read()
                
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.executescript(sql_script)
                conn.commit()
                conn.close()
                logger_instance.info("Esquema de BD cargado exitosamente")
        except Exception as e:
            logger_instance.error(f"Error cargando esquema: {str(e)}")
            raise BaseDatosError(f"No se pudo cargar el esquema: {str(e)}")
    
    @contextmanager
    def get_connection(self):
        """Context manager para conexiones seguras a la BD"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            logger_instance.error(f"Error de conexión a BD: {str(e)}")
            raise BaseDatosError(f"Error de conexión: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def execute_query(self, query, params=None, fetch_one=False):
        """Ejecuta una consulta SELECT"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                
                if fetch_one:
                    result = cursor.fetchone()
                    return dict(result) if result else None
                else:
                    results = cursor.fetchall()
                    return [dict(row) for row in results]
        except Exception as e:
            logger_instance.error(f"Error en consulta: {str(e)}")
            raise BaseDatosError(f"Error en consulta: {str(e)}")
    
    def execute_update(self, query, params=None):
        """Ejecuta operaciones INSERT, UPDATE, DELETE"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                conn.commit()
                logger_instance.debug(f"Operación ejecutada: {query[:50]}...")
                return cursor.lastrowid
        except Exception as e:
            logger_instance.error(f"Error en actualización: {str(e)}")
            raise BaseDatosError(f"Error en actualización: {str(e)}")
    
    def execute_many(self, query, params_list):
        """Ejecuta múltiples operaciones INSERT/UPDATE (batch)"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.executemany(query, params_list)
                conn.commit()
                logger_instance.debug(f"Operación batch ejecutada: {len(params_list)} registros")
        except Exception as e:
            logger_instance.error(f"Error en batch: {str(e)}")
            raise BaseDatosError(f"Error en batch: {str(e)}")
    
    def begin_transaction(self):
        """Inicia una transacción manual"""
        return self.get_connection()
    
    # Métodos específicos para operaciones comunes
    
    def get_usuario_by_email(self, email):
        """Obtiene un usuario por email"""
        query = "SELECT * FROM usuarios WHERE email = ? AND activo = 1"
        return self.execute_query(query, (email,), fetch_one=True)
    
    def get_usuario_by_id(self, id_usuario):
        """Obtiene un usuario por ID"""
        query = "SELECT * FROM usuarios WHERE id_usuario = ? AND activo = 1"
        return self.execute_query(query, (id_usuario,), fetch_one=True)
    
    def create_usuario(self, nombre, apellido, email, contraseña, rol, telefono=None, codigo_verificacion=None):
        """Crea un nuevo usuario"""
        query = """
            INSERT INTO usuarios (nombre, apellido, email, contraseña, rol, telefono, codigo_verificacion, verificado)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0)
        """
        return self.execute_update(query, (nombre, apellido, email, contraseña, rol, telefono, codigo_verificacion))
    
    def verify_usuario(self, id_usuario):
        """Marca un usuario como verificado"""
        query = "UPDATE usuarios SET verificado = 1, codigo_verificacion = NULL WHERE id_usuario = ?"
        self.execute_update(query, (id_usuario,))
    
    def get_atracciones(self, estado=None, zona=None):
        """Obtiene atracciones con filtros opcionales"""
        query = "SELECT * FROM atracciones WHERE activo = 1"
        params = []
        
        if estado:
            query += " AND estado = ?"
            params.append(estado)
        if zona:
            query += " AND zona = ?"
            params.append(zona)
        
        query += " ORDER BY nombre"
        return self.execute_query(query, params if params else None)
    
    def get_atraccion_by_id(self, id_atraccion):
        """Obtiene una atracción por ID"""
        query = "SELECT * FROM atracciones WHERE id_atraccion = ? AND activo = 1"
        return self.execute_query(query, (id_atraccion,), fetch_one=True)
    
    def update_atraccion_estado(self, id_atraccion, estado):
        """Actualiza el estado de una atracción"""
        query = "UPDATE atracciones SET estado = ? WHERE id_atraccion = ?"
        self.execute_update(query, (estado, id_atraccion))
        logger_instance.info(f"Atracción {id_atraccion} actualizada a estado: {estado}")
    
    def get_trabajador_by_usuario(self, id_usuario):
        """Obtiene datos de trabajador por id_usuario"""
        query = "SELECT * FROM trabajadores WHERE id_usuario = ? AND activo = 1"
        return self.execute_query(query, (id_usuario,), fetch_one=True)
    
    def get_cliente_by_usuario(self, id_usuario):
        """Obtiene datos de cliente por id_usuario"""
        query = "SELECT * FROM clientes WHERE id_usuario = ?"
        return self.execute_query(query, (id_usuario,), fetch_one=True)
    
    def crear_evento_sistema(self, tipo_evento, descripcion, gravedad, zona_afectada=None):
        """Registra un evento aleatorio en el sistema"""
        query = """
            INSERT INTO eventos_sistema (tipo_evento, descripcion, gravedad, zona_afectada)
            VALUES (?, ?, ?, ?)
        """
        id_evento = self.execute_update(query, (tipo_evento, descripcion, gravedad, zona_afectada))
        logger_instance.warning(f"Evento del sistema registrado: {tipo_evento} - {gravedad}")
        return id_evento
    
    def registrar_tarea_mantenimiento(self, id_atraccion, descripcion, tipo_tarea, prioridad='normal'):
        """Crea una tarea de mantenimiento"""
        query = """
            INSERT INTO tareas_mantenimiento (id_atraccion, descripcion, tipo_tarea, prioridad)
            VALUES (?, ?, ?, ?)
        """
        id_tarea = self.execute_update(query, (id_atraccion, descripcion, tipo_tarea, prioridad))
        logger_instance.info(f"Tarea de mantenimiento creada: ID {id_tarea}")
        return id_tarea
    
    def get_estadisticas_diarias(self, fecha=None):
        """Obtiene estadísticas del día"""
        if fecha is None:
            fecha = datetime.now().date()
        
        query = """
            SELECT 
                (SELECT SUM(precio_total) FROM entradas WHERE DATE(fecha_compra) = ?) as ingresos_entradas,
                (SELECT SUM(precio_total) FROM reservas_alojamiento WHERE DATE(fecha_reserva) = ?) as ingresos_alojamiento,
                (SELECT SUM(precio_total) FROM reservas_restaurante WHERE DATE(fecha_creacion) = ?) as ingresos_restaurantes,
                (SELECT SUM(precio_total) FROM entradas_teatro WHERE DATE(fecha_compra) = ?) as ingresos_teatro,
                (SELECT COUNT(*) FROM entradas WHERE DATE(fecha_compra) = ?) as tickets_vendidos,
                (SELECT COUNT(*) FROM reservas_alojamiento WHERE DATE(fecha_reserva) = ?) as alojamientos_reservados
        """
        params = [fecha] * 6
        return self.execute_query(query, params, fetch_one=True)

# Instancia global
db_manager = DatabaseManager()
