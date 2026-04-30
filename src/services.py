"""
Módulo de servicios de negocio
Implementa lógica de reservas, ventas de entradas, y gestión de eventos
"""

import random
from datetime import datetime, timedelta
import string

from src.database import db_manager
from src.logger import logger_instance
from src.exceptions import (
    AforoCompletoError,
    SaldoInsuficienteError,
    InventarioInsuficienteError,
    ReservaConflictoError,
    AtraccionAveriadaError,
    AlturaInvalidaError
)
from src.config import IVA_PORCENTAJE, TIPOS_ENTRADA

class TiqueteriaService:
    """Gestiona venta de entradas y tickets"""
    
    @staticmethod
    def generar_codigo_entrada():
        """Genera un código único para entrada"""
        return 'PA' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    @staticmethod
    def calcular_precio_con_iva(precio_base):
        """Calcula precio incluyendo IVA"""
        iva = precio_base * IVA_PORCENTAJE
        return precio_base, iva, precio_base + iva
    
    @classmethod
    def vender_entrada(cls, id_cliente, tipo_entrada, fecha_uso):
        """Vende una entrada del parque"""
        precio_base = TIPOS_ENTRADA[tipo_entrada]['precio_base']
        precio_sin_iva, iva, precio_total = cls.calcular_precio_con_iva(precio_base)
        codigo = cls.generar_codigo_entrada()
        
        query = """
            INSERT INTO entradas (id_cliente, tipo_entrada, precio, iva, precio_total, fecha_uso, codigo_entrada)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        id_entrada = db_manager.execute_update(query, (
            id_cliente, tipo_entrada, precio_sin_iva, iva, precio_total, fecha_uso, codigo
        ))
        
        logger_instance.info(f"Entrada vendida: Cliente {id_cliente}, Tipo: {tipo_entrada}, Código: {codigo}")
        
        return {
            'id_entrada': id_entrada,
            'codigo': codigo,
            'tipo': tipo_entrada,
            'precio_base': precio_sin_iva,
            'iva': iva,
            'precio_total': precio_total
        }
    
    @staticmethod
    def vender_entrada_teatro(id_cliente, id_teatro, fecha, hora, numero_asientos):
        """Vende entradas de teatro"""
        teatro = db_manager.execute_query(
            "SELECT precio_entrada FROM teatros WHERE id_teatro = ?",
            (id_teatro,),
            fetch_one=True
        )
        
        if not teatro:
            raise ValueError("Teatro no encontrado")
        
        precio_base = teatro['precio_entrada'] * numero_asientos
        precio_sin_iva, iva, precio_total = TiqueteriaService.calcular_precio_con_iva(precio_base)
        codigo = TiqueteriaService.generar_codigo_entrada()
        
        query = """
            INSERT INTO entradas_teatro 
            (id_cliente, id_teatro, fecha_espectaculo, hora_espectaculo, numero_asientos, precio_total, codigo_entrada)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        db_manager.execute_update(query, (
            id_cliente, id_teatro, fecha, hora, numero_asientos, precio_total, codigo
        ))
        
        logger_instance.info(f"Entrada teatro vendida: {codigo}")
        
        return {
            'codigo': codigo,
            'precio_total': precio_total,
            'numero_asientos': numero_asientos
        }


class ReservasService:
    """Gestiona reservas de hoteles y restaurantes"""
    
    @staticmethod
    def generar_codigo_reserva():
        """Genera código único de reserva"""
        return 'RES' + ''.join(random.choices(string.digits, k=10))
    
    @classmethod
    def reservar_alojamiento(cls, id_cliente, id_alojamiento, fecha_entrada, fecha_salida, numero_huespedes):
        """Realiza reserva de alojamiento"""
        # Verificar disponibilidad
        conflictos = db_manager.execute_query("""
            SELECT COUNT(*) as count FROM reservas_alojamiento
            WHERE id_alojamiento = ? AND estado = 'confirmada'
            AND (fecha_entrada < ? AND fecha_salida > ?)
        """, (id_alojamiento, fecha_salida, fecha_entrada), fetch_one=True)
        
        if conflictos['count'] > 0:
            raise ReservaConflictoError("No hay disponibilidad en esas fechas")
        
        # Calcular precio
        alojamiento = db_manager.execute_query(
            "SELECT * FROM alojamientos WHERE id_alojamiento = ?",
            (id_alojamiento,),
            fetch_one=True
        )
        
        fecha_entrada_obj = datetime.strptime(fecha_entrada, '%Y-%m-%d')
        fecha_salida_obj = datetime.strptime(fecha_salida, '%Y-%m-%d')
        noches = (fecha_salida_obj - fecha_entrada_obj).days
        
        precio_total = alojamiento['precio_noche'] * noches * numero_huespedes
        codigo = cls.generar_codigo_reserva()
        
        query = """
            INSERT INTO reservas_alojamiento 
            (id_cliente, id_alojamiento, fecha_entrada, fecha_salida, numero_huespedes, precio_total, codigo_reserva)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        id_reserva = db_manager.execute_update(query, (
            id_cliente, id_alojamiento, fecha_entrada, fecha_salida, numero_huespedes, precio_total, codigo
        ))
        
        logger_instance.info(f"Reserva de alojamiento creada: {codigo}")
        
        return {
            'id_reserva': id_reserva,
            'codigo': codigo,
            'precio_total': precio_total
        }
    
    @classmethod
    def reservar_restaurante(cls, id_cliente, id_restaurante, fecha, hora, numero_personas):
        """Realiza reserva de restaurante"""
        restaurante = db_manager.execute_query(
            "SELECT * FROM restaurantes WHERE id_restaurante = ?",
            (id_restaurante,),
            fetch_one=True
        )
        
        if not restaurante:
            raise ValueError("Restaurante no encontrado")
        
        # Calcular precio estimado
        precio_unitario = restaurante['precio_promedio']
        precio_total = precio_unitario * numero_personas
        
        codigo = cls.generar_codigo_reserva()
        
        query = """
            INSERT INTO reservas_restaurante
            (id_cliente, id_restaurante, fecha_reserva, hora_reserva, numero_personas, precio_total, codigo_reserva)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        id_reserva = db_manager.execute_update(query, (
            id_cliente, id_restaurante, fecha, hora, numero_personas, precio_total, codigo
        ))
        
        logger_instance.info(f"Reserva de restaurante creada: {codigo}")
        
        return {
            'id_reserva': id_reserva,
            'codigo': codigo,
            'precio_total': precio_total
        }
    
    @staticmethod
    def cancelar_reserva(id_reserva, tipo='alojamiento'):
        """Cancela una reserva"""
        if tipo == 'alojamiento':
            query = "UPDATE reservas_alojamiento SET estado = 'cancelada' WHERE id_reserva = ?"
        else:
            query = "UPDATE reservas_restaurante SET estado = 'cancelada' WHERE id_reserva_rest = ?"
        
        db_manager.execute_update(query, (id_reserva,))
        logger_instance.info(f"Reserva {id_reserva} ({tipo}) cancelada")


class InventarioService:
    """Gestiona inventario del parque"""
    
    @staticmethod
    def actualizar_stock(id_inventario, cantidad, operacion='resta'):
        """Actualiza el stock de un artículo"""
        item = db_manager.execute_query(
            "SELECT cantidad FROM inventario WHERE id_inventario = ?",
            (id_inventario,),
            fetch_one=True
        )
        
        if not item:
            raise ValueError("Artículo no encontrado")
        
        nueva_cantidad = item['cantidad']
        
        if operacion == 'resta':
            nueva_cantidad -= cantidad
            if nueva_cantidad < 0:
                raise InventarioInsuficienteError("Stock insuficiente")
        elif operacion == 'suma':
            nueva_cantidad += cantidad
        
        query = "UPDATE inventario SET cantidad = ?, fecha_actualizacion = CURRENT_TIMESTAMP WHERE id_inventario = ?"
        db_manager.execute_update(query, (nueva_cantidad, id_inventario))
        
        logger_instance.info(f"Stock actualizado: ID {id_inventario}, Nueva cantidad: {nueva_cantidad}")
        
        return nueva_cantidad
    
    @staticmethod
    def obtener_articulos_bajo_minimo():
        """Obtiene artículos cuyo stock está bajo el mínimo"""
        query = """
            SELECT id_inventario, nombre_articulo, cantidad, cantidad_minima
            FROM inventario
            WHERE cantidad <= cantidad_minima AND activo = 1
        """
        return db_manager.execute_query(query)


class EventosService:
    """Gestiona eventos aleatorios del sistema (simulación)"""
    
    TIPOS_EVENTOS = [
        {
            'tipo': 'fallo_mecanico',
            'descripcion': 'Fallo mecánico detectado',
            'gravedad': 'alta',
            'probabilidad': 0.05
        },
        {
            'tipo': 'clima_adverso',
            'descripcion': 'Condiciones climáticas adversas',
            'gravedad': 'media',
            'probabilidad': 0.10
        },
        {
            'tipo': 'accidente_menor',
            'descripcion': 'Accidente menor reportado',
            'gravedad': 'media',
            'probabilidad': 0.02
        },
        {
            'tipo': 'aglomeracion',
            'descripcion': 'Zona congestionada',
            'gravedad': 'baja',
            'probabilidad': 0.15
        },
        {
            'tipo': 'personal_ausente',
            'descripcion': 'Personal ausente sin previo aviso',
            'gravedad': 'media',
            'probabilidad': 0.03
        }
    ]
    
    @classmethod
    def generar_evento_aleatorio(cls):
        """Genera un evento aleatorio basado en probabilidades"""
        for evento_tipo in cls.TIPOS_EVENTOS:
            if random.random() < evento_tipo['probabilidad']:
                # Seleccionar zona afectada aleatoriamente
                zonas = ['Mediterranean', 'Far West', 'China', 'SésamoAventura', 'FantasiaLand']
                zona = random.choice(zonas)
                
                db_manager.crear_evento_sistema(
                    tipo_evento=evento_tipo['tipo'],
                    descripcion=evento_tipo['descripcion'],
                    gravedad=evento_tipo['gravedad'],
                    zona_afectada=zona
                )
                
                return {
                    'tipo': evento_tipo['tipo'],
                    'descripcion': evento_tipo['descripcion'],
                    'gravedad': evento_tipo['gravedad'],
                    'zona': zona
                }
        
        return None
    
    @staticmethod
    def resolver_evento(id_evento):
        """Marca un evento como resuelto"""
        query = """
            UPDATE eventos_sistema 
            SET resuelto = 1, fecha_resolucion = CURRENT_TIMESTAMP
            WHERE id_evento = ?
        """
        db_manager.execute_update(query, (id_evento,))
        logger_instance.info(f"Evento {id_evento} resuelto")


class MantenimientoService:
    """Gestiona tareas y cronograma de mantenimiento"""
    
    @staticmethod
    def crear_tarea_mantenimiento(id_atraccion, descripcion, tipo_tarea, prioridad='normal'):
        """Crea una nueva tarea de mantenimiento"""
        return db_manager.registrar_tarea_mantenimiento(
            id_atraccion, descripcion, tipo_tarea, prioridad
        )
    
    @staticmethod
    def asignar_tarea_trabajador(id_tarea, id_trabajador):
        """Asigna una tarea a un trabajador"""
        query = "UPDATE tareas_mantenimiento SET id_trabajador = ?, estado = 'asignada' WHERE id_tarea = ?"
        db_manager.execute_update(query, (id_trabajador, id_tarea))
        logger_instance.info(f"Tarea {id_tarea} asignada a trabajador {id_trabajador}")
    
    @staticmethod
    def completar_tarea(id_tarea):
        """Marca una tarea como completada"""
        query = """
            UPDATE tareas_mantenimiento 
            SET estado = 'completada', fecha_completacion = CURRENT_TIMESTAMP
            WHERE id_tarea = ?
        """
        db_manager.execute_update(query, (id_tarea,))
        logger_instance.info(f"Tarea {id_tarea} completada")
    
    @staticmethod
    def obtener_tareas_pendientes():
        """Obtiene todas las tareas pendientes"""
        query = """
            SELECT t.*, a.nombre as nombre_atraccion
            FROM tareas_mantenimiento t
            JOIN atracciones a ON t.id_atraccion = a.id_atraccion
            WHERE t.estado = 'pendiente'
            ORDER BY t.prioridad DESC, t.fecha_creacion ASC
        """
        return db_manager.execute_query(query)
