"""
Módulo de entidades del sistema - Herencia y Polimorfismo
Implementa la jerarquía de clases con abstracción y métodos polimórficos
"""

from abc import ABC, abstractmethod
from datetime import datetime
from src.database import db_manager
from src.logger import logger_instance
from src.exceptions import DatosInvalidosError, PermisoDenegadoError

class Entidad(ABC):
    """Clase abstracta base para todas las entidades"""
    
    def __init__(self, id_entidad, nombre):
        self._id = id_entidad
        self._nombre = nombre
        self._fecha_creacion = datetime.now()
    
    @property
    def id(self):
        return self._id
    
    @property
    def nombre(self):
        return self._nombre
    
    @abstractmethod
    def serialize(self):
        """Retorna representación serializable de la entidad"""
        pass
    
    @abstractmethod
    def validar(self):
        """Valida los datos de la entidad"""
        pass


class Usuario(Entidad):
    """Clase base para usuarios del sistema"""
    
    def __init__(self, id_usuario, nombre, apellido, email, rol, telefono=None):
        super().__init__(id_usuario, f"{nombre} {apellido}")
        self._apellido = apellido
        self._email = email
        self._rol = rol
        self._telefono = telefono
        self._activo = True
    
    @property
    def apellido(self):
        return self._apellido
    
    @property
    def email(self):
        return self._email
    
    @property
    def rol(self):
        return self._rol
    
    @property
    def telefono(self):
        return self._telefono
    
    def validar(self):
        """Valida datos básicos del usuario"""
        if not self._nombre or not self._apellido:
            raise DatosInvalidosError("Nombre y apellido requeridos")
        if not self._email or '@' not in self._email:
            raise DatosInvalidosError("Email inválido")
        if self._rol not in ['cliente', 'trabajador', 'administrador']:
            raise DatosInvalidosError("Rol inválido")
        return True
    
    def serialize(self):
        """Serializa el usuario"""
        return {
            'id_usuario': self._id,
            'nombre': self._nombre,
            'email': self._email,
            'rol': self._rol,
            'telefono': self._telefono,
            'activo': self._activo
        }
    
    def desactivar(self):
        """Desactiva la cuenta del usuario"""
        self._activo = False
        query = "UPDATE usuarios SET activo = 0 WHERE id_usuario = ?"
        db_manager.execute_update(query, (self._id,))
        logger_instance.info(f"Usuario {self._id} desactivado")


class Cliente(Usuario):
    """Representa un cliente del parque"""
    
    def __init__(self, id_usuario, nombre, apellido, email, telefono, 
                 documento_identidad, fecha_nacimiento=None, puntos=0):
        super().__init__(id_usuario, nombre, apellido, email, 'cliente', telefono)
        self._documento_identidad = documento_identidad
        self._fecha_nacimiento = fecha_nacimiento
        self._puntos_fidelizacion = puntos
        self._reservas = []
        self._entradas = []
    
    @property
    def documento_identidad(self):
        return self._documento_identidad
    
    @property
    def puntos_fidelizacion(self):
        return self._puntos_fidelizacion
    
    def validar(self):
        """Valida datos específicos del cliente"""
        super().validar()
        if not self._documento_identidad:
            raise DatosInvalidosError("Documento de identidad requerido")
        return True
    
    def agregar_puntos(self, cantidad):
        """Añade puntos de fidelización"""
        if cantidad <= 0:
            raise DatosInvalidosError("Cantidad de puntos debe ser positiva")
        self._puntos_fidelizacion += cantidad
        logger_instance.info(f"Cliente {self._id} añadió {cantidad} puntos")
    
    def canjear_puntos(self, cantidad):
        """Canjea puntos si dispone de suficientes"""
        if cantidad > self._puntos_fidelizacion:
            raise DatosInvalidosError("Puntos insuficientes")
        self._puntos_fidelizacion -= cantidad
        logger_instance.info(f"Cliente {self._id} canjeó {cantidad} puntos")
        return True
    
    def serialize(self):
        """Serializa datos del cliente"""
        data = super().serialize()
        data.update({
            'documento_identidad': self._documento_identidad,
            'puntos_fidelizacion': self._puntos_fidelizacion,
            'fecha_nacimiento': str(self._fecha_nacimiento) if self._fecha_nacimiento else None
        })
        return data


class Trabajador(Usuario):
    """Representa un trabajador/empleado del parque"""
    
    def __init__(self, id_usuario, nombre, apellido, email, telefono,
                 numero_empleado, departamento, salario, especialidad=None, nivel_certificacion=1):
        super().__init__(id_usuario, nombre, apellido, email, 'trabajador', telefono)
        self._numero_empleado = numero_empleado
        self._departamento = departamento
        self._salario = salario
        self._especialidad = especialidad
        self._nivel_certificacion = nivel_certificacion
        self._tareas_asignadas = []
        self._horas_trabajadas = 0
    
    @property
    def numero_empleado(self):
        return self._numero_empleado
    
    @property
    def departamento(self):
        return self._departamento
    
    @property
    def salario(self):
        return self._salario
    
    @property
    def nivel_certificacion(self):
        return self._nivel_certificacion
    
    def validar(self):
        """Valida datos específicos del trabajador"""
        super().validar()
        if not self._numero_empleado:
            raise DatosInvalidosError("Número de empleado requerido")
        if self._salario <= 0:
            raise DatosInvalidosError("Salario debe ser positivo")
        departamentos_validos = ['mantenimiento', 'limpieza', 'taquilla', 'seguridad', 'gerencia']
        if self._departamento not in departamentos_validos:
            raise DatosInvalidosError(f"Departamento inválido")
        return True
    
    def asignar_tarea(self, tarea):
        """Asigna una tarea de mantenimiento al trabajador"""
        self._tareas_asignadas.append(tarea)
        logger_instance.info(f"Tarea asignada a trabajador {self._id}")
    
    def registrar_horas(self, horas):
        """Registra horas de trabajo"""
        if horas <= 0:
            raise DatosInvalidosError("Las horas deben ser positivas")
        self._horas_trabajadas += horas
        logger_instance.info(f"Trabajador {self._id} registró {horas} horas")
    
    def promover(self, nuevo_nivel):
        """Asciende al trabajador de nivel de certificación"""
        if nuevo_nivel <= self._nivel_certificacion:
            raise DatosInvalidosError("El nuevo nivel debe ser mayor")
        self._nivel_certificacion = nuevo_nivel
        logger_instance.info(f"Trabajador {self._id} ascendido a nivel {nuevo_nivel}")
    
    def serialize(self):
        """Serializa datos del trabajador"""
        data = super().serialize()
        data.update({
            'numero_empleado': self._numero_empleado,
            'departamento': self._departamento,
            'salario': self._salario,
            'especialidad': self._especialidad,
            'nivel_certificacion': self._nivel_certificacion,
            'tareas_asignadas': len(self._tareas_asignadas)
        })
        return data


class Administrador(Usuario):
    """Representa un administrador del sistema"""
    
    def __init__(self, id_usuario, nombre, apellido, email, telefono):
        super().__init__(id_usuario, nombre, apellido, email, 'administrador', telefono)
        self._permisos = self._inicializar_permisos()
    
    def _inicializar_permisos(self):
        """Define permisos del administrador"""
        return {
            'gestionar_usuarios': True,
            'gestionar_trabajadores': True,
            'gestionar_atracciones': True,
            'gestionar_inventario': True,
            'generar_reportes': True,
            'ver_logs': True,
            'configurar_sistema': True,
            'gestionar_mantenimiento': True
        }
    
    def validar(self):
        """Valida datos del administrador"""
        super().validar()
        return True
    
    def verificar_permiso(self, permiso):
        """Verifica si el admin tiene un permiso específico"""
        return self._permisos.get(permiso, False)
    
    def otorgar_permiso(self, permiso):
        """Otorga un nuevo permiso"""
        self._permisos[permiso] = True
        logger_instance.info(f"Permiso '{permiso}' otorgado al admin {self._id}")
    
    def revocar_permiso(self, permiso):
        """Revoca un permiso"""
        self._permisos[permiso] = False
        logger_instance.info(f"Permiso '{permiso}' revocado del admin {self._id}")
    
    def serialize(self):
        """Serializa datos del administrador"""
        data = super().serialize()
        data['permisos'] = self._permisos
        return data


class Atraccion(ABC):
    """Clase abstracta base para atracciones"""
    
    def __init__(self, id_atraccion, nombre, zona, capacidad, altura_minima=0):
        self._id = id_atraccion
        self._nombre = nombre
        self._zona = zona
        self._capacidad = capacidad
        self._altura_minima = altura_minima
        self._estado = 'operativa'
        self._ocupacion_actual = 0
        self._ingresos = 0.0
    
    @property
    def id(self):
        return self._id
    
    @property
    def nombre(self):
        return self._nombre
    
    @property
    def estado(self):
        return self._estado
    
    @property
    def ocupacion_actual(self):
        return self._ocupacion_actual
    
    @property
    def ingresos(self):
        return self._ingresos
    
    def puede_usar(self, altura_cm):
        """Verifica si usuario puede usar la atracción"""
        if altura_cm < self._altura_minima:
            return False, f"Altura mínima: {self._altura_minima}cm"
        if self._estado != 'operativa':
            return False, f"Atracción no operativa: {self._estado}"
        if self._ocupacion_actual >= self._capacidad:
            return False, "Aforo completo"
        return True, "Puede usar"
    
    def registrar_uso(self, precio):
        """Registra un uso de la atracción y ingreso"""
        if self._ocupacion_actual < self._capacidad:
            self._ocupacion_actual += 1
            self._ingresos += precio
            return True
        return False
    
    def liberar_espacio(self, cantidad=1):
        """Libera espacio en la atracción"""
        self._ocupacion_actual = max(0, self._ocupacion_actual - cantidad)
    
    @abstractmethod
    def realizar_mantenimiento(self, tipo):
        """Método abstracto para mantenimiento específico"""
        pass
    
    def serialize(self):
        return {
            'id': self._id,
            'nombre': self._nombre,
            'zona': self._zona,
            'estado': self._estado,
            'ocupacion': f"{self._ocupacion_actual}/{self._capacidad}",
            'ingresos': self._ingresos
        }


class AtraccionMecanica(Atraccion):
    """Atracción tipo montaña rusa o similar"""
    
    def __init__(self, id_atraccion, nombre, zona, capacidad, altura_minima, 
                 velocidad_maxima=0, tipo_frenos='hidraulico'):
        super().__init__(id_atraccion, nombre, zona, capacidad, altura_minima)
        self._velocidad_maxima = velocidad_maxima
        self._tipo_frenos = tipo_frenos
        self._estado_frenos = 'optimo'
        self._ciclos_operacion = 0
    
    def realizar_mantenimiento(self, tipo):
        """Realiza mantenimiento específico de atracciones mecánicas"""
        if tipo == 'revision_frenos':
            self._estado_frenos = 'optimo'
            logger_instance.info(f"Frenos de {self._nombre} revisados")
        elif tipo == 'lubricacion':
            logger_instance.info(f"{self._nombre} lubricada")
        elif tipo == 'inspeccion_general':
            self._ciclos_operacion = 0
            logger_instance.info(f"Inspección general completada en {self._nombre}")


class AtraccionAcuatica(Atraccion):
    """Atracción tipo tobogán o piscina con olas"""
    
    def __init__(self, id_atraccion, nombre, zona, capacidad, altura_minima,
                 profundidad_max=3.0, temperatura_ideal=27):
        super().__init__(id_atraccion, nombre, zona, capacidad, altura_minima)
        self._profundidad_max = profundidad_max
        self._temperatura_actual = temperatura_ideal
        self._temperatura_ideal = temperatura_ideal
        self._sistema_filtrado = 'operativo'
    
    def realizar_mantenimiento(self, tipo):
        """Realiza mantenimiento específico de atracciones acuáticas"""
        if tipo == 'cambio_agua':
            logger_instance.info(f"Agua de {self._nombre} fue cambiada")
        elif tipo == 'limpieza_filtros':
            self._sistema_filtrado = 'operativo'
            logger_instance.info(f"Filtros de {self._nombre} limpiados")
        elif tipo == 'revision_temperatura':
            logger_instance.info(f"Sistema de temperatura de {self._nombre} revisado")
    
    def ajustar_temperatura(self, nueva_temp):
        """Ajusta la temperatura del agua"""
        self._temperatura_actual = nueva_temp
        logger_instance.info(f"Temperatura de {self._nombre} ajustada a {nueva_temp}°C")
