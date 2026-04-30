# MEMORIA TÉCNICA - SmartPark Pro ERP

## 1. Arquitectura General

### Patrón de Diseño: Arquitectura Limpia en Capas

```
┌─────────────────────────────────────────────────────┐
│              PRESENTATION LAYER                     │
│  (GUI - Tkinter with MVC pattern)                   │
│  ├─ Login/Register Windows                         │
│  ├─ Admin Dashboard                                 │
│  ├─ Worker Management Panel                         │
│  └─ Client Reservation Panel                        │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│              APPLICATION LAYER                      │
│  (Services - Business Logic)                        │
│  ├─ TiqueteriaService                              │
│  ├─ ReservasService                                │
│  ├─ InventarioService                              │
│  ├─ MantenimientoService                           │
│  └─ EventosService                                 │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│              DOMAIN LAYER                          │
│  (Entities - Pure Business Objects)                 │
│  ├─ Entity (Abstract Base)                         │
│  ├─ Usuario Hierarchy                              │
│  ├─ Atraccion Hierarchy                            │
│  └─ Value Objects                                  │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│          INFRASTRUCTURE LAYER                       │
│  (Database, Authentication, Logging)               │
│  ├─ DatabaseManager (Singleton)                    │
│  ├─ AuthenticationManager (Singleton)              │
│  ├─ LoggerManager (Singleton)                      │
│  └─ Configuration Manager                          │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│                  DATA LAYER                        │
│            SQLite 3.0 Database                      │
│  (12+ Tables with FK, Indexes, Constraints)        │
└─────────────────────────────────────────────────────┘
```

---

## 2. Flujo de Datos - Casos de Uso Principales

### Caso 1: Venta de Entrada

```
GUI (ClientPanel)
├─ Usuario selecciona tipo de entrada
├─ Introduce fecha de uso
├─ Click en "Comprar Entrada"
│
└─> Validación en GUI
    ├─ ¿Campos completados?
    ├─ ¿Formato de fecha válido?
    └─> Si es válido, llamar a service
        │
        └─> TiqueteriaService.vender_entrada()
            ├─ Obtener precio base de TIPOS_ENTRADA
            ├─ Calcular precio + IVA (21%)
            ├─ Generar código único: PA + 8 caracteres aleatorios
            ├─ Validación de datos
            │
            └─> DatabaseManager.execute_update()
                ├─ INSERT INTO entradas (...)
                ├─ COMMIT en transacción
                └─> Logging: "Entrada vendida: {código}"
                    │
                    └─> Retornar resultado a GUI
                        ├─ Mostrar MessageBox con confirmación
                        ├─ Incluir código único
                        ├─ Actualizar tabla de entradas
                        └─> Escribir en log_parque.txt
```

**Base de Datos - Flujo SQL**:
```sql
BEGIN TRANSACTION;
INSERT INTO entradas (id_cliente, tipo_entrada, precio, iva, 
                      precio_total, fecha_uso, codigo_entrada, estado)
VALUES (?, ?, ?, ?, ?, ?, ?, 'activa');
COMMIT;
```

---

### Caso 2: Autenticación con Verificación Email

```
GUI (LoginWindow) - Tabs
│
├─ TAB 1: Registro
│  └─ Usuario rellena: nombre, apellido, email, contraseña, rol
│     │
│     └─> Validación
│         ├─ ¿Email válido? (regex)
│         ├─ ¿Contraseña cumple requisitos?
│         │  (8+ chars, mayús, minús, número)
│         ├─ ¿Email no existe?
│         │
│         └─> AuthenticationManager.registrar_usuario()
│             ├─ Hash de contraseña: PBKDF2 + SHA256
│             ├─ Generar código OTP: 6 dígitos aleatorios
│             │
│             └─> DatabaseManager.create_usuario()
│                 └─ INSERT INTO usuarios (...)
│                    └─ COMMIT
│                       │
│                       └─> Envío de email (logging en dev)
│                           └─ Mostrar código para pruebas
│
└─ TAB 2: Verificación
   └─ Usuario introduce email + código de verificación
      │
      └─> AuthenticationManager.verificar_codigo()
          ├─ Buscar usuario por email
          ├─ Comparar código introducido vs código guardado
          │
          └─> DatabaseManager.verify_usuario()
              └─ UPDATE usuarios SET verificado = 1
                 └─ COMMIT
                    └─ Mensaje de éxito

TAB 3: Login
└─ Usuario introduce email + contraseña
   │
   └─> AuthenticationManager.login()
       ├─ Buscar usuario por email
       ├─ ¿Usuario existe?
       ├─ ¿Usuario activo?
       ├─ ¿Usuario verificado?
       ├─ ¿Contraseña correcta? (comparación hash)
       │
       └─> Retornar objeto usuario
           └─ GUI: Mostrar panel según rol
```

**Hash de Contraseña**:
```python
salt = secrets.token_hex(16)  # 16 bytes random
hash = PBKDF2_HMAC_SHA256(password, salt, iterations=100000)
stored = f"{salt}${hash.hex()}"
```

---

### Caso 3: Reserva de Hotel

```
GUI (ClientPanel - Hotels Tab)
│
├─ Seleccionar alojamiento (combobox filtrado por disponibles)
├─ Introducir fecha entrada y salida
├─ Introducir número de huéspedes
│
└─> Validaciones
    ├─ ¿Alojamiento seleccionado?
    ├─ ¿Fechas válidas? (entrada < salida)
    └─ ¿Fechas futuras?
        │
        └─> ReservasService.reservar_alojamiento()
            │
            ├─ Verificar disponibilidad
            │  └─ SELECT COUNT(*) FROM reservas_alojamiento
            │     WHERE id_alojamiento = ? 
            │     AND estado = 'confirmada'
            │     AND (fecha_entrada < ? AND fecha_salida > ?)
            │
            ├─ Si hay conflicto → ReservaConflictoError
            │
            ├─ Calcular precio
            │  ├─ noches = (fecha_salida - fecha_entrada).days
            │  ├─ precio_total = precio_noche × noches × huéspedes
            │
            ├─ Generar código: RES + 10 dígitos
            │
            └─> DatabaseManager.execute_update()
                └─ INSERT INTO reservas_alojamiento (...)
                   └─ COMMIT
                       └─ Logging + MessageBox con confirmación
```

**Consulta de Disponibilidad**:
```sql
SELECT COUNT(*) as count FROM reservas_alojamiento
WHERE id_alojamiento = ? 
AND estado = 'confirmada'
AND (
    -- El nuevo rango se solapa con alguna reserva existente
    (fecha_entrada < ? AND fecha_salida > ?)
);
```

---

### Caso 4: Asignación de Tarea de Mantenimiento

```
Administrador en GUI (Admin Panel)
│
└─ Click en atracción con estado 'mantenimiento'
   │
   └─> MantenimientoService.crear_tarea_mantenimiento()
       ├─ Crear registro en tareas_mantenimiento
       ├─ Estado inicial: 'pendiente'
       ├─ Prioridad: según urgencia
       │
       └─> DatabaseManager.registrar_tarea_mantenimiento()
           └─ INSERT INTO tareas_mantenimiento (...)
              └─ COMMIT
                 │
                 └─> Notificación a trabajador (logging)
                     └─ Trabajador ve tarea en su panel

Trabajador en GUI (Worker Panel)
│
└─ Ve tarea en "Mis Tareas"
   │
   ├─ Double-click para abrir
   │
   └─> Si estado = 'pendiente'
       └─ Confirmar inicio
           │
           └─> UPDATE tareas_mantenimiento 
               SET estado = 'en_progreso'
               WHERE id_tarea = ?
               COMMIT
                   │
                   └─> Cuando termina:
                       Double-click de nuevo
                       │
                       └─> UPDATE tareas_mantenimiento
                           SET estado = 'completada',
                           fecha_completacion = NOW()
                           COMMIT
                               └─ Logging: "Tarea completada"
```

---

## 3. Jerarquía de Clases y Polimorfismo

```
ABC: Entidad (Abstract)
│   - id, nombre, fecha_creacion
│   - @abstractmethod validar()
│   - @abstractmethod serialize()
│
├─ Usuario (extends Entidad)
│  │  - email, rol, telefono, activo
│  │  - __validar() → checks email, nombre, rol
│  │
│  ├─ Cliente (extends Usuario)
│  │  │  - documento_identidad
│  │  │  - puntos_fidelizacion
│  │  │  - agregar_puntos(), canjear_puntos()
│  │  │  - validar() → super() + documento
│  │
│  ├─ Trabajador (extends Usuario)
│  │  │  - numero_empleado, departamento
│  │  │  - salario, especialidad
│  │  │  - asignar_tarea(), registrar_horas()
│  │  │  - promover(), validar()
│  │
│  └─ Administrador (extends Usuario)
│     │  - permisos: Dict[str, bool]
│     │  - verificar_permiso(), otorgar_permiso()
│     │  - validar()
│
├─ ABC: Atraccion (Abstract)
│  │  - capacidad, altura_minima
│  │  - estado, ocupacion_actual
│  │  - puede_usar(), registrar_uso()
│  │  - @abstractmethod realizar_mantenimiento()
│
│  ├─ AtraccionMecanica (extends Atraccion)
│  │  │  - velocidad_maxima, tipo_frenos
│  │  │  - realizar_mantenimiento()
│  │  │    └─ revision_frenos, lubricacion, inspeccion_general
│  │
│  └─ AtraccionAcuatica (extends Atraccion)
│     │  - profundidad_max, temperatura_actual
│     │  - realizar_mantenimiento()
│     │    └─ cambio_agua, limpieza_filtros, revision_temperatura
│
└─ (Otros) DatosValor, Transaccion, etc.
```

**Polimorfismo en Acción**:
```python
def procesar_atraccion(atraccion: Atraccion):
    # Funciona tanto para Mecánica como Acuática
    ok, msg = atraccion.puede_usar(altura=140)
    if ok:
        atraccion.registrar_uso(precio=25.50)
```

---

## 4. Manejo de Errores y Excepciones

### Jerarquía de Excepciones

```
Exception (Built-in)
│
└─ PortAventuraException (Base)
   │
   ├─ AforoCompletoError
   ├─ SaldoInsuficienteError
   ├─ UsuarioNoEncontradoError
   ├─ EmailDuplicadoError
   ├─ ContraseñaInvalidaError
   ├─ VerificacionePendienteError
   ├─ AtraccionAveriadaError
   ├─ AlturaInvalidaError
   ├─ InventarioInsuficienteError
   ├─ PermisoDenegadoError
   ├─ ReservaConflictoError
   ├─ BaseDatosError
   ├─ DatosInvalidosError
   └─ TareaMantenimientoError
```

### Estrategia Try-Catch

```python
try:
    usuario = auth_manager.login(email, password)
except VerificacionePendienteError:
    messagebox.showerror("Email no verificado")
except ContraseñaInvalidaError:
    messagebox.showerror("Credenciales inválidas")
except UsuarioNoEncontradoError:
    messagebox.showerror("Usuario no existe")
except BaseDatosError:
    logger_instance.error("Error de BD")
    messagebox.showerror("Error de sistema")
```

---

## 5. Singleton Pattern en DatabaseManager

```python
class DatabaseManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_database()
        return cls._instance

# Uso garantizado - Una sola instancia
db = DatabaseManager()  # Se crea o se retorna la existente
```

**Ventajas**:
- Una única conexión pool a BD
- Estado compartido entre módulos
- Thread-safe (Python GIL)
- Control centralizado de transacciones

---

## 6. Eventos Aleatorios del Sistema

```
EventosService.generar_evento_aleatorio()
│
├─ For cada tipo de evento:
│  ├─ Generar número aleatorio 0.0-1.0
│  ├─ Si random < probabilidad_evento:
│  │  └─ Seleccionar zona aleatoria
│  │     └─ Registrar en eventos_sistema
│  │        └─ Logging + Notificación
│  │
│  └─ Ejemplos con probabilidades:
│     ├─ Fallo Mecánico (5%)
│     ├─ Clima Adverso (10%)
│     ├─ Accidente Menor (2%)
│     ├─ Aglomeración (15%)
│     └─ Personal Ausente (3%)
│
└─ Ejecutado cada 30 segundos en thread background
```

---

## 7. Queries Complejas Implementadas

### Query 1: Estadísticas Diarias

```sql
SELECT 
    (SELECT SUM(precio_total) FROM entradas 
     WHERE DATE(fecha_compra) = ?) as ingresos_entradas,
    (SELECT SUM(precio_total) FROM reservas_alojamiento 
     WHERE DATE(fecha_reserva) = ?) as ingresos_alojamiento,
    (SELECT SUM(precio_total) FROM reservas_restaurante 
     WHERE DATE(fecha_creacion) = ?) as ingresos_restaurantes,
    (SELECT SUM(precio_total) FROM entradas_teatro 
     WHERE DATE(fecha_compra) = ?) as ingresos_teatro,
    (SELECT COUNT(*) FROM entradas 
     WHERE DATE(fecha_compra) = ?) as tickets_vendidos,
    (SELECT COUNT(*) FROM reservas_alojamiento 
     WHERE DATE(fecha_reserva) = ?) as alojamientos_reservados;
```

### Query 2: Tareas Pendientes con Prioridad

```sql
SELECT t.*, a.nombre as nombre_atraccion
FROM tareas_mantenimiento t
JOIN atracciones a ON t.id_atraccion = a.id_atraccion
WHERE t.id_trabajador = ? 
  AND t.estado NOT IN ('completada', 'cancelada')
ORDER BY 
    CASE t.prioridad
        WHEN 'critica' THEN 1
        WHEN 'alta' THEN 2
        WHEN 'normal' THEN 3
        WHEN 'baja' THEN 4
    END ASC,
    t.fecha_creacion ASC;
```

### Query 3: Disponibilidad de Hotel

```sql
SELECT COUNT(*) as conflictos
FROM reservas_alojamiento
WHERE id_alojamiento = ? 
  AND estado = 'confirmada'
  AND (
    -- Rango nuevo solapa con rango existente
    (? < fecha_salida AND ? > fecha_entrada)
  );
```

---

## 8. Logging Centralizado

```python
LoggerManager (Singleton)
├─ Archivo: logs/portaventura_YYYYMMDD.log
├─ Niveles: DEBUG, INFO, WARNING, ERROR, CRITICAL
├─ Formato: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
│
├─ Eventos Registrados:
│  ├─ Inicio de aplicación
│  ├─ Login/Logout de usuarios
│  ├─ Creación de registros (entrada, reserva)
│  ├─ Cambios de estado (atracción, tarea)
│  ├─ Errores y excepciones
│  ├─ Eventos aleatorios del sistema
│  └─ Operaciones críticas
│
└─ Acceso: logger_instance.info/warning/error/critical(msg)
```

---

## 9. Validación en Múltiples Capas

```
Layer 1: GUI (Tkinter)
├─ Verificar campos rellenados
├─ Validar caracteres permitidos (regex)
└─ Prevenir envíos vacíos

Layer 2: Service
├─ Validar lógica de negocio
├─ Verificar reglas (ej. fecha inicio < fecha fin)
├─ Comprobar recursos (stock, capacidad)
└─ Lanzar excepciones específicas

Layer 3: Entity
├─ Métodos validar() en constructores
├─ Validación de tipos
└─ Invariantes de negocio

Layer 4: Database
├─ Constraints SQL (CHECK, UNIQUE)
├─ Foreign Keys
├─ Transacciones ACID
└─ Índices para integridad
```

---

## 10. Mejoras Futuras Recomendadas

### Corto Plazo
1. ✨ Implementar tkcalendar para DateEntry
2. 🔒 Autenticación con JWT o sesiones
3. 📊 Gráficos de reportes con matplotlib
4. 🔔 Notificaciones de eventos en tiempo real
5. 📤 Envío real de emails con SMTP

### Mediano Plazo
1. 🌐 API REST con FastAPI/Flask
2. 🗄️ Migración a PostgreSQL
3. 💾 Backup automático de BD
4. 📱 Aplicación móvil complementaria
5. 🔍 Sistema de búsqueda avanzada

### Largo Plazo
1. ☁️ Arquitectura en Cloud (AWS/Azure)
2. 🔄 Sincronización en tiempo real
3. 📈 Analytics y Business Intelligence
4. 🤖 Machine Learning para predicción de demanda
5. 🌍 Soporte multiidioma

---

## 11. Optimizaciones Implementadas

- **Database**: Índices en columnas frecuentes
- **Memory**: Singleton pattern para managers
- **Performance**: Context managers para conexiones
- **Code**: DRY principle en services
- **Caching**: Diccionarios para búsquedas rápidas
- **Async**: Threading para eventos en background

---

## 12. Testing Recomendado

```python
# Unit Tests
pytest tests/test_entities.py
pytest tests/test_services.py

# Integration Tests
pytest tests/test_database.py
pytest tests/test_authentication.py

# GUI Tests (manual)
- Crear usuario y verificar email
- Realizar compra de entrada
- Reservar hotel con conflicto de fechas
- Generar eventos aleatorios
```

---

## Conclusión

SmartPark Pro demuestra una arquitectura empresarial robusta con:
- ✅ Separación de responsabilidades clara
- ✅ Patrones de diseño profesionales
- ✅ Manejo de errores exhaustivo
- ✅ Base de datos relacional con integridad
- ✅ GUI responsiva y profesional
- ✅ Código mantenible y escalable

Listo para producción con mejoras menores.
