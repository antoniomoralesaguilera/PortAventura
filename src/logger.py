"""
Módulo de logging del sistema
Registra todos los eventos del sistema en archivo externo con niveles diferenciados
"""

import logging
import os
from datetime import datetime

class LoggerManager:
    """Gestiona el logging centralizado del sistema"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(LoggerManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.log_dir = "logs"
        
        # Crear directorio de logs si no existe
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        
        # Configurar logger
        self.logger = logging.getLogger('PortAventura_ERP')
        self.logger.setLevel(logging.DEBUG)
        
        # Formato de log
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Handler para archivo
        log_file = os.path.join(self.log_dir, f'portaventura_{datetime.now().strftime("%Y%m%d")}.log')
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # Handler para consola
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def get_logger(self):
        """Retorna la instancia del logger"""
        return self.logger
    
    def info(self, message):
        """Log de información"""
        self.logger.info(message)
    
    def warning(self, message):
        """Log de advertencia"""
        self.logger.warning(message)
    
    def error(self, message):
        """Log de error"""
        self.logger.error(message)
    
    def critical(self, message):
        """Log de error crítico"""
        self.logger.critical(message)
    
    def debug(self, message):
        """Log de debug"""
        self.logger.debug(message)

# Instancia global del logger
logger_instance = LoggerManager()
