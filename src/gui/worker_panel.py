"""
Panel de Trabajador
Gestión de tareas de mantenimiento, limpieza, y asignaciones
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from src.database import db_manager
from src.logger import logger_instance
from src.config import COLORS
from src.services import MantenimientoService

class WorkerPanel(tk.Frame):
    """Panel para trabajadores del parque"""
    
    def __init__(self, parent, usuario=None, on_logout=None):
        super().__init__(parent, bg=COLORS['bg_main'])
        
        self.usuario = usuario
        self.on_logout = on_logout
        
        # Obtener datos del trabajador
        try:
            self.trabajador = db_manager.get_trabajador_by_usuario(usuario.get('id_usuario'))
        except Exception:
            self.trabajador = None
        if not self.trabajador:
            # crear un objeto por defecto para evitar NoneType
            self.trabajador = {
                'id_trabajador': None,
                'numero_empleado': 'N/A',
                'departamento': 'N/A',
                'salario': 0.0,
                'especialidad': None,
                'nivel_certificacion': None
            }
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crea la interfaz del trabajador"""
        # Header
        header = self.create_header()
        header.pack(fill=tk.X)
        
        # Main content
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.create_tasks_tab(notebook)
        self.create_attractions_tab(notebook)
        self.create_schedule_tab(notebook)
        self.create_profile_tab(notebook)
    
    def create_header(self):
        """Crea el encabezado"""
        header = tk.Frame(self, bg=COLORS['primary'], height=60)
        header.pack_propagate(False)
        
        title = tk.Label(
            header,
            text=f"Panel de Trabajador - {self.usuario['nombre']} ({self.trabajador['departamento']})",
            font=("Arial", 14, "bold"),
            bg=COLORS['primary'],
            fg="white"
        )
        title.pack(side=tk.LEFT, padx=20, pady=15)
        
        btn_logout = tk.Button(
            header,
            text="Cerrar Sesión",
            command=self.logout,
            bg=COLORS['danger'],
            fg="white",
            font=("Arial", 10, "bold"),
            padx=15,
            pady=10
        )
        btn_logout.pack(side=tk.RIGHT, padx=20, pady=10)
        
        return header
    
    def create_tasks_tab(self, notebook):
        """Crea la pestaña de tareas asignadas"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="✅ Mis Tareas")
        
        # Filtros
        filter_frame = tk.Frame(frame, bg=COLORS['bg_main'])
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(filter_frame, text="Estado:", bg=COLORS['bg_main']).pack(side=tk.LEFT, padx=5)
        self.task_filter = ttk.Combobox(
            filter_frame,
            values=["Todas", "pendiente", "en_progreso", "completada"],
            state="readonly",
            width=15
        )
        self.task_filter.set("Todas")
        self.task_filter.pack(side=tk.LEFT, padx=5)
        self.task_filter.bind("<<ComboboxSelected>>", lambda e: self.load_tasks())
        
        tk.Button(frame, text="Actualizar", command=self.load_tasks, bg=COLORS['primary'], fg="white").pack(pady=5)
        
        # Tabla de tareas
        self.tasks_tree = ttk.Treeview(frame, columns=("ID", "Atracción", "Descripción", "Estado", "Prioridad", "Fecha"), height=15)
        self.tasks_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        cols = ["ID", "Atracción", "Descripción", "Estado", "Prioridad", "Fecha"]
        self.tasks_tree.column("#0", width=0, stretch=tk.NO)
        for i, col in enumerate(cols):
            width = 80 if col in ["ID", "Estado", "Prioridad"] else 120
            self.tasks_tree.column(col, anchor=tk.W, width=width)
            self.tasks_tree.heading(col, text=col, anchor=tk.W)
        
        # Bind para seleccionar tarea
        self.tasks_tree.bind("<Double-1>", self.on_task_selected)
        
        self.load_tasks()
    
    def load_tasks(self):
        """Carga las tareas del trabajador"""
        for item in self.tasks_tree.get_children():
            self.tasks_tree.delete(item)
        
        filtro = self.task_filter.get()
        
        query = """
            SELECT t.id_tarea, a.nombre, t.descripcion, t.estado, t.prioridad, t.fecha_creacion
            FROM tareas_mantenimiento t
            JOIN atracciones a ON t.id_atraccion = a.id_atraccion
            WHERE t.id_trabajador = ?
        """
        if not self.trabajador or not self.trabajador.get('id_trabajador'):
            return
        params = [self.trabajador['id_trabajador']]
        
        if filtro != "Todas":
            query += " AND t.estado = ?"
            params.append(filtro)
        
        query += " ORDER BY t.prioridad DESC, t.fecha_creacion ASC"
        
        tareas = db_manager.execute_query(query, params)
        
        for tarea in tareas:
            estado_color = 'pendiente' if tarea['estado'] == 'pendiente' else tarea['estado']
            self.tasks_tree.insert("", tk.END, values=(
                tarea['id_tarea'],
                tarea['nombre'],
                tarea['descripcion'][:40],
                tarea['estado'],
                tarea['prioridad'],
                tarea['fecha_creacion'][:10]
            ), tags=(estado_color,))
    
    def on_task_selected(self, event):
        """Maneja la selección de una tarea"""
        selection = self.tasks_tree.selection()
        if selection:
            item = selection[0]
            values = self.tasks_tree.item(item, 'values')
            id_tarea = values[0]
            
            # Obtener detalles de la tarea
            tarea = db_manager.execute_query(
                "SELECT * FROM tareas_mantenimiento WHERE id_tarea = ?",
                (id_tarea,),
                fetch_one=True
            )
            
            if tarea['estado'] == 'pendiente':
                if messagebox.askyesno("Tarea", f"¿Iniciar tarea: {values[1]}?"):
                    self.start_task(id_tarea)
            elif tarea['estado'] == 'en_progreso':
                if messagebox.askyesno("Tarea", f"¿Marcar como completada?"):
                    MantenimientoService.completar_tarea(id_tarea)
                    self.load_tasks()
                    messagebox.showinfo("Éxito", "Tarea completada")
    
    def start_task(self, id_tarea):
        """Inicia una tarea"""
        query = "UPDATE tareas_mantenimiento SET estado = 'en_progreso' WHERE id_tarea = ?"
        db_manager.execute_update(query, (id_tarea,))
        self.load_tasks()
        messagebox.showinfo("Éxito", "Tarea iniciada")
    
    def create_attractions_tab(self, notebook):
        """Crea la pestaña de atracciones que cuida"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🎢 Atracciones")
        
        # Tabla de atracciones asignadas
        attractions_tree = ttk.Treeview(frame, columns=("Nombre", "Zona", "Estado", "Capacidad"), height=15)
        attractions_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        for col in ["Nombre", "Zona", "Estado", "Capacidad"]:
            attractions_tree.column(col, anchor=tk.W, width=150)
            attractions_tree.heading(col, text=col, anchor=tk.W)
        
        # Según el departamento, mostrar atracciones relevantes
        departamento = self.trabajador.get('departamento') if self.trabajador else 'N/A'
        atracciones = db_manager.get_atracciones()
        
        for atr in atracciones[:5]:  # Mostrar primeras 5
            attractions_tree.insert("", tk.END, values=(
                atr['nombre'],
                atr['zona'],
                atr['estado'],
                atr['capacidad']
            ))
    
    def create_schedule_tab(self, notebook):
        """Crea la pestaña de horario de trabajo"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🕒 Horario")
        
        info_frame = tk.LabelFrame(frame, text="Tu Información", font=("Arial", 11, "bold"), bg=COLORS['bg_main'])
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Información del trabajador
        info_text = (
            f"Empleado #: {self.trabajador.get('numero_empleado', 'N/A')}\n"
            f"Departamento: {str(self.trabajador.get('departamento', 'N/A')).upper()}\n"
            f"Especialidad: {self.trabajador.get('especialidad') or 'N/A'}\n"
            f"Nivel Certificación: {self.trabajador.get('nivel_certificacion') or 'N/A'}\n"
            f"Salario Mensual: €{float(self.trabajador.get('salario') or 0):.2f}"
        )
        
        tk.Label(info_frame, text=info_text, font=("Arial", 10), bg=COLORS['bg_main'], justify=tk.LEFT).pack(anchor=tk.W, padx=10, pady=10)
        
        # Horario
        schedule_frame = tk.LabelFrame(frame, text="Horario de Trabajo", font=("Arial", 11, "bold"), bg=COLORS['bg_main'])
        schedule_frame.pack(fill=tk.X, padx=20, pady=10)
        
        horarios = [
            "Lunes - Viernes: 08:00 - 17:00 (Descanso: 13:00-14:00)",
            "Sábado: 08:00 - 16:00",
            "Domingo: Rotativo"
        ]
        
        for horario in horarios:
            tk.Label(schedule_frame, text=horario, font=("Arial", 10), bg=COLORS['bg_main']).pack(anchor=tk.W, padx=10, pady=5)
    
    def create_profile_tab(self, notebook):
        """Crea la pestaña de perfil"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="👤 Perfil")
        
        # Información personal
        profile_frame = tk.LabelFrame(frame, text="Información Personal", font=("Arial", 11, "bold"), bg=COLORS['bg_main'])
        profile_frame.pack(fill=tk.X, padx=20, pady=10)
        
        fecha_reg = self.usuario.get('fecha_registro', 'N/A')
        if fecha_reg:
            fecha_reg = str(fecha_reg)[:10]

        profile_text = (
            f"Nombre: {self.usuario.get('nombre', 'N/A')} {self.usuario.get('apellido', 'N/A')}\n"
            f"Email: {self.usuario.get('email', 'N/A')}\n"
            f"Teléfono: {self.usuario.get('telefono') or 'N/A'}\n"
            f"Rol: {str(self.usuario.get('rol', 'N/A')).upper()}\n"
            f"Fecha Registro: {fecha_reg or 'N/A'}"
        )
        
        tk.Label(profile_frame, text=profile_text, font=("Arial", 10), bg=COLORS['bg_main'], justify=tk.LEFT).pack(anchor=tk.W, padx=10, pady=10)
        
        # Botón cambiar contraseña
        btn_frame = tk.Frame(frame, bg=COLORS['bg_main'])
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(btn_frame, text="Cambiar Contraseña", command=self.change_password,
                 bg=COLORS['primary'], fg="white", width=20).pack(pady=5)
    
    def change_password(self):
        """Abre diálogo para cambiar contraseña"""
        messagebox.showinfo("Cambiar Contraseña", "Funcionalidad en desarrollo")
    
    def logout(self):
        """Cierra sesión"""
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas cerrar sesión?"):
            if self.on_logout:
                self.on_logout()
