"""
Módulo de excepciones personalizadas para el sistema PortAventura ERP
Siguiendo la jerarquía OOP con excepción base y subclases especializadas
"""

class PortAventuraException(Exception):
    """Excepción base del sistema"""
    pass

class AforoCompletoError(PortAventuraException):
    """Se lanza cuando un alojamiento o atracción está a capacidad máxima"""
    pass

class SaldoInsuficienteError(PortAventuraException):
    """Se lanza cuando no hay suficientes fondos para una compra"""
    pass

class UsuarioNoEncontradoError(PortAventuraException):
    """Se lanza cuando un usuario no existe en la BD"""
    pass

class EmailDuplicadoError(PortAventuraException):
    """Se lanza cuando se intenta registrar un email ya existente"""
    pass

class ContraseñaInvalidaError(PortAventuraException):
    """Se lanza cuando las credenciales no son válidas"""
    pass

class VerificacionePendienteError(PortAventuraException):
    """Se lanza cuando el usuario no ha verificado su email"""
    pass

class AtraccionAveriadaError(PortAventuraException):
    """Se lanza cuando se intenta usar una atracción que no está operativa"""
    pass

class AlturaInvalidaError(PortAventuraException):
    """Se lanza cuando el usuario no cumple requisitos mínimos de altura"""
    pass

class InventarioInsuficienteError(PortAventuraException):
    """Se lanza cuando no hay stock suficiente"""
    pass

class PermisoDenegadoError(PortAventuraException):
    """Se lanza cuando un usuario no tiene permisos para una acción"""
    pass

class ReservaConflictoError(PortAventuraException):
    """Se lanza cuando hay conflicto en las fechas de reserva"""
    pass

class BaseDatosError(PortAventuraException):
    """Se lanza cuando hay error en operaciones de BD"""
    pass

class DatosInvalidosError(PortAventuraException):
    """Se lanza cuando los datos introducidos no son válidos"""
    pass

class TareaMantenimientoError(PortAventuraException):
    """Se lanza cuando hay error en gestión de tareas"""
    pass
