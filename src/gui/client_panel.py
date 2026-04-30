"""
Panel de Cliente
Compra de entradas, reservas de hoteles, restaurantes y teatros
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta

from src.database import db_manager
from src.logger import logger_instance
from src.config import COLORS, TIPOS_ENTRADA
from src.services import TiqueteriaService, ReservasService
from src.exceptions import ReservaConflictoError

class ClientPanel(tk.Frame):
    """Panel para clientes del parque"""
    
    def __init__(self, parent, usuario=None, on_logout=None):
        super().__init__(parent, bg=COLORS['bg_main'])
        
        self.usuario = usuario
        self.on_logout = on_logout
        
        # Obtener datos del cliente
        self.cliente = db_manager.get_cliente_by_usuario(usuario['id_usuario'])
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crea la interfaz del cliente"""
        # Header
        header = self.create_header()
        header.pack(fill=tk.X, bg=COLORS['primary'])
        
        # Main content
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tabs
        self.create_tickets_tab(notebook)
        self.create_hotels_tab(notebook)
        self.create_restaurants_tab(notebook)
        self.create_theater_tab(notebook)
        self.create_reservations_tab(notebook)
        self.create_profile_tab(notebook)
    
    def create_header(self):
        """Crea el encabezado"""
        header = tk.Frame(self, bg=COLORS['primary'], height=60)
        header.pack_propagate(False)
        
        title = tk.Label(
            header,
            text=f"Bienvenido {self.usuario['nombre']} - Puntos: {self.cliente['puntos_fidelizacion']}",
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
    
    def create_tickets_tab(self, notebook):
        """Crea la pestaña de compra de entradas"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🎫 Entradas")
        
        # Sección de compra
        purchase_frame = tk.LabelFrame(frame, text="Comprar Entrada", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        purchase_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Tipo de entrada
        tk.Label(purchase_frame, text="Tipo de Entrada:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        self.ticket_type = ttk.Combobox(purchase_frame, values=list(TIPOS_ENTRADA.keys()), state="readonly", width=30)
        self.ticket_type.set("diaria")
        self.ticket_type.grid(row=0, column=1, padx=10, pady=10)
        self.ticket_type.bind("<<ComboboxSelected>>", self.update_ticket_price)
        
        # Precio
        tk.Label(purchase_frame, text="Precio:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.ticket_price_label = tk.Label(purchase_frame, text="€35.00", font=("Arial", 11, "bold"), fg=COLORS['primary'], bg=COLORS['bg_main'])
        self.ticket_price_label.grid(row=1, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Fecha de uso
        tk.Label(purchase_frame, text="Fecha de Uso:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        self.ticket_date = tk.Entry(purchase_frame, width=30)
        self.ticket_date.insert(0, datetime.now().date().strftime('%Y-%m-%d'))
        self.ticket_date.grid(row=2, column=1, padx=10, pady=10)
        
        # Botón comprar
        tk.Button(
            purchase_frame,
            text="Comprar Entrada",
            command=self.buy_ticket,
            bg=COLORS['success'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=30
        ).grid(row=3, column=0, columnspan=2, pady=20)
        
        # Mis entradas
        tickets_frame = tk.LabelFrame(frame, text="Mis Entradas", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        tickets_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.tickets_tree = ttk.Treeview(tickets_frame, columns=("Código", "Tipo", "Precio", "Fecha Uso", "Estado"), height=8)
        self.tickets_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for col in ["Código", "Tipo", "Precio", "Fecha Uso", "Estado"]:
            self.tickets_tree.column(col, anchor=tk.W, width=120)
            self.tickets_tree.heading(col, text=col, anchor=tk.W)
        
        self.load_tickets()
    
    def update_ticket_price(self, event=None):
        """Actualiza el precio mostrado"""
        tipo = self.ticket_type.get()
        if tipo in TIPOS_ENTRADA:
            precio = TIPOS_ENTRADA[tipo]['precio_base']
            self.ticket_price_label.config(text=f"€{precio:.2f}")
    
    def buy_ticket(self):
        """Compra una entrada"""
        try:
            tipo = self.ticket_type.get()
            fecha_uso = self.ticket_date.get()
            
            resultado = TiqueteriaService.vender_entrada(
                self.cliente['id_cliente'],
                tipo,
                fecha_uso
            )
            
            messagebox.showinfo(
                "Entrada Comprada",
                f"¡Entrada comprada exitosamente!\n\n"
                f"Código: {resultado['codigo']}\n"
                f"Tipo: {resultado['tipo']}\n"
                f"Total: €{resultado['precio_total']:.2f}"
            )
            
            self.load_tickets()
        except Exception as e:
            messagebox.showerror("Error", f"Error al comprar entrada: {str(e)}")
    
    def load_tickets(self):
        """Carga las entradas del cliente"""
        for item in self.tickets_tree.get_children():
            self.tickets_tree.delete(item)
        
        entradas = db_manager.execute_query("""
            SELECT codigo_entrada, tipo_entrada, precio_total, fecha_uso, estado
            FROM entradas WHERE id_cliente = ?
            ORDER BY fecha_compra DESC LIMIT 10
        """, (self.cliente['id_cliente'],))
        
        for entrada in entradas:
            self.tickets_tree.insert("", tk.END, values=(
                entrada['codigo_entrada'],
                entrada['tipo_entrada'],
                f"€{entrada['precio_total']:.2f}",
                entrada['fecha_uso'],
                entrada['estado']
            ))
    
    def create_hotels_tab(self, notebook):
        """Crea la pestaña de reserva de hoteles"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🏨 Hoteles")
        
        # Sección de reserva
        reserve_frame = tk.LabelFrame(frame, text="Reservar Alojamiento", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        reserve_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Hotel
        tk.Label(reserve_frame, text="Alojamiento:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        alojamientos = db_manager.execute_query("SELECT id_alojamiento, nombre FROM alojamientos WHERE estado = 'disponible'")
        alog_dict = {a['nombre']: a['id_alojamiento'] for a in alojamientos}
        self.hotel_combo = ttk.Combobox(reserve_frame, values=list(alog_dict.keys()), width=30, state="readonly")
        self.hotel_combo.grid(row=0, column=1, padx=10, pady=10)
        self.hotel_dict = alog_dict
        
        # Fecha entrada
        tk.Label(reserve_frame, text="Fecha Entrada:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.hotel_checkin = tk.Entry(reserve_frame, width=30)
        self.hotel_checkin.insert(0, (datetime.now() + timedelta(days=1)).date().strftime('%Y-%m-%d'))
        self.hotel_checkin.grid(row=1, column=1, padx=10, pady=10)
        
        # Fecha salida
        tk.Label(reserve_frame, text="Fecha Salida:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        self.hotel_checkout = tk.Entry(reserve_frame, width=30)
        self.hotel_checkout.insert(0, (datetime.now() + timedelta(days=3)).date().strftime('%Y-%m-%d'))
        self.hotel_checkout.grid(row=2, column=1, padx=10, pady=10)
        
        # Huéspedes
        tk.Label(reserve_frame, text="Número de Huéspedes:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        self.hotel_guests = ttk.Combobox(reserve_frame, values=list(range(1, 5)), width=30, state="readonly")
        self.hotel_guests.set("2")
        self.hotel_guests.grid(row=3, column=1, padx=10, pady=10)
        
        # Botón reservar
        tk.Button(
            reserve_frame,
            text="Reservar Ahora",
            command=self.book_hotel,
            bg=COLORS['success'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=30
        ).grid(row=4, column=0, columnspan=2, pady=20)
        
        # Mis reservas
        reservas_frame = tk.LabelFrame(frame, text="Mis Reservas", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        reservas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.hotels_tree = ttk.Treeview(reservas_frame, columns=("Hotel", "Entrada", "Salida", "Precio", "Estado"), height=8)
        self.hotels_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for col in ["Hotel", "Entrada", "Salida", "Precio", "Estado"]:
            self.hotels_tree.column(col, anchor=tk.W, width=120)
            self.hotels_tree.heading(col, text=col, anchor=tk.W)
        
        self.load_hotel_reservations()
    
    def book_hotel(self):
        """Realiza una reserva de hotel"""
        try:
            hotel_name = self.hotel_combo.get()
            if not hotel_name:
                messagebox.showerror("Error", "Selecciona un alojamiento")
                return
            
            id_alojamiento = self.hotel_dict[hotel_name]
            fecha_entrada = self.hotel_checkin.get()
            fecha_salida = self.hotel_checkout.get()
            huespedes = int(self.hotel_guests.get())
            
            resultado = ReservasService.reservar_alojamiento(
                self.cliente['id_cliente'],
                id_alojamiento,
                fecha_entrada,
                fecha_salida,
                huespedes
            )
            
            messagebox.showinfo(
                "Reserva Confirmada",
                f"¡Reserva realizada!\n\n"
                f"Código: {resultado['codigo']}\n"
                f"Total: €{resultado['precio_total']:.2f}"
            )
            
            self.load_hotel_reservations()
        except ReservaConflictoError as e:
            messagebox.showerror("Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Error al reservar: {str(e)}")
    
    def load_hotel_reservations(self):
        """Carga las reservas de hotel del cliente"""
        for item in self.hotels_tree.get_children():
            self.hotels_tree.delete(item)
        
        reservas = db_manager.execute_query("""
            SELECT a.nombre, r.fecha_entrada, r.fecha_salida, r.precio_total, r.estado
            FROM reservas_alojamiento r
            JOIN alojamientos a ON r.id_alojamiento = a.id_alojamiento
            WHERE r.id_cliente = ? AND r.estado = 'confirmada'
            ORDER BY r.fecha_entrada DESC
        """, (self.cliente['id_cliente'],))
        
        for res in reservas:
            self.hotels_tree.insert("", tk.END, values=(
                res['nombre'],
                res['fecha_entrada'],
                res['fecha_salida'],
                f"€{res['precio_total']:.2f}",
                res['estado']
            ))
    
    def create_restaurants_tab(self, notebook):
        """Crea la pestaña de restaurantes"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🍽️ Restaurantes")
        
        # Sección de reserva
        reserve_frame = tk.LabelFrame(frame, text="Reservar Restaurante", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        reserve_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Restaurante
        tk.Label(reserve_frame, text="Restaurante:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=0, column=0, sticky=tk.W, padx=10, pady=10)
        restaurantes = db_manager.execute_query("SELECT id_restaurante, nombre FROM restaurantes WHERE estado =  'abierto'")
        rest_dict = {r['nombre']: r['id_restaurante'] for r in restaurantes}
        self.restaurant_combo = ttk.Combobox(reserve_frame, values=list(rest_dict.keys()), width=30, state="readonly")
        self.restaurant_combo.grid(row=0, column=1, padx=10, pady=10)
        self.rest_dict = rest_dict
        
        # Fecha
        tk.Label(reserve_frame, text="Fecha:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=1, column=0, sticky=tk.W, padx=10, pady=10)
        self.rest_date = tk.Entry(reserve_frame, width=30)
        self.rest_date.insert(0, datetime.now().date().strftime('%Y-%m-%d'))
        self.rest_date.grid(row=1, column=1, padx=10, pady=10)
        
        # Hora
        tk.Label(reserve_frame, text="Hora:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=2, column=0, sticky=tk.W, padx=10, pady=10)
        self.rest_time = ttk.Combobox(reserve_frame, values=["12:00", "13:00", "14:00", "19:00", "20:00", "21:00"], width=10)
        self.rest_time.set("14:00")
        self.rest_time.grid(row=2, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Personas
        tk.Label(reserve_frame, text="Número de Personas:", font=("Arial", 10), bg=COLORS['bg_main']).grid(row=3, column=0, sticky=tk.W, padx=10, pady=10)
        self.rest_persons = ttk.Combobox(reserve_frame, values=list(range(1, 9)), width=10)
        self.rest_persons.set("2")
        self.rest_persons.grid(row=3, column=1, sticky=tk.W, padx=10, pady=10)
        
        # Botón
        tk.Button(
            reserve_frame,
            text="Reservar",
            command=self.book_restaurant,
            bg=COLORS['success'],
            fg="white",
            font=("Arial", 11, "bold"),
            width=30
        ).grid(row=4, column=0, columnspan=2, pady=20)
        
        # Mis reservas
        reservas_frame = tk.LabelFrame(frame, text="Mis Reservas", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        reservas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        self.rest_tree = ttk.Treeview(reservas_frame, columns=("Restaurante", "Fecha", "Hora", "Personas", "Precio"), height=8)
        self.rest_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for col in ["Restaurante", "Fecha", "Hora", "Personas", "Precio"]:
            self.rest_tree.column(col, anchor=tk.W, width=120)
            self.rest_tree.heading(col, text=col, anchor=tk.W)
        
        self.load_restaurant_reservations()
    
    def book_restaurant(self):
        """Realiza una reserva de restaurante"""
        try:
            rest_name = self.restaurant_combo.get()
            if not rest_name:
                messagebox.showerror("Error", "Selecciona un restaurante")
                return
            
            id_restaurante = self.rest_dict[rest_name]
            fecha = self.rest_date.get()
            hora = self.rest_time.get()
            personas = int(self.rest_persons.get())
            
            resultado = ReservasService.reservar_restaurante(
                self.cliente['id_cliente'],
                id_restaurante,
                fecha,
                hora,
                personas
            )
            
            messagebox.showinfo(
                "Reserva Confirmada",
                f"¡Reserva en {rest_name} confirmada!\n\n"
                f"Código: {resultado['codigo']}\n"
                f"Total: €{resultado['precio_total']:.2f}"
            )
            
            self.load_restaurant_reservations()
        except Exception as e:
            messagebox.showerror("Error", f"Error al reservar: {str(e)}")
    
    def load_restaurant_reservations(self):
        """Carga las reservas de restaurante"""
        for item in self.rest_tree.get_children():
            self.rest_tree.delete(item)
        
        reservas = db_manager.execute_query("""
            SELECT r.id_reserva_rest, rest.nombre, r.fecha_reserva, r.hora_reserva, r.numero_personas, r.precio_total
            FROM reservas_restaurante r
            JOIN restaurantes rest ON r.id_restaurante = rest.id_restaurante
            WHERE r.id_cliente = ? AND r.estado = 'confirmada'
            ORDER BY r.fecha_reserva DESC
        """, (self.cliente['id_cliente'],))
        
        for res in reservas:
            self.rest_tree.insert("", tk.END, values=(
                res['nombre'],
                res['fecha_reserva'],
                res['hora_reserva'],
                res['numero_personas'],
                f"€{res['precio_total']:.2f}"
            ))
    
    def create_theater_tab(self, notebook):
        """Crea la pestaña de teatro"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="🎭 Teatros")
        
        # Disponibles
        tk.Label(frame, text="Espectáculos Disponibles", font=("Arial", 12, "bold"), bg=COLORS['bg_main']).pack(pady=10)
        
        teatros_tree = ttk.Treeview(frame, columns=("Teatro", "Tipo", "Precio", "Horarios"), height=8)
        teatros_tree.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        for col in ["Teatro", "Tipo", "Precio", "Horarios"]:
            teatros_tree.column(col, anchor=tk.W, width=150)
            teatros_tree.heading(col, text=col, anchor=tk.W)
        
        teatros = db_manager.execute_query("SELECT nombre, tipo_espectaculo, precio_entrada, horarios FROM teatros WHERE activo = 1")
        for t in teatros:
            teatros_tree.insert("", tk.END, values=(
                t['nombre'],
                t['tipo_espectaculo'],
                f"€{t['precio_entrada']:.2f}",
                t['horarios'] or "Consultar"
            ))
    
    def create_reservations_tab(self, notebook):
        """Crea la pestaña de resumen de reservas"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="📋 Mis Reservas")
        
        tk.Label(frame, text="Resumen de Reservas", font=("Arial", 12, "bold"), bg=COLORS['bg_main']).pack(pady=10)
        
        # Summary info
        summary_frame = tk.LabelFrame(frame, text="Información", font=("Arial", 11, "bold"), bg=COLORS['bg_main'])
        summary_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(summary_frame, text="Aquí puedes ver todas tus reservas y entradas", font=("Arial", 10), bg=COLORS['bg_main']).pack(anchor=tk.W, padx=10, pady=10)
    
    def create_profile_tab(self, notebook):
        """Crea la pestaña de perfil"""
        frame = tk.Frame(notebook, bg=COLORS['bg_main'])
        notebook.add(frame, text="👤 Mi Perfil")
        
        # Información
        info_frame = tk.LabelFrame(frame, text="Información Personal", font=("Arial", 12, "bold"), bg=COLORS['bg_main'])
        info_frame.pack(fill=tk.X, padx=20, pady=20)
        
        info_text = f"""
Nombre: {self.usuario['nombre']} {self.usuario.get('apellido', 'N/A')}
Email: {self.usuario['email']}
Teléfono: {self.usuario['telefono'] or 'N/A'}
Documento: {self.cliente['documento_identidad']}
Puntos de Fidelización: {self.cliente['puntos_fidelizacion']}
Registro: {self.usuario.get('fecha_registro', 'N/A')[:10]}
        """
        
        tk.Label(info_frame, text=info_text, font=("Arial", 10), bg=COLORS['bg_main'], justify=tk.LEFT).pack(anchor=tk.W, padx=10, pady=10)
        
        # Botón cambiar contraseña
        tk.Button(info_frame, text="Cambiar Contraseña", command=self.change_password,
                 bg=COLORS['primary'], fg="white", width=20).pack(pady=10)
    
    def change_password(self):
        """Abre diálogo para cambiar contraseña"""
        messagebox.showinfo("Cambiar Contraseña", "Funcionalidad en desarrollo")
    
    def logout(self):
        """Cierra sesión"""
        if messagebox.askyesno("Cerrar Sesión", "¿Deseas cerrar sesión?"):
            if self.on_logout:
                self.on_logout()
