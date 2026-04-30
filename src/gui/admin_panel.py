"""
Panel de Administrador
Gestión completa del sistema: RRHH, atracciones, reportes, inventario
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from datetime import datetime, timedelta
import os
import shutil

from src.database import db_manager
from src.logger import logger_instance
from src.config import COLORS, DATABASE_PATH, LOG_DIR
from src.services import EventosService, InventarioService

class AdminPanel(tk.Frame):
    """Panel de administración del sistema"""
    
    def __init__(self, parent, usuario=None, on_logout=None):
        super().__init__(parent, bg=COLORS['bg_main'])
        
        self.usuario = usuario
        self.on_logout = on_logout
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crea la interfaz del administrador"""
        # Header
        header = self.create_header()
        header.pack(fill=tk.X)
        
        # Main content con notebook
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.create_dashboard_tab(notebook)
        self.create_workers_tab(notebook)
        self.create_attractions_tab(notebook)
        self.create_inventory_tab(notebook)
        self.create_reports_tab(notebook)
        self.create_events_tab(notebook)
        self.create_settings_tab(notebook)
    
    def create_header(self):
        """Crea el encabezado"""
        header = tk.Frame(self, bg=COLORS['primary'], height=60)
        header.pack_propagate(False)
        
        # Título
        title = tk.Label(
            header,
            text=f"Panel de Administrador - Bienvenido {self.usuario['nombre']}",
            font=("Arial", 14, "bold"),
            bg=COLORS['primary'],
            fg="white"
        )
        title.pack(side=tk.LEFT, padx=20, pady=15)
        
        # Botón logout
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
    
    def create_dashboard_tab(self, notebook):
        """Crea la pestaña de dashboard con estadísticas"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="📊 Dashboard")
        
        # Estadísticas generales
        stats_frame = tk.LabelFrame(frame, text="Estadísticas del Día", font=("Arial", 11, "bold"), bg=COLORS['bg_main'])
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Actualizar stats
        self.update_dashboard_stats(stats_frame)
        
        # Botón refresh
        btn_refresh = tk.Button(
            frame,
            text="Actualizar",
            command=lambda: self.update_dashboard_stats(stats_frame),
            bg=COLORS['primary'],
            fg="white"
        )
        btn_refresh.pack(pady=10)

    def generate_daily_report(self):
        stats = db_manager.get_estadisticas_diarias()
        texto = (
            f"Ingresos Entradas: €{stats['ingresos_entradas'] or 0:.2f}\n"
            f"Ingresos Alojamiento: €{stats['ingresos_alojamiento'] or 0:.2f}\n"
            f"Ingresos Restaurantes: €{stats['ingresos_restaurantes'] or 0:.2f}\n"
            f"Ingresos Teatro: €{stats['ingresos_teatro'] or 0:.2f}\n"
            f"Tickets Vendidos: {stats['tickets_vendidos'] or 0}\n"
        )
        messagebox.showinfo("Reporte Diario", texto)
    
    def update_dashboard_stats(self, container):
        """Actualiza las estadísticas del dashboard"""
        # Limpiar
        for widget in container.winfo_children():
            widget.destroy()
        
        # Obtener datos
        stats = db_manager.get_estadisticas_diarias()
        
        # Mostrar en grid
        datos = [
            ("💰 Ingresos Entradas", f"€{stats['ingresos_entradas'] or 0:.2f}"),
            ("🏨 Ingresos Alojamiento", f"€{stats['ingresos_alojamiento'] or 0:.2f}"),
            ("🍽️ Ingresos Restaurantes", f"€{stats['ingresos_restaurantes'] or 0:.2f}"),
            ("🎭 Ingresos Teatro", f"€{stats['ingresos_teatro'] or 0:.2f}"),
            ("🎫 Tickets Vendidos", f"{stats['tickets_vendidos'] or 0}"),
            ("🏨 Alojamientos Reservados", f"{stats['alojamientos_reservados'] or 0}"),
        ]
        
        ingresos_totales = (stats['ingresos_entradas'] or 0) + (stats['ingresos_alojamiento'] or 0) + \
                          (stats['ingresos_restaurantes'] or 0) + (stats['ingresos_teatro'] or 0)
        
        datos.append(("✅ Ingresos Totales", f"€{ingresos_totales:.2f}"))
        
        for i, (label, valor) in enumerate(datos):
            row = i // 2
            col = i % 2
            
            frame_stat = tk.Frame(container, bg="white", relief=tk.RAISED, bd=1)
            frame_stat.grid(row=row, column=col, padx=10, pady=10, sticky="ew")
            container.grid_columnconfigure(0, weight=1)
            container.grid_columnconfigure(1, weight=1)
            
            tk.Label(frame_stat, text=label, font=("Arial", 11, "bold"), bg="white").pack(anchor=tk.W, padx=10, pady=8)
            tk.Label(frame_stat, text=valor, font=("Arial", 14, "bold"), fg=COLORS['primary'], bg="white").pack(anchor=tk.W, padx=10, pady=5)
    
    def create_workers_tab(self, notebook):
        """Crea la pestaña de gestión de trabajadores"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="👥 Trabajadores")
        
        # Botones de acción
        btn_frame = tk.Frame(frame, bg=COLORS['bg_main'])
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(btn_frame, text="Nuevo Trabajador", bg=COLORS['success'], fg="white",
                 command=lambda: messagebox.showinfo("Info", "Crear nuevo trabajador")).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Ver Trabajadores", bg=COLORS['primary'], fg="white",
                 command=self.view_workers).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Generar Nóminas", bg=COLORS['warning'], fg="white",
                 command=lambda: messagebox.showinfo("Info", "Generar nóminas")).pack(side=tk.LEFT, padx=5)
        
        # Tabla de trabajadores
        self.workers_tree = ttk.Treeview(frame, columns=("ID", "Nombre", "Depto", "Salario"), height=15)
        self.workers_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.workers_tree.column("#0", width=0, stretch=tk.NO)
        self.workers_tree.column("ID", anchor=tk.W, width=40)
        self.workers_tree.column("Nombre", anchor=tk.W, width=150)
        self.workers_tree.column("Depto", anchor=tk.W, width=100)
        self.workers_tree.column("Salario", anchor=tk.W, width=100)
        
        self.workers_tree.heading("#0", text="", anchor=tk.W)
        self.workers_tree.heading("ID", text="ID", anchor=tk.W)
        self.workers_tree.heading("Nombre", text="Nombre", anchor=tk.W)
        self.workers_tree.heading("Depto", text="Departamento", anchor=tk.W)
        self.workers_tree.heading("Salario", text="Salario", anchor=tk.W)
        
        self.view_workers()

    def create_reports_tab(self, notebook):
        """Crea la pestaña de reportes"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="📈 Reportes")
        tk.Label(frame, text="Reportes del Sistema", font=("Arial", 12, "bold"), bg=COLORS['bg_main']).pack(pady=10)

        tk.Button(frame, text="Reporte Diario", bg=COLORS['primary'], fg="white", width=30,
                  command=self.generate_daily_report).pack(pady=5)
        tk.Button(frame, text="Reporte Mensual", bg=COLORS['primary'], fg="white", width=30,
                  command=lambda: messagebox.showinfo("Reporte Mensual", "Funcionalidad en desarrollo")).pack(pady=5)
        tk.Button(frame, text="Análisis de Ocupación", bg=COLORS['primary'], fg="white", width=30,
                  command=lambda: messagebox.showinfo("Ocupación", "Funcionalidad en desarrollo")).pack(pady=5)
        tk.Button(frame, text="Ingresos por Zona", bg=COLORS['primary'], fg="white", width=30,
                  command=lambda: messagebox.showinfo("Ingresos por Zona", "Funcionalidad en desarrollo")).pack(pady=5)
        tk.Button(frame, text="Desempeño de Atracciones", bg=COLORS['primary'], fg="white", width=30,
                  command=lambda: messagebox.showinfo("Desempeño", "Funcionalidad en desarrollo")).pack(pady=5)
    
    def view_workers(self):
        """Carga los trabajadores en la tabla"""
        for item in self.workers_tree.get_children():
            self.workers_tree.delete(item)
        
        trabajadores = db_manager.execute_query("""
            SELECT t.id_trabajador, u.nombre, u.apellido, t.departamento, t.salario
            FROM trabajadores t
            JOIN usuarios u ON t.id_usuario = u.id_usuario
            WHERE t.activo = 1
            ORDER BY u.nombre
        """)
        
        for trab in trabajadores:
            self.workers_tree.insert("", tk.END, values=(
                trab['id_trabajador'],
                f"{trab['nombre']} {trab['apellido']}",
                trab['departamento'],
                f"€{trab['salario']:.2f}"
            ))
    
    def create_attractions_tab(self, notebook):
        """Crea la pestaña de gestión de atracciones"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🎢 Atracciones")
        
        # Controles
        ctrl_frame = tk.Frame(frame, bg=COLORS['bg_main'])
        ctrl_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(ctrl_frame, text="Estado:", bg=COLORS['bg_main']).pack(side=tk.LEFT, padx=5)
        self.attractions_filter = ttk.Combobox(ctrl_frame, values=["Todas", "operativa", "mantenimiento", "cerrada", "averiada"], state="readonly", width=15)
        self.attractions_filter.set("Todas")
        self.attractions_filter.pack(side=tk.LEFT, padx=5)
        self.attractions_filter.bind("<<ComboboxSelected>>", lambda e: self.view_attractions())
        
        # Tabla
        self.attractions_tree = ttk.Treeview(frame, columns=("ID", "Nombre", "Zona", "Estado", "Ocupacion"), height=15)
        self.attractions_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.attractions_tree.column("#0", width=0, stretch=tk.NO)
        self.attractions_tree.column("ID", anchor=tk.W, width=40)
        self.attractions_tree.column("Nombre", anchor=tk.W, width=150)
        self.attractions_tree.column("Zona", anchor=tk.W, width=120)
        self.attractions_tree.column("Estado", anchor=tk.W, width=120)
        self.attractions_tree.column("Ocupacion", anchor=tk.W, width=100)
        
        for col in ["ID", "Nombre", "Zona", "Estado", "Ocupacion"]:
            self.attractions_tree.heading(col, text=col, anchor=tk.W)
        
        self.view_attractions()
    
    def view_attractions(self):
        """Carga las atracciones en la tabla"""
        for item in self.attractions_tree.get_children():
            self.attractions_tree.delete(item)
        
        filtro = self.attractions_filter.get()
        
        if filtro == "Todas":
            atracciones = db_manager.get_atracciones()
        else:
            atracciones = db_manager.get_atracciones(estado=filtro)
        
        for atr in atracciones:
            self.attractions_tree.insert("", tk.END, values=(
                atr['id_atraccion'],
                atr['nombre'],
                atr['zona'],
                atr['estado'],
                f"0/{ atr['capacidad']}"
            ))
    
    def create_inventory_tab(self, notebook):
        """Crea la pestaña de inventario"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="📦 Inventario")
        
        # Botones
        btn_frame = tk.Frame(frame, bg=COLORS['bg_main'])
        btn_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(btn_frame, text="Nuevo Artículo", bg=COLORS['success'], fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Ver Bajo Stock", bg=COLORS['warning'], fg="white",
                 command=self.view_low_stock).pack(side=tk.LEFT, padx=5)
        
        # Tabla
        self.inventory_tree = ttk.Treeview(frame, columns=("ID", "Artículo", "Categoría", "Stock", "Mínimo", "Precio"), height=15)
        self.inventory_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.inventory_tree.column("#0", width=0, stretch=tk.NO)
        cols = ["ID", "Artículo", "Categoría", "Stock", "Mínimo", "Precio"]
        for col in cols:
            self.inventory_tree.column(col, anchor=tk.W, width=100)
            self.inventory_tree.heading(col, text=col, anchor=tk.W)
        
        self.view_inventory()
    
    def view_inventory(self):
        """Carga inventario en tabla"""
        for item in self.inventory_tree.get_children():
            self.inventory_tree.delete(item)
        
        inventory = db_manager.execute_query("""
            SELECT id_inventario, nombre_articulo, categoria, cantidad, cantidad_minima, precio_venta
            FROM inventario WHERE activo = 1
        """)
        
        for item in inventory:
            self.inventory_tree.insert("", tk.END, values=(
                item['id_inventario'],
                item['nombre_articulo'],
                item['categoria'],
                item['cantidad'],
                item['cantidad_minima'],
                f"€{item['precio_venta'] or 0:.2f}"
            ))
    
    def view_low_stock(self):
        """Muestra artículos con stock bajo"""
        messagebox.showinfo("Stock Bajo", InventarioService.obtener_articulos_bajo_minimo())
    
    def create_reports_tab(self, notebook):
        """Crea la pestaña de reportes"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="📈 Reportes")
        
        tk.Label(frame, text="Reportes del Sistema", font=("Arial", 12, "bold"), bg=COLORS['bg_main']).pack(pady=10)
        
        # Opciones de reportes
        tk.Button(frame, text="Reporte Diario", bg=COLORS['primary'], fg="white", width=30).pack(pady=5)
        tk.Button(frame, text="Reporte Mensual", bg=COLORS['primary'], fg="white", width=30).pack(pady=5)
        tk.Button(frame, text="Análisis de Ocupación", bg=COLORS['primary'], fg="white", width=30).pack(pady=5)
        tk.Button(frame, text="Ingresos por Zona", bg=COLORS['primary'], fg="white", width=30).pack(pady=5)
        tk.Button(frame, text="Desempeño de Atracciones", bg=COLORS['primary'], fg="white", width=30).pack(pady=5)
    
    def create_events_tab(self, notebook):
        """Crea la pestaña de eventos del sistema"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="⚠️ Eventos")
        
        # Tabla de eventos
        self.events_tree = ttk.Treeview(frame, columns=("ID", "Tipo", "Zona", "Gravedad", "Fecha"), height=15)
        self.events_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        for col in ["ID", "Tipo", "Zona", "Gravedad", "Fecha"]:
            self.events_tree.column(col, anchor=tk.W, width=100)
            self.events_tree.heading(col, text=col, anchor=tk.W)
        
        self.load_events()
        
        # Botón refresh
        tk.Button(frame, text="Actualizar", command=self.load_events).pack(pady=10)
    
    def load_events(self):
        """Carga eventos activos"""
        for item in self.events_tree.get_children():
            self.events_tree.delete(item)
        
        eventos = db_manager.execute_query("""
            SELECT id_evento, tipo_evento, zona_afectada, gravedad, fecha_evento
            FROM eventos_sistema WHERE resuelto = 0
            ORDER BY fecha_evento DESC LIMIT 20
        """)
        
        for evento in eventos:
            self.events_tree.insert("", tk.END, values=(
                evento['id_evento'],
                evento['tipo_evento'],
                evento['zona_afectada'] or "N/A",
                evento['gravedad'],
                evento['fecha_evento'][:10]
            ))
    
    def create_settings_tab(self, notebook):
        """Crea la pestaña de configuración"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="⚙️ Configuración")
        
        tk.Label(frame, text="Configuración del Sistema", font=("Arial", 12, "bold"), bg=COLORS['bg_main']).pack(pady=10)
        
        tk.Button(frame, text="Backup de Base de Datos", bg=COLORS['primary'], fg="white", width=30,
                  command=self.backup_database).pack(pady=5)
        tk.Button(frame, text="Ver Logs del Sistema", bg=COLORS['primary'], fg="white", width=30,
                  command=self.view_logs).pack(pady=5)
        tk.Button(frame, text="Cambiar Contraseña", bg=COLORS['primary'], fg="white", width=30,
                  command=lambda: messagebox.showinfo("Cambiar Contraseña", "Funcionalidad en desarrollo")).pack(pady=5)
        tk.Button(frame, text="Auditoría del Sistema", bg=COLORS['primary'], fg="white", width=30,
                  command=self.view_logs).pack(pady=5)

    def backup_database(self):
        try:
            backups_dir = os.path.join(os.path.dirname(DATABASE_PATH), 'backups')
            os.makedirs(backups_dir, exist_ok=True)
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            dest = os.path.join(backups_dir, f'portaventura_backup_{timestamp}.db')
            shutil.copy2(DATABASE_PATH, dest)
            logger_instance.info(f"Copia de seguridad creada: {dest}")
            messagebox.showinfo("Backup", f"Backup creado:\n{dest}")
        except Exception as e:
            logger_instance.error(f"Error al crear backup: {str(e)}")
            messagebox.showerror("Error", f"No se pudo crear backup:\n{str(e)}")

    def view_logs(self):
        try:
            # Buscar el log más reciente en el directorio de logs
            log_dir = LOG_DIR if 'LOG_DIR' in globals() else os.path.join(os.path.dirname(__file__), '..', 'logs')
            files = []
            if os.path.exists(log_dir):
                for f in os.listdir(log_dir):
                    if f.startswith('portaventura_') and f.endswith('.log'):
                        files.append(os.path.join(log_dir, f))
            files.sort(key=os.path.getmtime, reverse=True)
            if not files:
                messagebox.showinfo("Logs", "No se encontraron archivos de log.")
                return

            latest = files[0]
            with open(latest, 'r', encoding='utf-8') as fh:
                lines = fh.readlines()[-500:]

            # Mostrar en una ventana con scrolledtext
            top = tk.Toplevel(self)
            top.title(f"Logs - {os.path.basename(latest)}")
            st = scrolledtext.ScrolledText(top, width=120, height=30)
            st.pack(fill=tk.BOTH, expand=True)
            st.insert(tk.END, ''.join(lines))
            st.configure(state='disabled')
        except Exception as e:
            logger_instance.error(f"Error mostrando logs: {str(e)}")
            messagebox.showerror("Error", f"No se pudieron mostrar los logs:\n{str(e)}")
    
    def logout(self):
        """Cierra sesión"""
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas cerrar sesión?"):
            if self.on_logout:
                self.on_logout()
