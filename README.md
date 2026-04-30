# SmartPark Pro - ERP para PortAventura

## Sistema de Gestión de Recursos Empresariales para Parques Temáticos

![PortAventura](https://img.shields.io/badge/Tema-PortAventura-FF6B35?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge)
![SQLite](https://img.shields.io/badge/Base%20Datos-SQLite3-003B57?style=for-the-badge)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-blue?style=for-the-badge)

---

## 📋 Descripción del Proyecto

**SmartPark Pro** es un sistema integral de gestión empresarial (ERP) diseñado específicamente para parques temáticos. El sistema implementa una arquitectura limpia y modular que permite gestionar:

- **Gestión de Atracciones**: Control de estado, capacidad, ingresos
- **Módulo de RRHH**: Gestión de empleados, departamentos, nóminas
- **Taquilla**: Venta de entradas con generación de códigos únicos
- **Logística**: Control de inventario para tiendas y restaurantes
- **Reservas**: Hoteles, restaurantes y espectáculos teatrales
- **Reportes**: Análisis de ingresos, ocupación y eventos del sistema
- **Autenticación**: Sistema de login con verificación de email

---

## 🏗️ Arquitectura del Sistema

### Capas Implementadas

```
┌─────────────────────────────────────────┐
│         GUI (Tkinter - MVC)             │
│  ┌──────────────────────────────────┐   │
│  │ Login │ Admin │ Worker │ Client  │   │
│  └──────────────────────────────────┘   │
├─────────────────────────────────────────┤
│     Servicios de Negocio (Services)     │
│  ├─ TiqueteriaService                   │
│  ├─ ReservasService                     │
│  ├─ InventarioService                   │
│  ├─ MantenimientoService                │
│  └─ EventosService                      │
├─────────────────────────────────────────┤
│    Entidades (Entities - POO)           │
│  ├─ Entidad (Abstract)                  │
│  ├─ Usuario, Cliente, Trabajador, Admin │
│  ├─ Atracción, AtraccionMecanica        │
│  └─ AtraccionAcuatica                   │
├─────────────────────────────────────────┤
│  Autenticación & Persistencia           │
│  ├─ AuthenticationManager               │
│  ├─ DatabaseManager (Singleton)         │
│  └─ Logging System                      │
├─────────────────────────────────────────┤
│     SQLite 3 - Base de Datos            │
│  12 Tablas relacionadas con índices     │
└─────────────────────────────────────────┘
```

---

## 🗂️ Estructura de Directorios

```
PortAventura/
├── main.py                          # Punto de entrada
├── requirements.txt                 # Dependencias
├── README.md                        # Este archivo
│
├── data/
│   ├── portaventura.db             # Base de datos SQLite
│   └── portaventura_schema.sql     # Script SQL inicial
│
├── logs/
│   └── portaventura_YYYYMMDD.log   # Logs del sistema
│
└── src/
    ├── __init__.py
    ├── config.py                    # Configuración global
    ├── exceptions.py                # Excepciones personalizadas (19 claases)
    ├── logger.py                    # Sistema de logging
    ├── database.py                  # DatabaseManager (Singleton)
    ├── authentication.py            # AuthenticationManager
    ├── entities.py                  # Clases con herencia y polimorfismo
    ├── services.py                  # Lógica de negocio
    │
    └── gui/
        ├── __init__.py
        ├── login_window.py          # Login y Registro con verificación
        ├── admin_panel.py           # Panel de Administrador
        ├── worker_panel.py          # Panel de Trabajador
        └── client_panel.py          # Panel de Cliente
```

---

## 💾 Base de Datos

### Tablas Principales (12 tablas)

| Tabla | Descripción |
|-------|-------------|
| **usuarios** | Registro central de usuarios del sistema |
| **trabajadores** | Información de empleados (extensión de usuarios) |
| **clientes** | Información de clientes (extensión de usuarios) |
| **atracciones** | Atracciones del parque con estado y ocupación |
| **entradas** | Tickets vendidos a clientes |
| **alojamientos** | Hoteles, bungalos, apartamentos del parque |
| **reservas_alojamiento** | Reservas de alojamiento con precios |
| **restaurantes** | Restaurantes y cafeterías del parque |
| **reservas_restaurante** | Reservas de mesas en restaurantes |
| **teatros** | Espectáculos y shows del parque |
| **entradas_teatro** | Entradas vendidas para teatros |
| **inventario** | Control de stock de artículos |
| **tareas_mantenimiento** | Tareas de mantenimiento de atracciones |
| **eventos_sistema** | Registro de eventos aleatorios |
| **nominas** | Nóminas de empleados |
| **reportes** | Reportes diarios del sistema |

### Relaciones y Constraints

- **Foreign Keys**: Referencias entre tablas para integridad referencial
- **Índices**: Optimización en búsquedas frecuentes
- **Check Constraints**: Validación de valores en campos específicos
- **Unique Constraints**: Garantizar unicidad de datos clave

---

## 👥 Roles de Usuario

### 1. **Administrador**
- Dashboard con estadísticas en tiempo real
- Gestión completa de trabajadores y nóminas
- Control de atracciones y mantenimiento
- Gestión de inventario
- Generación de reportes avanzados
- Visualización de eventos del sistema
- Configuración del sistema

### 2. **Trabajador**
- Visualización de tareas asignadas
- Actualización del estado de tareas (Pendiente → En Progreso → Completada)
- Información de atracciones bajo su responsabilidad
- Horario de trabajo personalizado
- Historial de tareas completadas
- Gestión de puntos de especialización

### 3. **Cliente**
- Compra de entradas (diaria, 2 días, anual, grupo)
- Reserva de alojamientos con disponibilidad
- Reserva de restaurantes con horarios
- Compra de entradas de teatro
- Sistema de puntos de fidelización
- Visualización de todas sus reservas
- Gestión de perfil personal

---

## 🔐 Sistema de Autenticación

### Características
- **Hash de Contraseñas**: PBKDF2 con SHA-256
- **Validación de Email**: Expresión regular para formato válido
- **Requisitos de Contraseña**:
  - Mínimo 8 caracteres
  - Al menos una mayúscula
  - Al menos una minúscula
  - Al menos un dígito

- **Verificación de Email**: 
  - Código OTP de 6 dígitos generado automáticamente
  - Sistema de logging para envío (desarrollo)
  - Implementación SMTP lista para producción

---

## 🚀 Instalación y Uso

### Requerimientos
- Python 3.10 o superior
- pip (gestor de paquetes)

### Pasos de Instalación

1. **Clonar el repositorio**
   ```bash
   cd "your_path/PortAventura"
   ```

2. **Crear entorno virtual**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación**
   ```bash
   python main.py
   ```

### Usuarios de Prueba

| Email | Contraseña | Rol |
|-------|-----------|-----|
| admin@portaventura.com | admin123 | Administrador |
| juan@example.com | cliente123 | Cliente |
| maria@example.com | worker123 | Trabajador |
| carlos@example.com | worker456 | Trabajador |

**Nota**: En la pantalla de registro, el código de verificación se muestra en los logs durante el desarrollo.

---

## 🏢 Zonificación del Parque

El sistema maneja 5 zonas tema:

1. **Mediterranean** - Zona mediterránea clásica
2. **Far West** - Temática del Lejano Oeste
3. **China** - Temática oriental
4. **SésamoAventura** - Zona infantil
5. **FantasiaLand** - Zona de fantasía y magia

---

## 📊 Módulos Principales

### TiqueteriaService
```python
- generar_codigo_entrada()      # Código único para entrada
- calcular_precio_con_iva()     # Cálculo de precios
- vender_entrada()              # Venta de entrada
- vender_entrada_teatro()       # Venta de entrada de teatro
```

### ReservasService
```python
- reservar_alojamiento()        # Reserva de hotel
- reservar_restaurante()        # Reserva de restaurante
- cancelar_reserva()            # Cancelación de reservas
```

### InventarioService
```python
- actualizar_stock()            # Actualización de cantidad
- obtener_articulos_bajo_minimo()  # Artículos con stock bajo
```

### MantenimientoService
```python
- crear_tarea_mantenimiento()   # Crear nueva tarea
- asignar_tarea_trabajador()    # Asignar a persona
- completar_tarea()             # Marcar como completada
- obtener_tareas_pendientes()   # Tareas sin completar
```

### EventosService
```python
- generar_evento_aleatorio()    # Genera evento aleatorio
- tipos de eventos: fallo mecánico, clima adverso, etc.
```

---

## 🎓 Conceptos OOP Implementados

### 1. **Herencia**
```
Entidad (Abstract)
├── Usuario
│   ├── Cliente
│   ├── Trabajador
│   └── Administrador
└── Atraccion (Abstract)
    ├── AtraccionMecanica
    └── AtraccionAcuatica
```

### 2. **Polimorfismo**
- Método abstracto `serialize()` implementado en cada clase
- Método abstracto `validar()` con lógica específica
- Método abstracto `realizar_mantenimiento()` según tipo

### 3. **Encapsulamiento**
- Atributos privados con underscore (_nombre, _email)
- Propiedades @property para acceso seguro
- Métodos de validación integrada

### 4. **Abstracción**
- Clases abstractas (ABC) con métodos abstractos
- Interfaz clara en DatabaseManager singleton
- Servicios encapsulados con responsabilidad única

---

## 📝 Patrones de Diseño

### Singleton
```python
class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
```

### MVC (GUI)
- **Model**: Entidades y Services
- **View**: Tkinter Frames y widgets
- **Controller**: Event handlers en los Panels

### Context Manager (Conexiones BD)
```python
@contextmanager
def get_connection(self):
    # Gestión segura de conexiones
```

---

## 🔍 Validación y Seguridad

### Validaciones Implementadas
- ✅ Validación de email (regex)
- ✅ Validación de contraseña (requisitos mínimos)
- ✅ Validación de datos numéricos
- ✅ Validación de fechas
- ✅ Verificación de stock disponible
- ✅ Validación de aforo en atracciones
- ✅ Validación de requisitos de altura

### Excepciones Personalizadas (19 tipos)
- `AforoCompletoError`
- `SaldoInsuficienteError`
- `UsuarioNoEncontradoError`
- `EmailDuplicadoError`
- `ContraseñaInvalidaError`
- `VerificacionePendienteError`
- `AtraccionAveriadaError`
- `InventarioInsuficienteError`
- `PermisoDenegadoError`
- Y más...

---

## 📊 Estructura de Datos Avanzadas

- **Diccionarios Anidados**: Configuración de parque
- **Sets**: Validación de zonas únicas
- **Listas**: Tareas, trabajadores, atracciones
- **Algoritmos**: Ordenamiento por fecha/prioridad
- **Búsquedas**: Filtrado de datos por criterios

---

## 🎯 Flujo de Datos - Ejemplo

### Venta de Entrada (Desde GUI a BD)

1. **Usuario hace click** → Cliente presiona "Comprar Entrada"
2. **Validación GUI** → Verifica campos rellenados
3. **Llamada Service** → `TiqueteriaService.vender_entrada()`
4. **Cálculo Lógica** → Precio + IVA, genera código único
5. **Transacción BD** → `INSERT INTO entradas (...)`
6. **Logging** → Registro en archivo log
7. **Respuesta GUI** → Messagebox con confirmación y código

---

## 📈 Reportes Disponibles

- Dashboard con KPIs en tiempo real
- Reporte diario de ingresos
- Reporte mensual consolidado
- Análisis de ocupación por zona
- Desempeño de atracciones
- Stock bajo para inventario
- Eventos del sistema y alertas

---

## 🐛 Manejo de Errores

Todos los módulos incluyen:
- Try/except con excepciones específicas
- Logging automático de errores
- Mensajes de error claros para el usuario
- Recovery de fallos de BD
- Validación preventiva

---

## 📱 Interfaz de Usuario

### Temas de Color
- **Primario**: #FF6B35 (Naranja PortAventura)
- **Secundario**: #00A9CE (Azul)
- **Success**: #28A745
- **Danger**: #DC3545
- **Warning**: #FFC107

### Componentes GUI
- Ventanas con Notebook (tabs)
- TreeView para tablas
- Combobox para selecciones
- Entry para inputs
- Button para acciones
- MessageBox para confirmaciones

---

## 🔄 Eventos Aleatorios

Sistema que genera eventos creíbles:

```
Fallo Mecánico (5%) → Atracción pasa a "mantenimiento"
Clima Adverso (10%) → Afecta operaciones
Accidente Menor (2%) → Genera tarea urgente
Aglomeración (15%) → Alerta de capacidad
Personal Ausente (3%) → Requiere cobertura
```

---

## 📚 Dependencias

```
python-dotenv==1.0.0  # Configuración de variables de entorno
Pillow==10.0.0        # Procesamiento de imágenes (futuro)
```

**Librerías estándar utilizadas**:
- tkinter (GUI)
- sqlite3 (Base de datos)
- logging (Logging del sistema)
- threading (Eventos en background)
- hashlib (Hash de contraseñas)
- datetime (Gestión de fechas)
- random (Eventos aleatorios)

---

## 🚦 Ejecución y Pruebas

### Inicializar Base de Datos
La BD se crea automáticamente en la primera ejecución con:
- Esquema completo
- 10+ registros de prueba por tabla
- Índices para optimización

### Línea de Comandos
```bash
# Ejecutar aplicación
python main.py

# Ver logs en tiempo real
tail -f logs/portaventura_*.log
```

---

## 📋 Checklist de Requisitos

### ✅ Requisitos Técnicos
- [x] Python 3.10+
- [x] Tkinter para GUI
- [x] SQLite 3 con 12+ tablas
- [x] Control de versiones Git
- [x] Arquitectura MVC/MVP
- [x] Herencia y Polimorfismo
- [x] Encapsulamiento con atributos privados
- [x] Excepciones personalizadas (19 tipos)
- [x] Logging en archivo .log
- [x] Transacciones en BD
- [x] JOINs y GROUP BY en reportes
- [x] Validación de datos en tiempo real
- [x] Algoritmos de ordenamiento y filtrado
- [x] Generador de eventos aleatorios

### ✅ Módulos Implementados
- [x] Administrativo (RRHH, mantenimiento)
- [x] Taquilla (venta de entradas, IVA)
- [x] Logística (inventario)
- [x] Reportes (dashboards)
- [x] Hoteles/Alojamientos
- [x] Restaurantes
- [x] Teatros

### ✅ Seguridad
- [x] Hash de contraseñas (PBKDF2)
- [x] Validación de email
- [x] Verificación OTP
- [x] No hardcoding de credenciales
- [x] Gestión segura de conexiones BD

---

## 📞 Soporte Técnico

Para reportar bugs o sugerencias:
1. Revisar logs en `logs/` directory
2. Verificar validación de datos entrada
3. Comprobar integridad de BD

---

## 📄 Licencia

Este proyecto es de código abierto para propósitos educativos.

---

## 👨‍💻 Autor

Desarrollado como proyecto de Instituto Tecnológico Granda - Programación
**Tema**: PortAventura Theme Park ERP System
**Fecha**: 2026

---

## 🎉 Conclusión

SmartPark Pro es un ERP profesional y escalable que demuestra:
- Arquitectura limpia y modular
- POO rigurosa con patrones de diseño
- Gestión segura de datos
- Interfaz de usuario intuitiva
- Logging y manejo de errores robusto
- Código bien documentado y mantenible

¡Listo para usarse en un parque temático! 🎢🎡🎠
