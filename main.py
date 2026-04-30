"""
Sistema ERP "SmartPark Pro" para PortAventura
Aplicación principal con GUI Tkinter y arquitectura MVC
"""

import tkinter as tk
from tkinter import messagebox
import threading
import traceback

from src.config import WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE, COLORS
from src.logger import logger_instance
from src.gui.login_window import LoginWindow
from src.gui.admin_panel import AdminPanel
from src.gui.worker_panel import WorkerPanel
from src.gui.client_panel import ClientPanel
from src.services import EventosService

class MainApplication:
    """Clase principal de la aplicación"""
    
    def __init__(self, root):
        self.root = root
        self.current_user = None
        self.current_panel = None
        
        # Configurar ventana principal
        self.root.title(WINDOW_TITLE)
        self.root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.root.resizable(True, True)
        
        # Configurar estilo
        self.root.configure(bg=COLORS['bg_main'])
        
        # Iniciar eventos aleatorios en segundo plano
        self.start_event_generator()
        
        # Mostrar ventana de login
        self.show_login_window()
        
        logger_instance.info("Aplicación PortAventura iniciada")
    
    def show_login_window(self):
        """Muestra la ventana de login"""
        # Limpiar panel anterior si existe
        if self.current_panel:
            self.current_panel.destroy()
        
        self.current_panel = LoginWindow(
            self.root,
            on_login=self.on_user_login,
            on_exit=self.root.quit
        )
        self.current_panel.pack(fill=tk.BOTH, expand=True)
    
    def on_user_login(self, usuario):
        """Callback cuando un usuario inicia sesión"""
        try:
            self.current_user = usuario
            logger_instance.info(f"Usuario {usuario.get('email')} inició sesión como {usuario.get('rol')}")

            # Mostrar panel según rol
            rol = usuario.get('rol') if isinstance(usuario, dict) else None
            if rol == 'administrador':
                self.show_admin_panel()
            elif rol == 'trabajador':
                self.show_worker_panel()
            elif rol == 'cliente':
                self.show_client_panel()
            else:
                logger_instance.error(f"Rol de usuario desconocido al iniciar sesión: {rol}")
                messagebox.showerror("Error", f"Rol de usuario desconocido: {rol}")
        except Exception as e:
            tb = traceback.format_exc()
            logger_instance.error(f"Error al gestionar login: {str(e)}\n{tb}")
            messagebox.showerror("Error", f"Se produjo un error al abrir el panel:\n{str(e)}")
    
    def show_admin_panel(self):
        """Muestra el panel de administrador"""
        if self.current_panel:
            try:
                self.current_panel.destroy()
            except Exception:
                pass

        try:
            self.current_panel = AdminPanel(
                self.root,
                usuario=self.current_user,
                on_logout=self.on_logout
            )
            self.current_panel.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            tb = traceback.format_exc()
            logger_instance.error(f"Error al crear AdminPanel: {str(e)}\n{tb}")
            messagebox.showerror("Error", f"No se pudo abrir el panel de administrador:\n{str(e)}")
    
    def show_worker_panel(self):
        """Muestra el panel de trabajador"""
        if self.current_panel:
            try:
                self.current_panel.destroy()
            except Exception:
                pass

        try:
            self.current_panel = WorkerPanel(
                self.root,
                usuario=self.current_user,
                on_logout=self.on_logout
            )
            self.current_panel.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            tb = traceback.format_exc()
            logger_instance.error(f"Error al crear WorkerPanel: {str(e)}\n{tb}")
            messagebox.showerror("Error", f"No se pudo abrir el panel de trabajador:\n{str(e)}")
    
    def show_client_panel(self):
        """Muestra el panel de cliente"""
        if self.current_panel:
            try:
                self.current_panel.destroy()
            except Exception:
                pass

        try:
            self.current_panel = ClientPanel(
                self.root,
                usuario=self.current_user,
                on_logout=self.on_logout
            )
            self.current_panel.pack(fill=tk.BOTH, expand=True)
        except Exception as e:
            tb = traceback.format_exc()
            logger_instance.error(f"Error al crear ClientPanel: {str(e)}\n{tb}")
            messagebox.showerror("Error", f"No se pudo abrir el panel de cliente:\n{str(e)}")
    
    def on_logout(self):
        """Callback cuando el usuario cierra sesión"""
        self.current_user = None
        logger_instance.info("Usuario cerró sesión")
        self.show_login_window()
    
    def start_event_generator(self):
        """Inicia el generador de eventos aleatorios en un thread"""
        def generate_events():
            import time
            while True:
                try:
                    # Generar evento cada 30 segundos
                    time.sleep(30)
                    evento = EventosService.generar_evento_aleatorio()
                    
                    if evento and self.current_user and self.current_user['rol'] == 'administrador':
                        # Notificar solo a admins (se puede mejorar con websockets)
                        logger_instance.warning(
                            f"Evento generado: {evento['tipo']} - Zona: {evento['zona']}"
                        )
                except Exception as e:
                    logger_instance.error(f"Error en generador de eventos: {str(e)}")
        
        thread = threading.Thread(target=generate_events, daemon=True)
        thread.start()

def main():
    """Función principal"""
    try:
        root = tk.Tk()
        app = MainApplication(root)
        root.mainloop()
    except Exception as e:
        logger_instance.critical(f"Error fatal: {str(e)}")
        raise

if __name__ == "__main__":
    main()
