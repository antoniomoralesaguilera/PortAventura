"""
Módulo de autenticación y verificación de email
Implementa login, registro y verificación mediante código enviado por email
"""

import hashlib
import secrets
import string
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta

from src.database import db_manager
from src.logger import logger_instance
from src.exceptions import (
    EmailDuplicadoError, 
    ContraseñaInvalidaError, 
    UsuarioNoEncontradoError,
    VerificacionePendienteError,
    DatosInvalidosError
)
from src.config import EMAIL_SMTP_SERVER, EMAIL_SMTP_PORT, EMAIL_SENDER, EMAIL_PASSWORD

class AuthenticationManager:
    """Gestor centralizado de autenticación"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AuthenticationManager, cls).__new__(cls)
        return cls._instance
    
    @staticmethod
    def hash_contraseña(contraseña):
        """Hash seguro de contraseña usando SHA-256"""
        salt = secrets.token_hex(16)
        hash_obj = hashlib.pbkdf2_hmac('sha256', contraseña.encode('utf-8'), salt.encode('utf-8'), 100000)
        return f"{salt}${hash_obj.hex()}"
    
    @staticmethod
    def verify_contraseña(contraseña, hash_contraseña):
        """Verifica una contraseña contra su hash"""
        try:
            salt, hash_almacenado = hash_contraseña.split('$')
            hash_nuevo = hashlib.pbkdf2_hmac('sha256', contraseña.encode('utf-8'), salt.encode('utf-8'), 100000)
            return hash_nuevo.hex() == hash_almacenado
        except:
            # Para contraseñas en texto plano (datos de prueba)
            return contraseña == hash_contraseña
    
    @staticmethod
    def validar_email(email):
        """Valida formato de email"""
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(patron, email) is not None
    
    @staticmethod
    def validar_contraseña(contraseña):
        """
        Valida que la contraseña cumpla requisitos mínimos:
        - Al menos 8 caracteres
        - Mayúscula, minúscula, número
        """
        if len(contraseña) < 8:
            return False, "La contraseña debe tener al menos 8 caracteres"
        if not any(c.isupper() for c in contraseña):
            return False, "Debe contener al menos una mayúscula"
        if not any(c.islower() for c in contraseña):
            return False, "Debe contener al menos una minúscula"
        if not any(c.isdigit() for c in contraseña):
            return False, "Debe contener al menos un dígito"
        return True, "Contraseña válida"
    
    @staticmethod
    def generar_codigo_verificacion():
        """Genera un código de verificación de 6 dígitos"""
        return ''.join(secrets.choice(string.digits) for _ in range(6))
    
    def registrar_usuario(self, nombre, apellido, email, contraseña, rol, telefono=None):
        """
        Registra un nuevo usuario en el sistema
        Retorna ID de usuario y código de verificación
        """
        # Validaciones
        if not self.validar_email(email):
            raise DatosInvalidosError("Email inválido")
        
        es_valida, msg = self.validar_contraseña(contraseña)
        if not es_valida:
            raise DatosInvalidosError(msg)
        
        if not nombre or not apellido:
            raise DatosInvalidosError("Nombre y apellido son requeridos")
        
        # Verificar que el email no exista
        usuario_existente = db_manager.get_usuario_by_email(email)
        if usuario_existente:
            logger_instance.warning(f"Intento de registro con email duplicado: {email}")
            raise EmailDuplicadoError(f"El email {email} ya está registrado")
        
        # Generar código de verificación
        codigo = self.generar_codigo_verificacion()
        
        # Hash de contraseña
        contraseña_hash = self.hash_contraseña(contraseña)
        
        # Crear usuario
        id_usuario = db_manager.create_usuario(
            nombre=nombre,
            apellido=apellido,
            email=email,
            contraseña=contraseña_hash,
            rol=rol,
            telefono=telefono,
            codigo_verificacion=codigo
        )
        
        logger_instance.info(f"Nuevo usuario registrado: {email} (ID: {id_usuario})")
        
        # Aquí se enviaría el email en producción
        self._enviar_codigo_verificacion(email, nombre, codigo)
        
        return id_usuario, codigo
    
    def _enviar_codigo_verificacion(self, email, nombre, codigo):
        """
        Envía el código de verificación por email
        En ambiente de desarrollo, solo log
        """
        try:
            # En producción, descomentar y configurar credenciales reales
            # self._send_email(email, codigo)
            
            # Para desarrollo: registrar en logs
            logger_instance.info(f"Código de verificación para {email}: {codigo}")
            
        except Exception as e:
            logger_instance.error(f"Error enviando email a {email}: {str(e)}")
    
    def _send_email(self, destinatario, codigo):
        """Envía email con código de verificación (producción)"""
        try:
            mensaje = MIMEMultipart()
            mensaje['From'] = EMAIL_SENDER
            mensaje['To'] = destinatario
            mensaje['Subject'] = 'Código de Verificación - PortAventura ERP'
            
            cuerpo = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <h2>¡Bienvenido a PortAventura!</h2>
                    <p>Tu código de verificación es:</p>
                    <h1 style="color: #FF6B35;">{codigo}</h1>
                    <p>Este código expira en 10 minutos.</p>
                    <hr>
                    <p><small>SmartPark Pro - Sistema de Gestión de PortAventura</small></p>
                </body>
            </html>
            """
            
            mensaje.attach(MIMEText(cuerpo, 'html'))
            
            # Conectar a SMTP y enviar
            # server = smtplib.SMTP(EMAIL_SMTP_SERVER, EMAIL_SMTP_PORT)
            # server.starttls()
            # server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            # server.send_message(mensaje)
            # server.quit()
            
            # logger_instance.info(f"Email de verificación enviado a {destinatario}")
        except Exception as e:
            logger_instance.error(f"Error en SMTP: {str(e)}")
    
    def verificar_codigo(self, id_usuario, codigo):
        """Verifica el código de verificación del usuario"""
        usuario = db_manager.get_usuario_by_id(id_usuario)
        
        if not usuario:
            raise UsuarioNoEncontradoError("Usuario no encontrado")
        
        if usuario['codigo_verificacion'] != codigo:
            logger_instance.warning(f"Código de verificación incorrecto para usuario {id_usuario}")
            raise DatosInvalidosError("Código de verificación incorrecto")
        
        # Marcar como verificado
        db_manager.verify_usuario(id_usuario)
        logger_instance.info(f"Usuario {id_usuario} verificado exitosamente")
        
        return True
    
    def login(self, email, contraseña):
        """
        Autentica un usuario
        Retorna los datos del usuario si es exitoso
        """
        usuario = db_manager.get_usuario_by_email(email)
        
        if not usuario:
            logger_instance.warning(f"Intento de login con email inexistente: {email}")
            raise UsuarioNoEncontradoError("Email o contraseña incorrectos")
        
        if not usuario['activo']:
            logger_instance.warning(f"Intento de login con usuario inactivo: {email}")
            raise UsuarioNoEncontradoError("Usuario inactivo")
        
        if not usuario['verificado']:
            logger_instance.info(f"Usuario no verificado intentando login: {email}")
            raise VerificacionePendienteError("Debe verificar su email para acceder")
        
        if not self.verify_contraseña(contraseña, usuario['contraseña']):
            logger_instance.warning(f"Contraseña incorrecta para: {email}")
            raise ContraseñaInvalidaError("Email o contraseña incorrectos")
        
        logger_instance.info(f"Login exitoso: {email}")
        return usuario
    
    def cambiar_contraseña(self, id_usuario, contraseña_actual, contraseña_nueva):
        """Cambia la contraseña de un usuario"""
        usuario = db_manager.get_usuario_by_id(id_usuario)
        
        if not usuario:
            raise UsuarioNoEncontradoError("Usuario no encontrado")
        
        if not self.verify_contraseña(contraseña_actual, usuario['contraseña']):
            raise ContraseñaInvalidaError("Contraseña actual incorrecta")
        
        es_valida, msg = self.validar_contraseña(contraseña_nueva)
        if not es_valida:
            raise DatosInvalidosError(msg)
        
        nueva_hash = self.hash_contraseña(contraseña_nueva)
        query = "UPDATE usuarios SET contraseña = ? WHERE id_usuario = ?"
        db_manager.execute_update(query, (nueva_hash, id_usuario))
        
        logger_instance.info(f"Contraseña actualizada para usuario {id_usuario}")
        return True

# Instancia global
auth_manager = AuthenticationManager()
