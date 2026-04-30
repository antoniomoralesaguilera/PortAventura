# DIAGRAMA DE FLUJO - SmartPark Pro ERP

## 1. Flujo de Inicio de la Aplicación

```
main.py (Entrada)
    │
    ├─> Crear Root Tkinter
    │
    ├─> Iniciar LoggerManager (Singleton)
    │   └─> Crear archivo de logs
    │
    ├─> Iniciar DatabaseManager (Singleton)
    │   ├─> Conectar a SQLite
    │   ├─> Crear BD si no existe
    │   └─> Cargar esquema SQL
    │
    ├─> Iniciar AuthenticationManager (Singleton)
    │   └─> Preparado para autenticación
    │
    ├─> Crear MainApplication
    │   ├─> Configurar ventana principal
    │   ├─> Iniciar generador de eventos (Thread)
    │   └─> Mostrar LoginWindow
    │
    └─> Iniciar mainloop()
        └─> Esperar eventos de usuario
```

---

## 2. Flujo de Registro e Inclusión de Usuario

```
USUARIO NUEVO
    │
    ├─ REGISTRO (Pestaña Registrarse)
    │  │
    │  ├─ Forma de entrada:
    │  │  ├─ Nombre
    │  │  ├─ Apellido
    │  │  ├─ Email
    │  │  ├─ Teléfono
    │  │  ├─ Contraseña (+ requisitos)
    │  │  ├─ Repetir Contraseña
    │  │  └─ Tipo de Cuenta (Cliente/Trabajador)
    │  │
    │  ├─ Validaciones en GUI:
    │  │  ├─ ¿Todos campos rellenados?
    │  │  ├─ ¿Contraseñas coinciden?
    │  │  └─ ¿Acepta términos?
    │  │
    │  └─ Click "Registrarse"
    │     │
    │     └─> AuthenticationManager.registrar_usuario()
    │        ├─ Validar email (regex)
    │        ├─ Validar contraseña (8+ chars, mayús, minús, número)
    │        ├─ Verificar email no duplicado
    │        ├─ Hash contraseña (PBKDF2 + SHA256)
    │        ├─ Generar código OTP (6 dígitos)
    │        │
    │        └─> DatabaseManager.create_usuario()
    │           ├─ INSERT INTO usuarios
    │           ├─ COMMIT
    │           └─ Logging: "Usuario registrado"
    │
    ├─ VERIFICACIÓN (Pestaña Verificar Código)
    │  │
    │  ├─ Usuario recibe código (en logs durante desarrollo)
    │  │
    │  ├─ Forma de entrada:
    │  │  ├─ Email (del registro)
    │  │  └─ Código (6 dígitos)
    │  │
    │  └─ Click "Verificar"
    │     │
    │     └─> AuthenticationManager.verificar_codigo()
    │        ├─ Buscar usuario por email
    │        ├─ Comparar código introducido vs almacenado
    │        │
    │        └─> Si coincide:
    │           └─> DatabaseManager.verify_usuario()
    │              ├─ UPDATE usuarios SET verificado = 1
    │              ├─ COMMIT
    │              └─> Mensaje de éxito
    │
    └─ LOGIN (Pestaña Iniciar Sesión)
       │
       ├─ Email + Contraseña
       │
       └─> AuthenticationManager.login()
          ├─ Buscar usuario por email
          ├─ ¿Existe usuario?
          ├─ ¿Está activo?
          ├─ ¿Está verificado?
          ├─ ¿Contraseña válida? (Compare hashes)
          │
          └─> Retornar objeto Usuario
              └─> MainApplication.on_user_login()
                 ├─ Actualizar self.current_user
                 ├─ Logging: "Login exitoso"
                 │
                 └─> Mostrar panel según rol:
                    ├─ Si rol = "administrador" → AdminPanel
                    ├─ Si rol = "trabajador" → WorkerPanel
                    └─ Si rol = "cliente" → ClientPanel
```

---

## 3. Flujo: Cliente Compra Entrada

```
ClientPanel (Pestaña "Entradas")
    │
    ├─ Mostrar opciones:
    │  ├─ ComboBox tipo de entrada (diaria, 2días, anual, grupo)
    │  ├─ Label con precio dinámico
    │  └─ Entry para fecha de uso
    │
    └─ Click "Comprar Entrada"
       │
       ├─ Validación GUI:
       │  ├─ ¿Email del cliente?
       │  ├─ ¿Tipo de entrada seleccionado?
       │  └─ ¿Fecha válida?
       │
       └─ SI VÁLIDO:
          │
          └─> TiqueteriaService.vender_entrada()
             │
             ├─ Obtener precio base de TIPOS_ENTRADA[tipo]
             ├─ Generar código único: 'PA' + 8 chars aleatorios
             ├─ Calcular IVA: precio * 0.21
             ├─ Calcular total: precio + iva
             │
             └─> DatabaseManager.execute_update()
                │
                ├─ BEGIN TRANSACTION
                ├─ INSERT INTO entradas (id_cliente, tipo_entrada, 
                │                        precio, iva, precio_total, 
                │                        fecha_uso, codigo_entrada, estado)
                ├─ COMMIT
                │
                └─> Logging: "Entrada vendida: {codigo}"
                    │
                    └─> Retornar a ClientPanel
                       │
                       ├─ MessageBox: "¡Entrada comprada!"
                       │  └─> Código: PAXY12AB
                       │  └─> Total: €42.70
                       │
                       ├─ Refrescar tabla de entradas (load_tickets)
                       │
                       └─> Usuario ve su entrada listada
```

---

## 4. Flujo: Cliente Reserva Hotel

```
ClientPanel (Pestaña "Hoteles")
    │
    ├─ Mostrar formulario:
    │  ├─ ComboBox hoteles (filtrados por "disponible")
    │  ├─ Entry fecha entrada
    │  ├─ Entry fecha salida
    │  └─ ComboBox número de huéspedes
    │
    └─ Click "Reservar Ahora"
       │
       ├─ Validación GUI:
       │  ├─ ¿Hotel seleccionado?
       │  ├─ ¿Fecha entrada < fecha salida?
       │  └─ ¿Fechas futuras?
       │
       └─ SI VÁLIDO:
          │
          └─> ReservasService.reservar_alojamiento()
             │
             ├─ Verificar disponibilidad:
             │  │
             │  └─> DatabaseManager.execute_query()
             │     │
             │     └─ SELECT COUNT(*) FROM reservas_alojamiento
             │        WHERE id_alojamiento = ?
             │        AND estado = 'confirmada'
             │        AND (fecha_entrada < ? AND fecha_salida > ?)
             │  │
             │  └─ Si count > 0: LANZAR ReservaConflictoError
             │
             ├─ Calcular precio:
             │  ├─ noches = (fecha_salida - fecha_entrada).days
             │  ├─ precio_total = precio_noche × noches × huéspedes
             │
             ├─ Generar código reserva: 'RES' + 10 dígitos
             │
             └─> DatabaseManager.execute_update()
                │
                ├─ BEGIN TRANSACTION
                ├─ INSERT INTO reservas_alojamiento
                │  (id_cliente, id_alojamiento, fecha_entrada,
                │   fecha_salida, numero_huespedes, precio_total,
                │   codigo_reserva, estado)
                ├─ COMMIT
                │
                └─> Logging: "Reserva creada: {codigo}"
                    │
                    └─> Retornar a ClientPanel
                       │
                       ├─ MessageBox: "¡Reserva confirmada!"
                       │  └─> Código: RES1234567890
                       │  └─> Total: €450.00
                       │
                       ├─ Refrescar tabla de reservas
                       │
                       └─> Usuario ve su reserva
```

---

## 5. Flujo: Administrador Ve Estadísticas

```
AdminPanel (Pestaña "Dashboard")
    │
    ├─ Al abrirse Panel:
    │  └─> update_dashboard_stats()
    │
    └─> DatabaseManager.get_estadisticas_diarias()
        │
        ├─ SELECT SUM(precio_total) FROM entradas
        │  WHERE DATE(fecha_compra) = HOY
        │
        ├─ SELECT SUM(precio_total) FROM reservas_alojamiento
        │  WHERE DATE(fecha_reserva) = HOY
        │
        ├─ SELECT SUM(precio_total) FROM reservas_restaurante
        │  WHERE DATE(fecha_creacion) = HOY
        │
        ├─ SELECT SUM(precio_total) FROM entradas_teatro
        │  WHERE DATE(fecha_compra) = HOY
        │
        ├─ SELECT COUNT(*) FROM entradas
        │  WHERE DATE(fecha_compra) = HOY
        │
        └─ SELECT COUNT(*) FROM reservas_alojamiento
           WHERE DATE(fecha_reserva) = HOY
           │
           └─> Retornar diccionario con totales
               │
               └─> AdminPanel.update_dashboard_stats()
                  │
                  ├─ Mostrar en widgets:
                  │  ├─ 💰 Ingresos Entradas: €152.80
                  │  ├─ 🏨 Ingresos Alojamiento: €450.00
                  │  ├─ 🍽️ Ingresos Restaurantes: €75.50
                  │  ├─ 🎭 Ingresos Teatro: €54.00
                  │  ├─ 🎫 Tickets Vendidos: 5
                  │  ├─ 🏨 Alojamientos Reservados: 2
                  │  └─ ✅ INGRESOS TOTALES: €732.30
                  │
                  └─ Actualizar cada 30 segundos (opcional)
```

---

## 6. Flujo: Trabajador Completa Tarea

```
WorkerPanel (Pestaña "Mis Tareas")
    │
    ├─ Al abrirse: load_tasks()
    │  │
    │  └─> DatabaseManager.execute_query()
    │     │
    │     └─ SELECT * FROM tareas_mantenimiento
    │        WHERE id_trabajador = ?
    │        ORDER BY prioridad DESC
    │     │
    │     └─> Mostrar en TreeView:
    │        ├─ ID | Atracción | Descripción | Estado | Prioridad
    │        ├─ 1 | BueBo | Revisar frenos | pendiente | alta
    │        ├─ 2 | Shambhala | Inspección general | pendiente | normal
    │        └─ ...
    │
    └─ Trabajador hace Double-Click en tarea
       │
       └─> on_task_selected()
          │
          └─ Si estado = "pendiente":
             │
             └─> Confirmar: "¿Iniciar tarea?"
                │
                └─ SI:
                   │
                   └─> UPDATE tareas_mantenimiento
                      SET estado = 'en_progreso'
                      WHERE id_tarea = ?
                      │
                      └─> load_tasks() (refrescar)
                          │
                          └─> Más tarde: Double-Click de nuevo
                             │
                             └─> Confirmar: "¿Marcar como completada?"
                                │
                                └─ SI:
                                   │
                                   └─> MantenimientoService.completar_tarea()
                                      │
                                      └─> UPDATE tareas_mantenimiento
                                         SET estado = 'completada',
                                             fecha_completacion = NOW()
                                         WHERE id_tarea = ?
                                         │
                                         └─> Logging: "Tarea completada"
                                             │
                                             └─> load_tasks()
                                                 │
                                                 └─> Tarea desaparece de "pendiente"
```

---

## 7. Flujo: Evento Aleatorio se Genera

```
Thread Background (Inicio App)
    │
    ├─ generate_events() (cada 30 segundos)
    │  │
    │  └─ EventosService.generar_evento_aleatorio()
    │     │
    │     ├─ For cada tipo de evento:
    │     │  ├─ Generar random(0.0-1.0)
    │     │  │
    │     │  ├─ Si random < probabilidad_evento:
    │     │  │  │
    │     │  │  ├─ Seleccionar zona aleatoria
    │     │  │  ├─ Seleccionar tipo de evento
    │     │  │  │
    │     │  │  └─ DatabaseManager.crear_evento_sistema()
    │     │  │     │
    │     │  │     ├─ INSERT INTO eventos_sistema
    │     │  │     │  (tipo_evento, descripcion, gravedad, zona_afectada)
    │     │  │     │
    │     │  │     └─ Logging: "Evento generado: fallo_mecanico"
    │     │  │
    │     │  └─ Si no cumple probabilidad → pasar al siguiente
    │     │
    │     └─ Ejemplo: Fallo Mecánico (5% probabilidad)
    │        │
    │        └─ Si random < 0.05:
    │           ├─ zona_afectada = random.choice([zonas])
    │           ├─ INSERT evento con tipo="fallo_mecanico"
    │           └─ AdminPanel recibe notificación (logging)
    │
    └─ Continuar cada 30 segundos en background
       (Sin bloquear GUI)
```

---

## 8. Flujo: Cerrar Sesión

```
Cualquier Panel (Admin/Worker/Client)
    │
    └─ Click "Cerrar Sesión"
       │
       ├─ Confirmar: "¿Deseas cerrar sesión?"
       │
       └─ SI:
          │
          ├─> on_logout() callback
          │
          ├─> MainApplication.on_logout()
          │  │
          │  ├─ self.current_user = None
          │  ├─ Logging: "Sesión cerrada"
          │  │
          │  └─ Mostrar LoginWindow de nuevo
          │
          └─> Panel anterior se destruye
             └─> LoginWindow toma el lugar
```

---

## 9. Ciclo de Vida Completo

```
┌──────────────────────────────────────────────────────┐
│  INICIO                                              │
│  (main.py)                                           │
└────────────────┬─────────────────────────────────────┘
                 │
                 ▼
    ┌────────────────────────────┐
    │ LoginWindow (Initialize)    │
    └────────────┬────────────────┘
                 │
        ┌────────┴────────┬─────────────┐
        │                 │             │
        ▼                 ▼             ▼
    ┌────────┐      ┌──────────┐  ┌──────────┐
    │ Register│      │  Verify   │  │  Login   │
    └────────┘      │  Code    │  └────┬─────┘
                    └──────────┘       │
                         │             │
                         └─────┬───────┘
                               │
                               ▼
                      ┌─────────────────┐
                      │ Panel by Role    │
                      ├─────────────────┤
                      │ Admin / Worker / │
                      │ Client           │
                      └────────┬─────────┘
                               │
                         ┌─────┴──────┐
                         │            │
                      Usuario     Logout
                    realizando      │
                    acciones    ┌───┴────┐
                         │     │         │
                         │     ▼         ▼
                         │  Confirmación
                         │     │
                         │     ▼
                         │  LoginWindow
                         │     │
                         └─────┴─► (Ciclo)
```

---

## 10. Estados de Transición - Entidad

```
Usuario
    │
    ├─ CREACIÓN: INSERT usuarios (verificado=0)
    │
    █─ ESTADO: No Verificado
    │  └─> No puede hacer login
    │
    │
    ├─ VERIFICACIÓN: UPDATE SET verificado=1
    │
    █─ ESTADO: Verificado
    │  └─> PUEDE hacer login
    │
    │
    ├─ DESACTIVACIÓN: UPDATE SET activo=0
    │
    █─ ESTADO: Inactivo
    │  └─> No puede hacer login
    │
    │
    └─ ELIMINACIÓN: DELETE (cascada)
       └─> Se eliminan todas sus reservas, entradas, etc.


Atraccion
    │
    ├─ CREACIÓN: INSERT atracciones (estado='operativa')
    │
    █─ ESTADO: Operativa
    │  └─> Los clientes pueden acceder
    │  └─> Registra ocupación
    │
    │
    ├─ EVENTO ALEATORIO: UPDATE SET estado='mantenimiento'
    │
    █─ ESTADO: Mantenimiento
    │  └─> Se crea tarea_mantenimiento
    │  └─> Trabajador la ve asignada
    │  └─> No pueden acceder clientes
    │
    │
    └─ TAREA COMPLETADA: UPDATE SET estado='operativa'
       └─> Vuelve a aceptar clientes
```

---

## 11. Diagrama Entidad-Relación Simplificado

```
┌──────────────────┐
│    USUARIOS      │
├──────────────────┤
│ id_usuario (PK)  │◄─────────┐
│ email (UNIQUE)   │          │
│ rol              │          │
│ verificado       │          │
└──────────────────┘          │
        ▲                      │
        │                      │
    ┌───┴────┐                 │
    │         │                 │
┌────────┐┌────────┐      ┌──────────────┐
│TRABAJADORES│ CLIENTES│      │ATRACCIONES  │
├────────┤├────────┤      ├──────────────┤
│id_trabajador (FK)││id_cliente (FK)   │id_atraccion (PK)
│departamento  │documento│      │estado
│salario       │puntos   │      │capacidad
└────────┘└────────┘      └────────┬─────┘
    │         │                    │
    │         │            ┌───────┴──────┐
    │         │            │              │
    │         │      ┌───────────┐ ┌────────────┐
    │         │      │ENTRADAS   │ │TAREAS_MANT.│
    │         │      ├───────────┤ ├────────────┤
    │         │      │id_entrada │ │id_tarea    │
    │         │      │id_cliente ├─┤id_atraccion│
    │         │      │codigo     │ │id_trabajador
    │         │      │precio_total      └─────────┘
    │         │      └───────────┘
    │         │
    │         └─────┐
    │               │
    │      ┌────────────────┐
    │      │RESERVAS_ALOJ.  │
    │      ├────────────────┤
    │      │id_reserva      │
    │      │id_cliente ◄────┼─────┤
    │      │id_alojamiento  │
    │      │fecha_entrada   │
    │      │fecha_salida    │
    │      │precio_total    │
    │      └────────────────┘
    │
    │      ┌────────────────┐
    │      │ATRACCIONES     │
    │      ├────────────────┤
    │      │id_atraccion(PK)│
    │      │zona            │
    │      │estado          │
    │      │ocupacion       │
    │      └────────────────┘
    │
    └─────→ NÓMINAS
           ├────────────┐
           │id_nomina   │
           │id_trabajador
           │salario_base│
           │mes, año    │
           └────────────┘
```

---

## 12. Flujo de Transacciones en BD

```
Trans 1: Venta de Entrada
    BEGIN
    ├─ INSERT INTO entradas
    ├─ Logging
    └─ COMMIT ✓

Trans 2: Reserva de Hotel
    BEGIN
    ├─ Verificar disponibilidad (SELECT)
    ├─ Si no disponible:
    │  └─ ROLLBACK (Error)
    └─ Si disponible:
       ├─ INSERT INTO reservas_alojamiento
       ├─ Logging
       └─ COMMIT ✓

Trans 3: Crear Nómina
    BEGIN
    ├─ INSERT INTO nominas
    ├─ UPDATE trabajadores (si aplica)
    ├─ Logging
    └─ COMMIT ✓

Trans 4: Tarea de Mantenimiento
    BEGIN
    ├─ INSERT INTO tareas_mantenimiento
    ├─ UPDATE atracciones (estado)
    ├─ Logging
    └─ COMMIT ✓
```

---

## Conclusión

Este diagrama muestra cómo cada acción en el sistema:

1. **Origina en la GUI** (Tkinter event)
2. **Fluye por Services** (Lógica de negocio)
3. **Se valida en Entities** (Objetos de negocio)
4. **Se persiste en BD** (SQLite transacciones)
5. **Se registra en Logs** (Auditoría)
6. **Retorna al Usuario** (Feedback visual)

El flujo es **unidireccional** y **secuencial**, garantizando:
- ✅ Integridad de datos
- ✅ Trazabilidad completa
- ✅ Manejo de errores robusto
- ✅ Experiencia de usuario clara
