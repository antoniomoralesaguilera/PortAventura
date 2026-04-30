"""
Ventana de Login y Registro
Implementa autenticación con verificación de email
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from src.authentication import auth_manager
from src.database import db_manager
from src.config import COLORS
from src.logger import logger_instance
from src.exceptions import (
    EmailDuplicadoError,
    DatosInvalidosError,
    VerificacionePendienteError,
    ContraseñaInvalidaError,
    UsuarioNoEncontradoError
)

class LoginWindow(tk.Frame):
    """Ventana de login con tabs para login y registro"""
    
    def __init__(self, parent, on_login=None, on_exit=None):
        super().__init__(parent, bg=COLORS['bg_main'])
        
        self.on_login = on_login
        self.on_exit = on_exit
        self.parent = parent
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crea la interfaz de login"""
        # Header
        header = tk.Frame(self, bg=COLORS['primary'], height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title = tk.Label(
            header,
            text="🎢 PortAventura - SmartPark Pro",
            font=("Arial", 20, "bold"),
            bg=COLORS['primary'],
            fg="white"
        )
        title.pack(pady=20)
        
        # Notebook (tabs)
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Tab de Login
        self.login_frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(self.login_frame, text="Iniciar Sesión")
        self.create_login_tab()
        
        # Tab de Registro
        self.register_frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(self.register_frame, text="Registrarse")
        self.create_register_tab()
        
        # Tab de Verificación
        self.verify_frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(self.verify_frame, text="Verificar Código")
        self.create_verify_tab()
    
    def create_login_tab(self):
        """Crea la pestaña de login"""
        frame = tk.Frame(self.login_frame, bg=COLORS['bg_main'])
        frame.pack(padx=40, pady=40)
        
        # Email
        tk.Label(frame, text="Email:", font=("Arial", 12), bg=COLORS['bg_main']).grid(row=0, column=0, sticky=tk.W, pady=10)
        self.login_email = tk.Entry(frame, width=30, font=("Arial", 10))
        self.login_email.grid(row=0, column=1, pady=10)
        
        # Contraseña
        tk.Label(frame, text="Contraseña:", font=("Arial", 12), bg=COLORS['bg_main']).grid(row=1, column=0, sticky=tk.W, pady=10)
        self.login_password = tk.Entry(frame, width=30, font=("Arial", 10), show="*")
        self.login_password.grid(row=1, column=1, pady=10)
        
        # Botón Login
        btn_login = tk.Button(
            frame,
            text="Iniciar Sesión",
            command=self.do_login,
            bg=COLORS['primary'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=30,
            pady=10
        )
        btn_login.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Mensaje de ayuda
        help_text = tk.Label(
            frame,
            text="Usuario de prueba:\nEmail: admin@portaventura.com\nContraseña: admin123",
            font=("Arial", 9),
            bg=COLORS['bg_main'],
            fg=COLORS['text']
        )
        help_text.grid(row=3, column=0, columnspan=2, pady=10)
    
    def create_register_tab(self):
        """Crea la pestaña de registro"""
        frame = tk.Frame(self.register_frame, bg=COLORS['bg_main'])
        frame.pack(padx=40, pady=20)
        
        # Nombre
        tk.Label(frame, text="Nombre:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=0, column=0, sticky=tk.W, pady=8)
        self.reg_nombre = tk.Entry(frame, width=30, font=("Arial", 10))
        self.reg_nombre.grid(row=0, column=1, pady=8)
        
        # Apellido
        tk.Label(frame, text="Apellido:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=1, column=0, sticky=tk.W, pady=8)
        self.reg_apellido = tk.Entry(frame, width=30, font=("Arial", 10))
        self.reg_apellido.grid(row=1, column=1, pady=8)
        
        # Email
        tk.Label(frame, text="Email:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=2, column=0, sticky=tk.W, pady=8)
        self.reg_email = tk.Entry(frame, width=30, font=("Arial", 10))
        self.reg_email.grid(row=2, column=1, pady=8)
        
        # Teléfono
        tk.Label(frame, text="Teléfono:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=3, column=0, sticky=tk.W, pady=8)
        self.reg_telefono = tk.Entry(frame, width=30, font=("Arial", 10))
        self.reg_telefono.grid(row=3, column=1, pady=8)
        
        # Contraseña
        tk.Label(frame, text="Contraseña:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=4, column=0, sticky=tk.W, pady=8)
        self.reg_password = tk.Entry(frame, width=30, font=("Arial", 10), show="*")
        self.reg_password.grid(row=4, column=1, pady=8)
        
        # Repetir Contraseña
        tk.Label(frame, text="Repetir Contraseña:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=5, column=0, sticky=tk.W, pady=8)
        self.reg_password2 = tk.Entry(frame, width=30, font=("Arial", 10), show="*")
        self.reg_password2.grid(row=5, column=1, pady=8)
        
        # Rol
        tk.Label(frame, text="Tipo de Cuenta:", font=("Arial", 11), bg=COLORS['bg_main']).grid(row=6, column=0, sticky=tk.W, pady=8)
        self.reg_rol = ttk.Combobox(frame, values=["cliente", "trabajador"], width=27, font=("Arial", 10), state="readonly")
        self.reg_rol.set("cliente")
        self.reg_rol.grid(row=6, column=1, pady=8)
        
        # Términos
        self.reg_terms = tk.BooleanVar()
        cb_terms = tk.Checkbutton(
            frame,
            text="Acepto los términos y condiciones",
            variable=self.reg_terms,
            bg=COLORS['bg_main'],
            font=("Arial", 9)
        )
        cb_terms.grid(row=7, column=0, columnspan=2, pady=10)
        
        # Botón Registrarse
        btn_register = tk.Button(
            frame,
            text="Registrarse",
            command=self.do_register,
            bg=COLORS['primary'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=30,
            pady=10
        )
        btn_register.grid(row=8, column=0, columnspan=2, pady=20)
        
        # Requisitos
        req_text = tk.Label(
            frame,
            text="Requisitos de contraseña:\n• Mínimo 8 caracteres\n• Una mayúscula y una minúscula\n• Al menos un número",
            font=("Arial", 8),
            bg=COLORS['bg_main'],
            fg=COLORS['text'],
            justify=tk.LEFT
        )
        req_text.grid(row=9, column=0, columnspan=2, pady=10)
    
    def create_verify_tab(self):
        """Crea la pestaña de verificación"""
        frame = tk.Frame(self.verify_frame, bg=COLORS['bg_main'])
        frame.pack(padx=40, pady=40)
        
        tk.Label(
            frame,
            text="Verificar Email",
            font=("Arial", 14, "bold"),
            bg=COLORS['bg_main']
        ).pack(pady=10)
        
        tk.Label(
            frame,
            text="Se te ha enviado un código a tu email.\nIngresa el código para verificar tu cuenta:",
            font=("Arial", 10),
            bg=COLORS['bg_main'],
            justify=tk.CENTER
        ).pack(pady=10)
        
        # Email
        tk.Label(frame, text="Email:", font=("Arial", 11), bg=COLORS['bg_main']).pack(anchor=tk.W, pady=(10, 5))
        self.verify_email = tk.Entry(frame, width=40, font=("Arial", 10))
        self.verify_email.pack(pady=5)
        
        # Código
        tk.Label(frame, text="Código (6 dígitos):", font=("Arial", 11), bg=COLORS['bg_main']).pack(anchor=tk.W, pady=(10, 5))
        self.verify_code = tk.Entry(frame, width=40, font=("Arial", 10))
        self.verify_code.pack(pady=5)
        
        # Botón Verificar
        btn_verify = tk.Button(
            frame,
            text="Verificar",
            command=self.do_verify,
            bg=COLORS['primary'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=40,
            pady=10
        )
        btn_verify.pack(pady=20)
    
    def do_login(self):
        """Realiza el login"""
        email = self.login_email.get().strip()
        contraseña = self.login_password.get()
        
        if not email or not contraseña:
            messagebox.showerror("Error", "Completa todos los campos")
            return
        
        try:
            usuario = auth_manager.login(email, contraseña)
            logger_instance.info(f"Login exitoso: {email}")
            
            if self.on_login:
                self.on_login(usuario)
        
        except VerificacionePendienteError:
            messagebox.showerror(
                "Verificación Pendiente",
                "Tu email aún no ha sido verificado.\nRevisa tu correo y verifica tu cuenta en la pestaña 'Verificar Código'"
            )
        except ContraseñaInvalidaError:
            messagebox.showerror("Error", "Email o contraseña incorrectos")
        except UsuarioNoEncontradoError:
            messagebox.showerror("Error", "Usuario no encontrado")
        except Exception as e:
            messagebox.showerror("Error", f"Error al iniciar sesión: {str(e)}")
    
    def do_register(self):
        """Realiza el registro"""
        nombre = self.reg_nombre.get().strip()
        apellido = self.reg_apellido.get().strip()
        email = self.reg_email.get().strip()
        telefono = self.reg_telefono.get().strip()
        password = self.reg_password.get()
        password2 = self.reg_password2.get()
        rol = self.reg_rol.get()
        
        # Validaciones
        if not all([nombre, apellido, email, password, rol]):
            messagebox.showerror("Error", "Completa todos los campos requeridos")
            return
        
        if password != password2:
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
        
        if not self.reg_terms.get():
            messagebox.showerror("Error", "Debes aceptar los términos y condiciones")
            return
        
        try:
            id_usuario, codigo_verificacion = auth_manager.registrar_usuario(
                nombre=nombre,
                apellido=apellido,
                email=email,
                contraseña=password,
                rol=rol,
                telefono=telefono
            )
            
            messagebox.showinfo(
                "Registro Exitoso",
                f"¡Registro completado!\n\n"
                f"Se ha enviado un código de verificación a:\n{email}\n\n"
                f"Código para pruebas: {codigo_verificacion}\n\n"
                f"Usa la pestaña 'Verificar Código' para activar tu cuenta."
            )
            
            # Limpiar campos
            self.reg_nombre.delete(0, tk.END)
            self.reg_apellido.delete(0, tk.END)
            self.reg_email.delete(0, tk.END)
            self.reg_telefono.delete(0, tk.END)
            self.reg_password.delete(0, tk.END)
            self.reg_password2.delete(0, tk.END)
        
        except EmailDuplicadoError:
            messagebox.showerror("Error", "El email ya está registrado")
        except DatosInvalidosError as e:
            messagebox.showerror("Error de Validación", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error en el registro: {str(e)}")
    
    def do_verify(self):
        """Verifica el código enviado al email"""
        email = self.verify_email.get().strip()
        codigo = self.verify_code.get().strip()
        
        if not email or not codigo:
            messagebox.showerror("Error", "Completa todos los campos")
            return
        
        try:
            usuario = db_manager.get_usuario_by_email(email)
            if not usuario:
                messagebox.showerror("Error", "Email no encontrado")
                return
            
            auth_manager.verificar_codigo(usuario['id_usuario'], codigo)
            
            messagebox.showinfo(
                "Verificación Exitosa",
                f"¡Email verificado correctamente!\n\nAhora puedes iniciar sesión"
            )
            
            # Limpiar campos
            self.verify_email.delete(0, tk.END)
            self.verify_code.delete(0, tk.END)
        
        except DatosInvalidosError:
            messagebox.showerror("Error", "Código de verificación incorrecto")
        except Exception as e:
            messagebox.showerror("Error", f"Error en verificación: {str(e)}")
