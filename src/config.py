"""
Módulo de configuración centralizada del sistema
"""

import os
from pathlib import Path

# Rutas base
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / 'data'
LOG_DIR = BASE_DIR / 'logs'
ASSETS_DIR = BASE_DIR / 'assets'

# Configuración de BD
DATABASE_PATH = str(DATA_DIR / 'portaventura.db')
SCHEMA_PATH = str(DATA_DIR / 'portaventura_schema.sql')

# Configuración de Email
EMAIL_SMTP_SERVER = "smtp.gmail.com"
EMAIL_SMTP_PORT = 587
EMAIL_SENDER = "your_email@gmail.com"  # Cambiar con email real
EMAIL_PASSWORD = "your_app_password"   # Cambiar con contraseña de app

# Configuración de GUI
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
WINDOW_TITLE = "PortAventura ERP - SmartPark Pro"

# Temas y colores
COLORS = {
    'primary': '#FF6B35',      # Naranja PortAventura
    'secondary': '#00A9CE',    # Azul
    'success': '#28A745',
    'danger': '#DC3545',
    'warning': '#FFC107',
    'bg_main': '#F8F9FA',
    'text': '#212529',
    'border': '#DEE2E6'
}

# Configuración de zonas del parque
ZONAS_PARQUE = [
    'Mediterranean',
    'Far West',
    'China',
    'SésamoAventura',
    'FantasiaLand'
]

# Configuración de roles
ROLES_USUARIO = {
    'cliente': 'Cliente',
    'trabajador': 'Trabajador',
    'administrador': 'Administrador'
}

# Configuración de departamentos
DEPARTAMENTOS = [
    'mantenimiento',
    'limpieza',
    'taquilla',
    'seguridad',
    'gerencia'
]

# Configuración de tipos de entrada
TIPOS_ENTRADA = {
    'diaria': {'duracion': 1, 'precio_base': 35.00},
    '2dias': {'duracion': 2, 'precio_base': 60.00},
    'anual': {'duracion': 365, 'precio_base': 200.00},
    'grupo': {'duracion': 1, 'precio_base': 25.00}  # Por persona
}

# Configuración de IVA
IVA_PORCENTAJE = 0.21

# Requisitos mínimos de altura por atracción
REQUISITOS_ALTURA = {
    'BueBo': 130,
    'Shambhala': 140,
    'Tutuki Splash': 90,
    'SésamoAventura Encantada': 80
}
