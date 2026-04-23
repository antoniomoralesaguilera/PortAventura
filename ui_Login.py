import tkinter as tk
import sqlite3
import smtplib
from email.message import EmailMessage
import random
from tkinter import messagebox

#CREAMOS PANTALLA INICIAL Y CREAMOS CONEXION A BASE DE DATOS USUARIOS
root = tk.Tk()
root.title("PortAventura System")
root.attributes('-fullscreen', True)
usuarios_conexion = sqlite3.connect("Usuarios")
cursor = usuarios_conexion.cursor()

#FUNCIONES PRINCIPALES
def paginaPrincipal_out():
    root.destroy()

def iniciar_sesion():
    def page_inicioSesionSalir():
        page_inicioSesion.destroy()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Usuarios(
                   id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
                   nombre TEXT,
                   contraseña TEXT, 
                   rol TEXT)
""")
    #CREAMOS PAGINA DE INICIO DE SESION
    page_inicioSesion = tk.Toplevel(root)
    page_inicioSesion.title("Inicio de Sesión")
    page_inicioSesion.geometry("800x600")

    #CREAMOS FORMULARIO PARA OBTENER TODOS LOS DATOS DE INICIO DE SESIÓN
    #NOMBRE
    label_nombre = tk.Label(page_inicioSesion, text="NOMBRE")
    label_nombre.pack()

    entry_nombre = tk.Entry(page_inicioSesion)
    entry_nombre.pack()

    #CONTRASEÑA
    label_contraseña = tk.Label(page_inicioSesion, text="CONTRASEÑA")
    label_contraseña.pack()

    entry_contraseña = tk.Entry(page_inicioSesion)
    entry_contraseña.pack()

    #ROL
    




#CREAMOS MENU PRINCIPAL PARA EL REGISTRO Y EL INICIO DE LA APP
inicioSesion = tk.Button(root, text="Iniciar Sesión", command=)
inicioSesion.pack()

registro = tk.Button(root, text="Registrarse", command=)
registro.pack()

salir = tk.Button(root, text="SALIR", command=paginaPrincipal_out)
salir.pack()


usuarios_conexion.close()
root.mainloop()