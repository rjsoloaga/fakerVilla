import tkinter as tk
from tkinter import ttk, messagebox
import time
from database import DatabaseManager
from faker_data import generate_fake_product_data, simulate_and_insert_data
from datetime import datetime

class ProductApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulador de Ventas y Gestión de Datos")
        self.root.geometry("900x700")

        self.db_manager = DatabaseManager()

        self.create_main_layout()

    def create_main_layout(self):
        # Frame de Conexión (común a toda la app)
        connection_frame = ttk.LabelFrame(self.root, text="Conexión a Base de Datos")
        connection_frame.pack(padx=10, pady=10, fill="x")
        self.create_connection_widgets(connection_frame)

        # Notebook para las pestañas
        notebook = ttk.Notebook(self.root)
        notebook.pack(padx=10, pady=10, fill="both", expand=True)

        # Pestaña de Productos
        product_tab = ttk.Frame(notebook)
        notebook.add(product_tab, text="Gestión de Productos")
        self.create_product_widgets(product_tab)

        # Pestaña de Ventas
        sales_tab = ttk.Frame(notebook)
        notebook.add(sales_tab, text="Simulación de Ventas")
        self.create_sales_widgets(sales_tab)

    def create_connection_widgets(self, parent):
        self.db_type_var = tk.StringVar(value="MySQL")
        mysql_radio = ttk.Radiobutton(parent, text="MySQL (Workbench)", variable=self.db_type_var, value="MySQL")
        mysql_radio.grid(row=0, column=0, padx=5, pady=5)
        sqlserver_radio = ttk.Radiobutton(parent, text="SQL Server", variable=self.db_type_var, value="SQL Server")
        sqlserver_radio.grid(row=0, column=1, padx=5, pady=5)

        connect_button = ttk.Button(parent, text="Conectar", command=self.connect_to_database)
        connect_button.grid(row=0, column=2, padx=5, pady=5)

        disconnect_button = ttk.Button(parent, text="Desconectar", command=self.disconnect_from_database)
        disconnect_button.grid(row=0, column=3, padx=5, pady=5)

        self.connection_status_label = ttk.Label(parent, text="Estado: Desconectado")
        self.connection_status_label.grid(row=0, column=4, padx=5, pady=5)

    def create_product_widgets(self, parent):
        # Frame de Carga Manual de Datos
        manual_frame = ttk.LabelFrame(parent, text="Carga Manual de Producto")
        manual_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(manual_frame, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.nombre_entry = ttk.Entry(manual_frame, width=40)
        self.nombre_entry.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(manual_frame, text="Código:").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.codigo_entry = ttk.Entry(manual_frame, width=40)
        self.codigo_entry.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(manual_frame, text="Fecha Vencimiento (YYYY-MM-DD):").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.fecha_vencimiento_entry = ttk.Entry(manual_frame, width=40)
        self.fecha_vencimiento_entry.grid(row=2, column=1, padx=5, pady=5)

        add_manual_button = ttk.Button(manual_frame, text="Agregar Producto Manual", command=self.add_manual_product)
        add_manual_button.grid(row=3, column=0, columnspan=2, pady=10)

        # Frame de Carga de Datos con Faker
        faker_frame = ttk.LabelFrame(parent, text="Carga Masiva de Productos con Faker")
        faker_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(faker_frame, text="Cantidad de Productos:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.num_products_entry = ttk.Entry(faker_frame, width=10)
        self.num_products_entry.insert(0, "100")
        self.num_products_entry.grid(row=0, column=1, padx=5, pady=5)

        start_faker_button = ttk.Button(faker_frame, text="Iniciar Carga de Productos", command=self.start_faker_load)
        start_faker_button.grid(row=0, column=2, padx=5, pady=5)

        self.timer_label = ttk.Label(faker_frame, text="Tiempo: 0.00s")
        self.timer_label.grid(row=0, column=3, padx=5, pady=5)

        self.faker_status_label = ttk.Label(faker_frame, text="")
        self.faker_status_label.grid(row=1, column=0, columnspan=4, padx=5, pady=5)

        # Frame de Visualización de Productos (Tabla)
        products_frame = ttk.LabelFrame(parent, text="Productos en Base de Datos")
        products_frame.pack(padx=10, pady=10, fill="both", expand=True)

        self.product_tree = ttk.Treeview(products_frame, columns=("ID", "Nombre", "Código", "Vencimiento"), show="headings")
        self.product_tree.heading("ID", text="ID")
        self.product_tree.heading("Nombre", text="Nombre Producto")
        self.product_tree.heading("Código", text="Código")
        self.product_tree.heading("Vencimiento", text="Fecha Vencimiento")

        self.product_tree.column("ID", width=50, anchor="center")
        self.product_tree.column("Nombre", width=300)
        self.product_tree.column("Código", width=150, anchor="center")
        self.product_tree.column("Vencimiento", width=120, anchor="center")

        self.product_tree.pack(fill="both", expand=True)

        refresh_button = ttk.Button(products_frame, text="Actualizar Lista", command=self.load_products_to_tree)
        refresh_button.pack(pady=5)

    def create_sales_widgets(self, parent):
        # Frame para iniciar la simulación
        simulation_frame = ttk.LabelFrame(parent, text="Simulación de Ventas")
        simulation_frame.pack(padx=10, pady=10, fill="x")

        ttk.Label(simulation_frame, text="Cantidad de Ventas a Simular:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.num_sales_entry = ttk.Entry(simulation_frame, width=10)
        self.num_sales_entry.insert(0, "500")
        self.num_sales_entry.grid(row=0, column=1, padx=5, pady=5)

        start_sales_button = ttk.Button(simulation_frame, text="Iniciar Simulación de Ventas", command=self.start_sales_simulation)
        start_sales_button.grid(row=0, column=2, padx=10, pady=5)

        self.sales_status_label = ttk.Label(simulation_frame, text="")
        self.sales_status_label.grid(row=1, column=0, columnspan=3, padx=5, pady=5)

        # Frame para visualizar las ventas
        sales_view_frame = ttk.LabelFrame(parent, text="Ventas Registradas")
        sales_view_frame.pack(padx=10, pady=10, fill="both", expand=True)

        self.sales_tree = ttk.Treeview(sales_view_frame, columns=("ID", "Fecha", "Total", "Punto Venta", "Forma Pago", "Estado"), show="headings")
        self.sales_tree.heading("ID", text="ID Venta")
        self.sales_tree.heading("Fecha", text="Fecha y Hora")
        self.sales_tree.heading("Total", text="Total ($)")
        self.sales_tree.heading("Punto Venta", text="Punto de Venta")
        self.sales_tree.heading("Forma Pago", text="Forma de Pago")
        self.sales_tree.heading("Estado", text="Estado")

        self.sales_tree.column("ID", width=60, anchor="center")
        self.sales_tree.column("Fecha", width=150)
        self.sales_tree.column("Total", width=80, anchor="e")
        self.sales_tree.column("Punto Venta", width=100, anchor="center")
        self.sales_tree.column("Forma Pago", width=100, anchor="center")
        self.sales_tree.column("Estado", width=100, anchor="center")

        self.sales_tree.pack(fill="both", expand=True)

        refresh_sales_button = ttk.Button(sales_view_frame, text="Actualizar Lista de Ventas", command=self.load_sales_to_tree)
        refresh_sales_button.pack(pady=5)


    def connect_to_database(self):
        self.db_manager.close_connection()
        db_type = self.db_type_var.get()
        success = False
        if db_type == "MySQL":
            success = self.db_manager.connect_mysql()
        elif db_type == "SQL Server":
            success = self.db_manager.connect_sqlserver()

        if success:
            self.connection_status_label.config(text=f"Estado: Conectado a {db_type}")
            messagebox.showinfo("Conexión", f"Conexión exitosa a {db_type}!")
            self.load_products_to_tree()
            self.load_sales_to_tree()
        else:
            self.connection_status_label.config(text="Estado: Falló la conexión")
            messagebox.showerror("Error de Conexión", f"No se pudo conectar a {db_type}. Revisa tus credenciales y configuración.")

    def disconnect_from_database(self):
        self.db_manager.close_connection()
        self.connection_status_label.config(text="Estado: Desconectado")
        messagebox.showinfo("Desconexión", "Desconectado de la base de datos.")
        self.clear_product_tree()
        self.clear_sales_tree()

    def add_manual_product(self):
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos primero.")
            return

        nombre = self.nombre_entry.get()
        codigo = self.codigo_entry.get()
        fecha_vencimiento_str = self.fecha_vencimiento_entry.get()

        if not nombre or not codigo or not fecha_vencimiento_str:
            messagebox.showwarning("Datos Incompletos", "Por favor, completa todos los campos para la carga manual.")
            return

        try:
            from datetime import datetime
            fecha_vencimiento = datetime.strptime(fecha_vencimiento_str, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showerror("Formato de Fecha", "Formato de fecha inválido. Usa YYYY-MM-DD.")
            return

        if self.db_manager.insert_product(nombre, codigo, fecha_vencimiento):
            messagebox.showinfo("Éxito", "Producto agregado manualmente con éxito.")
            self.clear_manual_entries()
            self.load_products_to_tree()
        else:
            messagebox.showerror("Error", "No se pudo agregar el producto. El código podría estar duplicado o hubo otro error.")

    def clear_manual_entries(self):
        self.nombre_entry.delete(0, tk.END)
        self.codigo_entry.delete(0, tk.END)
        self.fecha_vencimiento_entry.delete(0, tk.END)


    def start_faker_load(self):
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos primero.")
            return

        try:
            num_products = int(self.num_products_entry.get())
            if num_products <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Cantidad Inválida", "Por favor, ingresa una cantidad válida de productos (número entero positivo).")
            return

        self.faker_status_label.config(text="Generando datos Faker...")
        self.root.update_idletasks()

        fake_products = generate_fake_product_data(num_products)

        self.faker_status_label.config(text=f"Insertando {num_products} productos...")
        self.root.update_idletasks()

        start_time = time.time()
        inserted_count = 0
        for product in fake_products:
            if self.db_manager.insert_product(product["nombre_producto"], product["codigo"], product["fecha_vencimiento"]):
                inserted_count += 1

        end_time = time.time()
        elapsed_time = end_time - start_time
        self.timer_label.config(text=f"Tiempo: {elapsed_time:.2f}s")
        self.faker_status_label.config(text=f"Carga Faker completada. Insertados: {inserted_count}/{num_products}")
        messagebox.showinfo("Carga Faker", f"Carga de {inserted_count} productos con Faker finalizada en {elapsed_time:.2f} segundos.")
        self.load_products_to_tree()

    def clear_product_tree(self):
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)

    
    def load_products_to_tree(self):
        self.clear_product_tree()
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "No hay conexión a la base de datos para cargar productos.")
            return
        
        products = self.db_manager.get_all_products()
        for product in products:
            # El método ahora devuelve diccionarios
            fecha_vencimiento = product.get('fecha_vencimiento', '')
            if isinstance(fecha_vencimiento, datetime.date):
                display_date = fecha_vencimiento.strftime('%Y-%m-%d')
            else:
                display_date = str(fecha_vencimiento)

            self.product_tree.insert("", tk.END, values=(
                product.get('id_producto'),
                product.get('nombre_producto'),
                product.get('codigo'),
                display_date
            ))

    def start_sales_simulation(self):
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos primero.")
            return

        try:
            num_sales = int(self.num_sales_entry.get())
            if num_sales <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Cantidad Inválida", "Por favor, ingresa una cantidad válida de ventas (número entero positivo).")
            return

        self.sales_status_label.config(text=f"Iniciando simulación de {num_sales} ventas... Esto puede tardar un momento.")
        self.root.update_idletasks()

        start_time = time.time()
        result = simulate_and_insert_data(self.db_manager, num_sales)
        end_time = time.time()

        if "error" in result:
            messagebox.showerror("Error de Simulación", result["error"])
            self.sales_status_label.config(text="Error en la simulación.")
        else:
            elapsed_time = end_time - start_time
            messagebox.showinfo("Simulación Completada", f"{result['message']}\nDuración: {elapsed_time:.2f} segundos.")
            self.sales_status_label.config(text=f"Simulación finalizada. {result['ventas']} ventas insertadas.")
            self.load_sales_to_tree()

    def clear_sales_tree(self):
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)

    def load_sales_to_tree(self):
        self.clear_sales_tree()
        if not self.db_manager.connection:
            # No mostramos advertencia aquí para no ser repetitivos al conectar
            return

        sales = self.db_manager.get_all_ventas()
        for sale in sales:
            # Formatear la fecha para una mejor visualización
            fecha_raw = sale[1]
            if isinstance(fecha_raw, datetime):
                display_date = fecha_raw.strftime("%Y-%m-%d %H:%M:%S")
            else:
                display_date = str(fecha_raw)
            
            # Formatear el total como moneda
            total_formateado = f"{sale[2]:.2f}"

            self.sales_tree.insert("", tk.END, values=(sale[0], display_date, total_formateado, sale[3], sale[4], sale[5]))
