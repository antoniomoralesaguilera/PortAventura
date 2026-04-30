-- Base de Datos PortAventura ERP System
-- Creación de tablas relacionadas

-- Tabla de Usuarios (Clientes, Trabajadores, Administradores)
CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    contraseña TEXT NOT NULL,
    rol TEXT NOT NULL CHECK(rol IN ('cliente', 'trabajador', 'administrador')),
    telefono TEXT,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    verificado INTEGER DEFAULT 0,
    codigo_verificacion TEXT,
    activo INTEGER DEFAULT 1
);

-- Tabla de Trabajadores (extensión de usuarios)
CREATE TABLE IF NOT EXISTS trabajadores (
    id_trabajador INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL UNIQUE,
    numero_empleado TEXT NOT NULL UNIQUE,
    departamento TEXT NOT NULL CHECK(departamento IN ('mantenimiento', 'limpieza', 'taquilla', 'seguridad', 'gerencia')),
    salario REAL NOT NULL,
    fecha_contratacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    especialidad TEXT,
    nivel_certificacion INTEGER,
    activo INTEGER DEFAULT 1,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- Tabla de Cliente (extensión de usuarios)
CREATE TABLE IF NOT EXISTS clientes (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    id_usuario INTEGER NOT NULL UNIQUE,
    documento_identidad TEXT NOT NULL UNIQUE,
    fecha_nacimiento DATE,
    preferencias TEXT,
    puntos_fidelizacion INTEGER DEFAULT 0,
    FOREIGN KEY (id_usuario) REFERENCES usuarios(id_usuario) ON DELETE CASCADE
);

-- Tabla de Atracciones
CREATE TABLE IF NOT EXISTS atracciones (
    id_atraccion INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    zona TEXT NOT NULL CHECK(zona IN ('Mediterranean', 'Far West', 'China', 'SésamoAventura', 'FantasiaLand')),
    tipo TEXT NOT NULL CHECK(tipo IN ('mecanica', 'acuatica', 'interactiva', 'infantil')),
    altura_minima_cm INTEGER,
    capacidad INTEGER NOT NULL,
    estado TEXT NOT NULL CHECK(estado IN ('operativa', 'mantenimiento', 'cerrada', 'averiada')),
    fecha_ultima_revision TIMESTAMP,
    ingresos_totales REAL DEFAULT 0,
    activo INTEGER DEFAULT 1
);

-- Tabla de Entradas/Tickets
CREATE TABLE IF NOT EXISTS entradas (
    id_entrada INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    tipo_entrada TEXT NOT NULL CHECK(tipo_entrada IN ('diaria', '2dias', 'anual', 'grupo')),
    precio REAL NOT NULL,
    iva REAL NOT NULL,
    precio_total REAL NOT NULL,
    fecha_compra TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_uso DATE,
    codigo_entrada TEXT NOT NULL UNIQUE,
    estado TEXT DEFAULT 'activa' CHECK(estado IN ('activa', 'usada', 'caducada', 'anulada')),
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente) ON DELETE CASCADE
);

-- Tabla de Hoteles/Alojamientos
CREATE TABLE IF NOT EXISTS alojamientos (
    id_alojamiento INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK(tipo IN ('hotel', 'bungalow', 'apartamento')),
    capacidad INTEGER NOT NULL,
    precio_noche REAL NOT NULL,
    descripcion TEXT,
    zona TEXT,
    estado TEXT DEFAULT 'disponible' CHECK(estado IN ('disponible', 'ocupado', 'mantenimiento')),
    activo INTEGER DEFAULT 1
);

-- Tabla de Reservas de Alojamiento
CREATE TABLE IF NOT EXISTS reservas_alojamiento (
    id_reserva INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    id_alojamiento INTEGER NOT NULL,
    fecha_entrada DATE NOT NULL,
    fecha_salida DATE NOT NULL,
    numero_huespedes INTEGER NOT NULL,
    precio_total REAL NOT NULL,
    estado TEXT DEFAULT 'confirmada' CHECK(estado IN ('confirmada', 'cancelada', 'completada')),
    codigo_reserva TEXT NOT NULL UNIQUE,
    fecha_reserva TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente) ON DELETE CASCADE,
    FOREIGN KEY (id_alojamiento) REFERENCES alojamientos(id_alojamiento) ON DELETE CASCADE
);

-- Tabla de Restaurantes
CREATE TABLE IF NOT EXISTS restaurantes (
    id_restaurante INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    zona TEXT NOT NULL,
    capacidad INTEGER NOT NULL,
    tipo_comida TEXT,
    precio_promedio REAL,
    telefono TEXT,
    horario_apertura TEXT,
    horario_cierre TEXT,
    estado TEXT DEFAULT 'abierto' CHECK(estado IN ('abierto', 'cerrado', 'mantenimiento')),
    activo INTEGER DEFAULT 1
);

-- Tabla de Reservas de Restaurante
CREATE TABLE IF NOT EXISTS reservas_restaurante (
    id_reserva_rest INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    id_restaurante INTEGER NOT NULL,
    fecha_reserva DATE NOT NULL,
    hora_reserva TIME NOT NULL,
    numero_personas INTEGER NOT NULL,
    precio_total REAL NOT NULL,
    codigo_reserva TEXT NOT NULL UNIQUE,
    notas TEXT,
    estado TEXT DEFAULT 'confirmada' CHECK(estado IN ('confirmada', 'cancelada', 'completada')),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente) ON DELETE CASCADE,
    FOREIGN KEY (id_restaurante) REFERENCES restaurantes(id_restaurante) ON DELETE CASCADE
);

-- Tabla de Teatros
CREATE TABLE IF NOT EXISTS teatros (
    id_teatro INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    descripcion TEXT,
    zona TEXT NOT NULL,
    capacidad INTEGER NOT NULL,
    tipo_espectaculo TEXT,
    duracion_minutos INTEGER,
    precio_entrada REAL NOT NULL,
    horarios TEXT,
    activo INTEGER DEFAULT 1
);

-- Tabla de Entradas de Teatro
CREATE TABLE IF NOT EXISTS entradas_teatro (
    id_entrada_teatro INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente INTEGER NOT NULL,
    id_teatro INTEGER NOT NULL,
    fecha_espectaculo DATE NOT NULL,
    hora_espectaculo TIME NOT NULL,
    numero_asientos INTEGER NOT NULL,
    precio_total REAL NOT NULL,
    codigo_entrada TEXT NOT NULL UNIQUE,
    estado TEXT DEFAULT 'activa' CHECK(estado IN ('activa', 'usada', 'cancelada')),
    fecha_compra TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_cliente) REFERENCES clientes(id_cliente) ON DELETE CASCADE,
    FOREIGN KEY (id_teatro) REFERENCES teatros(id_teatro) ON DELETE CASCADE
);

-- Tabla de Inventario
CREATE TABLE IF NOT EXISTS inventario (
    id_inventario INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_articulo TEXT NOT NULL,
    categoria TEXT NOT NULL CHECK(categoria IN ('alimentos', 'bebidas', 'mercancia', 'limpieza', 'mantenimiento')),
    cantidad INTEGER NOT NULL,
    cantidad_minima INTEGER NOT NULL,
    precio_compra REAL NOT NULL,
    precio_venta REAL,
    proveedor TEXT,
    fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    activo INTEGER DEFAULT 1
);

-- Tabla de Tareas de Mantenimiento
CREATE TABLE IF NOT EXISTS tareas_mantenimiento (
    id_tarea INTEGER PRIMARY KEY AUTOINCREMENT,
    id_atraccion INTEGER NOT NULL,
    id_trabajador INTEGER,
    descripcion TEXT NOT NULL,
    tipo_tarea TEXT CHECK(tipo_tarea IN ('preventivo', 'correctivo', 'inspección')),
    estado TEXT DEFAULT 'pendiente' CHECK(estado IN ('pendiente', 'en_progreso', 'completada', 'cancelada')),
    prioridad TEXT DEFAULT 'normal' CHECK(prioridad IN ('baja', 'normal', 'alta', 'critica')),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_vencimiento TIMESTAMP,
    fecha_completacion TIMESTAMP,
    comentarios TEXT,
    FOREIGN KEY (id_atraccion) REFERENCES atracciones(id_atraccion) ON DELETE CASCADE,
    FOREIGN KEY (id_trabajador) REFERENCES trabajadores(id_trabajador) ON DELETE SET NULL
);

-- Tabla de Eventos Aleatorios
CREATE TABLE IF NOT EXISTS eventos_sistema (
    id_evento INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_evento TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    gravedad TEXT CHECK(gravedad IN ('baja', 'media', 'alta', 'critica')),
    fecha_evento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    zona_afectada TEXT,
    resuelto INTEGER DEFAULT 0,
    fecha_resolucion TIMESTAMP
);

-- Tabla de Nóminas
CREATE TABLE IF NOT EXISTS nominas (
    id_nomina INTEGER PRIMARY KEY AUTOINCREMENT,
    id_trabajador INTEGER NOT NULL,
    mes INTEGER NOT NULL,
    anio INTEGER NOT NULL,
    salario_base REAL NOT NULL,
    horas_extras REAL DEFAULT 0,
    descuentos REAL DEFAULT 0,
    bonificacion REAL DEFAULT 0,
    salario_neto REAL NOT NULL,
    fecha_pago TIMESTAMP,
    estado TEXT DEFAULT 'generada' CHECK(estado IN ('generada', 'pagada', 'retenida')),
    FOREIGN KEY (id_trabajador) REFERENCES trabajadores(id_trabajador) ON DELETE CASCADE,
    UNIQUE(id_trabajador, mes, anio)
);

-- Tabla de Reportes
CREATE TABLE IF NOT EXISTS reportes (
    id_reporte INTEGER PRIMARY KEY AUTOINCREMENT,
    fecha_reporte DATE DEFAULT CURRENT_DATE,
    ingresos_diarios REAL DEFAULT 0,
    gastos_diarios REAL DEFAULT 0,
    ocupacion_general REAL DEFAULT 0,
    atracciones_operativas INTEGER DEFAULT 0,
    atracciones_en_mantenimiento INTEGER DEFAULT 0,
    visitantes_total INTEGER DEFAULT 0,
    generado_por INTEGER NOT NULL,
    FOREIGN KEY (generado_por) REFERENCES usuarios(id_usuario)
);

-- Índices para optimización
CREATE INDEX idx_usuarios_email ON usuarios(email);
CREATE INDEX idx_usuarios_rol ON usuarios(rol);
CREATE INDEX idx_trabajadores_id_usuario ON trabajadores(id_usuario);
CREATE INDEX idx_clientes_id_usuario ON clientes(id_usuario);
CREATE INDEX idx_entradas_id_cliente ON entradas(id_cliente);
CREATE INDEX idx_atracciones_zona ON atracciones(zona);
CREATE INDEX idx_atracciones_estado ON atracciones(estado);
CREATE INDEX idx_tareas_estado ON tareas_mantenimiento(estado);
CREATE INDEX idx_tareas_id_atraccion ON tareas_mantenimiento(id_atraccion);
CREATE INDEX idx_eventos_fecha ON eventos_sistema(fecha_evento);
CREATE INDEX idx_nominas_id_trabajador ON nominas(id_trabajador);

-- Inserción de datos de prueba
INSERT INTO usuarios VALUES 
(1, 'Admin', 'Sistema', 'admin@portaventura.com', 'admin123', 'administrador', '+34912345678', CURRENT_TIMESTAMP, 1, NULL, 1),
(2, 'Juan', 'García', 'juan@example.com', 'cliente123', 'cliente', '+34987654321', CURRENT_TIMESTAMP, 1, NULL, 1),
(3, 'María', 'López', 'maria@example.com', 'worker123', 'trabajador', '+34922334455', CURRENT_TIMESTAMP, 1, NULL, 1),
(4, 'Carlos', 'Rodríguez', 'carlos@example.com', 'worker456', 'trabajador', '+34933445566', CURRENT_TIMESTAMP, 1, NULL, 1);

INSERT INTO trabajadores VALUES 
(1, 3, 'EMP001', 'mantenimiento', 2000, CURRENT_TIMESTAMP, 'Mecánica (Nivel 3)', 3, 1),
(2, 4, 'EMP002', 'limpieza', 1500, CURRENT_TIMESTAMP, 'Limpieza General', 1, 1);

INSERT INTO clientes VALUES 
(1, 2, '12345678A', '1990-05-15', NULL, 100);

INSERT INTO atracciones VALUES 
(1, 'BueBo', 'Montaña Rusa de Madera', 'Mediterranean', 'mecanica', 130, 24, 'operativa', CURRENT_TIMESTAMP, 5000, 1),
(2, 'Tutuki Splash', 'Atracción Acuática', 'Mediterranean', 'acuatica', 90, 18, 'operativa', CURRENT_TIMESTAMP, 3500, 1),
(3, 'SésamoAventura Encantada', 'Atracción Infantil', 'SésamoAventura', 'infantil', 0, 30, 'operativa', CURRENT_TIMESTAMP, 2000, 1),
(4, 'Shambhala', 'Montaña Rusa Extrema', 'China', 'mecanica', 140, 20, 'mantenimiento', CURRENT_TIMESTAMP, 8000, 1);

INSERT INTO restaurantes VALUES 
(1, 'El Fuerte del Oeste', 'Far West', 100, 'Comida Americana', 25.50, '+34912345670', '11:00', '23:00', 'abierto', 1),
(2, 'Restaurante Chino', 'China', 80, 'Comida China', 20.00, '+34912345671', '11:30', '22:30', 'abierto', 1),
(3, 'Café Mediterranean', 'Mediterranean', 50, 'Cafetería', 15.00, '+34912345672', '10:00', '20:00', 'abierto', 1);

INSERT INTO teatros VALUES 
(1, 'Teatro Legendario', 'Espectáculo de magia e ilusionismo', 'Mediterranean', 500, 'Magia', 45, 18.00, '16:00, 18:00, 20:00', 1),
(2, 'Show de Acción Pirata', 'Espectáculo de aventura pirata', 'Far West', 400, 'Acción', 30, 16.00, '15:00, 17:00, 19:00', 1);

INSERT INTO alojamientos VALUES 
(1, 'Hotel PortAventura', 'hotel', 200, 150.00, 'Hotel de 4 estrellas con vistas al parque', 'Mediterranean', 'disponible', 1),
(2, 'Bungalow Rural', 'bungalow', 50, 80.00, 'Alojamiento rústico de estilo mediterráneo', 'Mediterranean', 'disponible', 1),
(3, 'Apartamentos Deluxe', 'apartamento', 100, 120.00, 'Apartamentos modernos y lujosos', 'Mediterranean', 'disponible', 1);

INSERT INTO inventario VALUES 
(1, 'Camiseta PortAventura', 'mercancia', 500, 50, 5.00, 15.00, 'Proveedor A', CURRENT_TIMESTAMP, 1),
(2, 'Refrescos 1L', 'bebidas', 300, 30, 1.20, 3.50, 'Proveedor B', CURRENT_TIMESTAMP, 1),
(3, 'Hamburguesas congeladas', 'alimentos', 200, 20, 2.00, 8.00, 'Proveedor C', CURRENT_TIMESTAMP, 1),
(4, 'Desinfectante Industrial', 'limpieza', 100, 10, 3.50, NULL, 'Proveedor D', CURRENT_TIMESTAMP, 1);

INSERT INTO nominas VALUES 
(1, 1, 5, 2024, 2000, 50, 100, 200, 2150, CURRENT_TIMESTAMP, 'generada'),
(2, 2, 5, 2024, 1500, 20, 50, 100, 1570, CURRENT_TIMESTAMP, 'generada');
