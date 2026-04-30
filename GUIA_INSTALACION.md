# GUÍA DE INSTALACIÓN Y USO RÁPIDO

## SmartPark Pro - PortAventura ERP System

---

## 📋 Requisitos Previos

- **Python**: 3.10 o superior
- **Sistema Operativo**: Windows, macOS o Linux
- **Espacio en Disco**: ~50 MB (incluyendo dependencias)
- **Conexión a Internet**: Para instalación inicial

---

## 🚀 Instalación Rápida

### Paso 1: Abrir Terminal/Consola

**Windows**: 
- Click derecho en la carpeta → "Abrir terminal aquí" O
- CMD/PowerShell → `cd "ruta/a/PortAventura"`

**Linux/Mac**:
```bash
cd ~/Desktop/"PROYECTO PARQUE TEMATICO"/PortAventura
```

### Paso 2: Crear Entorno Virtual

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

**Verificación**: En la terminal debe aparecer `(venv)` al inicio

### Paso 3: Instalar Dependencias

```bash
pip install -r requirements.txt
```

Esperar a que se complete la instalación.

### Paso 4: Ejecutar la Aplicación

```bash
python main.py
```

¡La ventana de PortAventura debe abrirse! 🎢

---

## 👥 Usuarios de Prueba para Acceso

### Opción 1: Login Directo

Usar la pestaña "Iniciar Sesión" con:

| Email | Contraseña | Rol |
|-------|-----------|-----|
| `admin@portaventura.com` | `admin123` | Administrador |
| `juan@example.com` | `cliente123` | Cliente |
| `maria@example.com` | `worker123` | Trabajador |

**IMPORTANTE**: Las contraseñas en texto plano solo son para datos de prueba.

### Opción 2: Registrarse Como Nuevo Usuario

1. Click en pestaña "Registrarse"
2. Completar formulario:
   - Nombre: Tu nombre
   - Apellido: Tu apellido
   - Email: Tu correo (ej: tu_email@example.com)
   - Teléfono: 123456789
   - Contraseña: Debe incluir:
     - Mínimo 8 caracteres
     - 1 mayúscula
     - 1 minúscula
     - 1 número (ej: `MiPassword123`)
   - Tipo de cuenta: "cliente" o "trabajador"

3. Se mostrará un código de verificación en los logs (desarrollo)

4. Ir a pestaña "Verificar Código"
   - Email: El que acabas de registrar
   - Código: El que aparece en el mensaje anterior

5. Click "Verificar" y luego "Iniciar Sesión"

---

## 🎮 Funcionalidades por Rol

### 👨‍💼 ADMINISTRADOR

**Acceso con**: `admin@portaventura.com` / `admin123`

**Funciones**:
- **Dashboard**: Ver estadísticas en tiempo real
  - Ingresos del día por tipo
  - Tickets vendidos
  - Ocupación de hoteles
  
- **Trabajadores**: Gestionar empleados
  - Ver lista de trabajadores
  - Crear nuevos (botón disponible)
  - Generar nóminas
  
- **Atracciones**: Controlar estado
  - Ver todas las atracciones
  - Filtrar por estado (operativa, mantenimiento, etc.)
  - Visualizar ocupación
  
- **Inventario**: Gestión de stock
  - Ver inventario actual
  - Alertas de stock bajo
  - Categorías: alimentos, bebidas, mercancia, limpieza
  
- **Reportes**: Análisis y estadísticas
  - Reporte diario
  - Reporte mensual
  - Análisis de ocupación
  - Ingresos por zona
  
- **Eventos**: Monitorear incidencias
  - Eventos del sistema generados
  - Nivel de gravedad
  - Zonas afectadas
  
- **Configuración**: Ajustes del sistema
  - Backup de datos
  - Ver logs
  - Cambiar contraseña

---

### 👷 TRABAJADOR

**Acceso con**: `maria@example.com` / `worker123`

**Funciones**:
- **Mis Tareas**: Ver y completar tareas asignadas
  - Tareas pendientes
  - Tareas en progreso
  - Double-click para iniciar/completar
  - Estados: pendiente → en_progreso → completada
  
- **Atracciones**: Ver atracciones bajo su responsabilidad
  - Nombre y zona
  - Estado actual
  - Capacidad
  
- **Horario**: Información de turno
  - Empleado #
  - Departamento
  - Especialidad
  - Nivel de certificación
  - Salario mensual
  
- **Perfil**: Datos personales
  - Información de contacto
  - Cambiar contraseña

---

### 👤 CLIENTE

**Acceso con**: `juan@example.com` / `cliente123`

**Funciones**:

#### 1. 🎫 Compra de Entradas
- Seleccionar tipo de entrada:
  - Diaria (€35.00)
  - 2 días (€60.00)
  - Anual (€200.00)
  - Grupo (€25.00 por persona)
- Seleccionar fecha de uso
- Click "Comprar Entrada"
- Se muestra código único (ej: PA12AB34CD)

#### 2. 🏨 Reserva de Hoteles
- Seleccionar alojamiento disponible
- Ingresar fechas de entrada y salida
- Indicar número de huéspedes
- Click "Reservar Ahora"
- Confirmación con precio total

#### 3. 🍽️ Reserva de Restaurantes
- Seleccionar restaurante
- Seleccionar fecha y hora
- Indicar número de personas
- Click "Reservar"
- Confirmación inmediata

#### 4. 🎭 Entradas de Teatro
- Ver espectáculos disponibles
- Información de precios y horarios
- (Compra implementada en backend)

#### 5. 👤 Mi Perfil
- Ver datos personales
- Verificar puntos de fidelización
- Cambiar contraseña
- Histórico de reservas

---

## 📊 Estructura de Datos

### Atracciones Disponibles

| Nombre | Zona | Tipo | Alt. Min | Capacidad |
|--------|------|------|----------|-----------|
| BueBo | Mediterranean | Mecánica | 130cm | 24 |
| Tutuki Splash | Mediterranean | Acuática | 90cm | 18 |
| SésamoAventura | SésamoAventura | Infantil | 0cm | 30 |
| Shambhala | China | Mecánica | 140cm | 20 |

### Hoteles Disponibles

| Nombre | Tipo | Capacidad | Precio/Noche |
|--------|------|-----------|-------------|
| Hotel PortAventura | Hotel | 200 | €150.00 |
| Bungalow Rural | Bungalow | 50 | €80.00 |
| Apartamentos Deluxe | Apartamento | 100 | €120.00 |

### Restaurantes Disponibles

| Nombre | Zona | Capacidad | Precio Medio |
|--------|------|-----------|------------|
| El Fuerte del Oeste | Far West | 100 | €25.50 |
| Restaurante Chino | China | 80 | €20.00 |
| Café Mediterranean | Mediterranean | 50 | €15.00 |

### Teatros

| Nombre | Zona | Tipo | Precio | Horarios |
|--------|------|------|--------|----------|
| Teatro Legendario | Mediterranean | Magia | €18.00 | 16:00, 18:00, 20:00 |
| Show de Acción Pirata | Far West | Acción | €16.00 | 15:00, 17:00, 19:00 |

---

## 🔍 Flujo de Ejemplo: Compra de Entrada + Reserva Hotel

1. **Login** como Cliente
2. **Pestaña "Entradas"**:
   - Tipo: Seleccionar "diaria"
   - Fecha: Dejar hoy (o cambiar)
   - Click "Comprar Entrada"
   - ✅ Resultado: Código único generado (ej: PAXY12AB)

3. **Pestaña "Hoteles"**:
   - Alojamiento: "Hotel PortAventura"
   - Entrada: Mañana (2024-05-02)
   - Salida: Pasado (2024-05-05)
   - Huéspedes: 2
   - Click "Reservar Ahora"
   - ✅ Confirmación con total: €450.00 (3 noches × €150)

4. **Pestaña "Mis Reservas"**:
   - Ver ambas reservas registradas

---

## 📁 Archivos Generados Automáticamente

Al usar la aplicación se crean:

```
logs/
├── portaventura_20240501.log    # Log del día 1
├── portaventura_20240502.log    # Log del día 2
└── ...

data/
└── portaventura.db              # Base de datos SQLite
    ├── Tabla usuarios
    ├── Tabla entradas
    ├── Tabla reservas_alojamiento
    └── ... (12 tablas total)
```

### Ver Logs

```bash
# Windows - En tiempo real
type logs\portaventura_*.log

# Linux/Mac - En tiempo real
tail -f logs/portaventura_*.log
```

Los logs muestran:
- Login/Logout de usuarios
- Creación de entradas y reservas
- Códigos de verificación de email
- Errores y excepciones capturadas
- Eventos aleatorios generados

---

## 🛠️ Troubleshooting

### Problema: "ModuleNotFoundError: No module named 'tkinter'"

**Solución**:
```bash
# Ubuntu/Debian
sudo apt-get install python3-tk

# macOS
brew install python-tk@3.10

# Windows - Reinstalar Python marcando "tcl/tk and IDLE"
```

### Problema: "No module named 'src'"

**Solución**: Asegurar estar en la carpeta correcta:
```bash
cd "ruta/a/PortAventura"
python main.py
```

### Problema: Base de datos vacía o corrupta

**Solución**:
```bash
# Eliminar BD corrupta
rm data/portaventura.db

# Ejecutar main.py - se recrea automáticamente
python main.py
```

### Problema: Contraseña olvidada

**Solución**: Registrarse como nuevo usuario

### Problema: Email de verificación no recibido

**En desarrollo**: El código aparece en los logs:
```bash
tail -f logs/portaventura_*.log | grep "Código de verificación"
```

---

## 📞 Información de Desarrollo

### Zonas Disponibles en Reportes
- Mediterranean
- Far West
- China
- SésamoAventura
- FantasiaLand

### Estados de Atracciones
- operativa
- mantenimiento
- cerrada
- averiada

### Estados de Entradas
- activa
- usada
- caducada
- anulada

### Departamentos de Trabajadores
- mantenimiento
- limpieza
- taquilla
- seguridad
- gerencia

### Prioridades de Tareas
- baja
- normal
- alta
- critica

---

## ✅ Checklist de Funcionalidades

- [x] Login y Registro con verificación email
- [x] Tres roles de usuario con permisos diferenciados
- [x] Compra de entradas con código único
- [x] Cálculo automático de IVA (21%)
- [x] Reserva de hoteles
- [x] Reserva de restaurantes
- [x] Reserva de teatros
- [x] Dashboard de administrador
- [x] Gestión de trabajadores y nóminas
- [x] Gestión de atracciones
- [x] Control de inventario
- [x] Sistema de eventos aleatorios
- [x] Logging centralizado
- [x] Base de datos con 12+ tablas
- [x] Validaciones en múltiples capas
- [x] Excepciones personalizadas
- [x] Transacciones ACID en BD
- [x] Interfaz profesional con Tkinter

---

## 🎓 Aspectos Educativos Destacados

### Programación Orientada a Objetos
- Herencia (Usuario → Cliente, Trabajador, Admin)
- Polimorfismo (serialize(), validar(), realizar_mantenimiento())
- Encapsulamiento (atributos privados con _)
- Abstracción (clases abstractas)

### Arquitectura Limpia
- Separación de capas (GUI, Services, Entities, DB)
- Principio SOLID
- Patrones de diseño (Singleton, MVC)

### Base de Datos
- Diseño relacional normalizado
- JOINs complejos
- GROUP BY y funciones de agregado
- Índices para optimización
- Constraints para integridad

### Seguridad
- Hash de contraseñas con PBKDF2
- Sin hardcoding de credenciales
- Validación de entrada
- Transacciones seguras

---

## 📞 Soporte

Para reportar bugs o cuestiones técnicas:

1. Revisar logs en `logs/`
2. Verificar campos de entrada
3. Comprobar conexión BD
4. Consultar MEMORIA_TECNICA.md para arquitectura

---

## 🎉 ¡A Disfrutar!

SmartPark Pro está listo para usar. 

**Buena suerte con el proyecto** 🚀🎢

---

*Última actualización: Mayo 2026*
*Para: Instituto Tecnológico Granda - Programación*
