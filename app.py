import tkinter as tk
from tkinter import ttk, messagebox
import time
from database import DatabaseManager
from faker_data import generate_fake_product_data, simulate_and_insert_data
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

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
        
        # 1. Notebook para las pestañas (CORRECCIÓN: DEBE CREARSE AQUÍ)
        notebook = ttk.Notebook(self.root)
        notebook.pack(padx=10, pady=10, fill="both", expand=True)

        # 2. Pestaña de Productos
        product_tab = ttk.Frame(notebook)
        notebook.add(product_tab, text="Gestión de Productos")
        self.create_product_widgets(product_tab)

        # 3. Pestaña de Ventas
        sales_tab = ttk.Frame(notebook)
        notebook.add(sales_tab, text="Simulación de Ventas")
        self.create_sales_widgets(sales_tab)

        # 4. Pestaña de Dashboard
        dashboard_tab = ttk.Frame(notebook)
        notebook.add(dashboard_tab, text="Dashboard y Estadísticas")
        self.create_dashboard_widgets(dashboard_tab)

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

        ttk.Label(manual_frame, text="Precio:").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.precio_entry = ttk.Entry(manual_frame, width=40)
        self.precio_entry.grid(row=2, column=1, padx=5, pady=5)

        ttk.Label(manual_frame, text="Stock Inicial:").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        self.stock_entry = ttk.Entry(manual_frame, width=40)
        self.stock_entry.grid(row=3, column=1, padx=5, pady=5)

        ttk.Label(manual_frame, text="Categoría ID:").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        self.categoria_id_entry = ttk.Entry(manual_frame, width=40)
        self.categoria_id_entry.grid(row=4, column=1, padx=5, pady=5)

        add_manual_button = ttk.Button(manual_frame, text="Agregar Producto Manual", command=self.add_manual_product)
        add_manual_button.grid(row=5, column=0, columnspan=2, pady=10)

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

        self.product_tree = ttk.Treeview(products_frame, columns=("ID", "Nombre", "Código", "Precio", "Stock", "Categoría"), show="headings")
        self.product_tree.heading("ID", text="ID")
        self.product_tree.heading("Nombre", text="Nombre Producto")
        self.product_tree.heading("Código", text="Código Barras")
        self.product_tree.heading("Precio", text="Precio")
        self.product_tree.heading("Stock", text="Stock")
        self.product_tree.heading("Categoría", text="Categoría")

        self.product_tree.column("ID", width=40, anchor="center")
        self.product_tree.column("Nombre", width=250)
        self.product_tree.column("Código", width=120, anchor="center")
        self.product_tree.column("Precio", width=80, anchor="e")
        self.product_tree.column("Stock", width=60, anchor="center")
        self.product_tree.column("Categoría", width=100, anchor="center")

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
        # Contenedor principal para las dos tablas
        sales_container = ttk.Frame(parent)
        sales_container.pack(padx=10, pady=10, fill="both", expand=True)
        sales_container.grid_rowconfigure(0, weight=1)
        sales_container.grid_columnconfigure(0, weight=2)
        sales_container.grid_columnconfigure(1, weight=1)

        # Frame para la lista de ventas
        sales_view_frame = ttk.LabelFrame(sales_container, text="Ventas Registradas")
        sales_view_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Frame para los detalles de la venta
        details_frame = ttk.LabelFrame(sales_container, text="Detalle de Venta")
        details_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.sales_tree = ttk.Treeview(sales_view_frame, columns=("ID", "Fecha", "Total", "Forma Pago", "Estado"), show="headings")
        self.sales_tree.heading("ID", text="ID Venta")
        self.sales_tree.heading("Fecha", text="Fecha y Hora")
        self.sales_tree.heading("Total", text="Total ($)")
        self.sales_tree.heading("Forma Pago", text="Forma de Pago")
        self.sales_tree.heading("Estado", text="Estado")

        self.sales_tree.column("ID", width=60, anchor="center")
        self.sales_tree.column("Fecha", width=150)
        self.sales_tree.column("Total", width=80, anchor="e")
        self.sales_tree.column("Forma Pago", width=120, anchor="center")
        self.sales_tree.column("Estado", width=100, anchor="center")

        self.sales_tree.pack(fill="both", expand=True)
        self.sales_tree.bind('<<TreeviewSelect>>', self.on_sale_select)

        # Crear el Treeview para los detalles
        self.details_tree = ttk.Treeview(details_frame, columns=("Producto", "Cantidad", "Unitario", "Total"), show="headings")
        self.details_tree.heading("Producto", text="Producto")
        self.details_tree.heading("Cantidad", text="Cant.")
        self.details_tree.heading("Unitario", text="P. Unit.")
        self.details_tree.heading("Total", text="P. Final")
        self.details_tree.column("Producto", width=150)
        self.details_tree.column("Cantidad", width=50, anchor="center")
        self.details_tree.column("Unitario", width=70, anchor="e")
        self.details_tree.column("Total", width=70, anchor="e")
        self.details_tree.pack(fill="both", expand=True)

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
            self.load_dashboard_data() # Cargar datos del dashboard al conectar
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
        precio_str = self.precio_entry.get()
        stock_str = self.stock_entry.get()
        categoria_id_str = self.categoria_id_entry.get()

        if not nombre or not codigo or not precio_str or not stock_str:
            messagebox.showwarning("Datos Incompletos", "Nombre, Código, Precio y Stock son obligatorios.")
            return

        try:
            precio = float(precio_str)
            stock = int(stock_str)
            categoria_id = int(categoria_id_str) if categoria_id_str else None
        except ValueError:
            messagebox.showerror("Datos Inválidos", "Precio, Stock y Categoría ID deben ser números válidos.")
            return

        if self.db_manager.insert_product(nombre, codigo, precio, stock, categoria_id):
            messagebox.showinfo("Éxito", "Producto agregado manualmente con éxito.")
            self.clear_manual_entries()
            self.load_products_to_tree()
        else:
            messagebox.showerror("Error", "No se pudo agregar el producto. El código podría estar duplicado.")

    def clear_manual_entries(self):
        self.nombre_entry.delete(0, tk.END)
        self.codigo_entry.delete(0, tk.END)
        self.precio_entry.delete(0, tk.END)
        self.stock_entry.delete(0, tk.END)
        self.categoria_id_entry.delete(0, tk.END)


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
            if self.db_manager.insert_product(
                product["nombre"],
                product["codigo_barras"],
                product["precio"],
                product["stock"],
                product["categoria_id"]
            ):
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
            self.product_tree.insert("", tk.END, values=(
                product.get('id_producto'),
                product.get('nombre_producto'),
                product.get('codigo'),
                f"{product.get('precio', 0):.2f}",
                product.get('stock', 0),
                product.get('categoria', 'N/A')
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
            self.load_dashboard_data() # Actualizar también el dashboard

    def clear_sales_tree(self):
        for item in self.sales_tree.get_children():
            self.sales_tree.delete(item)

    def clear_details_tree(self):
        for item in self.details_tree.get_children():
            self.details_tree.delete(item)

    def on_sale_select(self, event):
        selected_items = self.sales_tree.selection()
        if not selected_items:
            return

        selected_item = selected_items[0]
        venta_id = self.sales_tree.item(selected_item, 'values')[0]

        self.load_sale_details(venta_id)

    def load_sale_details(self, venta_id):
        self.clear_details_tree()
        if not self.db_manager.connection:
            return

        details = self.db_manager.get_sale_details(venta_id)
        for detail in details:
            self.details_tree.insert("", tk.END, values=(
                detail.get('nombre'),
                detail.get('cantidad'),
                f"{detail.get('precio_unitario', 0):.2f}",
                f"{detail.get('precio_final', 0):.2f}"
            ))

    def create_dashboard_widgets(self, parent):
        # Frame para KPIs principales
        kpi_frame = ttk.Frame(parent)
        kpi_frame.pack(padx=10, pady=10, fill="x")

        # Ingreso Total
        revenue_frame = ttk.LabelFrame(kpi_frame, text="Ingresos Totales")
        revenue_frame.pack(side="left", padx=5, expand=True, fill="x")
        self.total_revenue_label = ttk.Label(revenue_frame, text="$ 0.00", font=("Helvetica", 24, "bold"))
        self.total_revenue_label.pack(pady=10)

        # Total de Ventas (¡CÓDIGO FALTANTE QUE DEBES AÑADIR!)
        sales_count_frame = ttk.LabelFrame(kpi_frame, text="Total de Ventas")
        sales_count_frame.pack(side="left", padx=5, expand=True, fill="x")
        self.total_sales_label = ttk.Label(sales_count_frame, text="0", font=("Helvetica", 24, "bold")) # <--- AQUÍ ESTÁ LA VARIABLE FALTANTE
        self.total_sales_label.pack(pady=10)
        
        # Contenedor para las dos tablas inferiores
        bottom_container = ttk.Frame(parent)
        bottom_container.pack(padx=10, pady=10, fill="both", expand=True)
        bottom_container.grid_columnconfigure(0, weight=1)
        bottom_container.grid_columnconfigure(1, weight=1)

        # Frame para Top Productos
        top_products_frame = ttk.LabelFrame(bottom_container, text="Top 5 Productos Más Vendidos")
        top_products_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # Frame para Ventas por Hora
        sales_by_hour_frame = ttk.LabelFrame(bottom_container, text="Ventas por Hora")
        sales_by_hour_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.top_products_tree = ttk.Treeview(top_products_frame, columns=("Producto", "Cantidad"), show="headings")
        self.top_products_tree.heading("Producto", text="Nombre del Producto")
        self.top_products_tree.heading("Cantidad", text="Total Vendido")
        self.top_products_tree.column("Producto", width=400)
        self.top_products_tree.column("Cantidad", width=100, anchor="center")
        self.top_products_tree.pack(fill="both", expand=True)

        # Crear Treeview para ventas por hora
        self.sales_by_hour_tree = ttk.Treeview(sales_by_hour_frame, columns=("Hora", "Ventas"), show="headings")
        self.sales_by_hour_tree.heading("Hora", text="Hora del Día")
        self.sales_by_hour_tree.heading("Ventas", text="Nº de Ventas")
        self.sales_by_hour_tree.column("Hora", width=100, anchor="center")
        self.sales_by_hour_tree.column("Ventas", width=100, anchor="center")
        self.sales_by_hour_tree.pack(fill="both", expand=True)

        refresh_button = ttk.Button(parent, text="Actualizar Dashboard", command=self.load_dashboard_data)
        refresh_button.pack(pady=10)

    def load_dashboard_data(self):
        """Carga y actualiza todas las métricas y gráficos del dashboard."""
        
        # Cargar Ingresos Totales
        total_revenue = self.db_manager.get_total_revenue()
        
        # La verificación 'hasattr' evita el error si la etiqueta no ha sido creada aún.
        if hasattr(self, 'total_revenue_label'):
            self.total_revenue_label.config(text=f"$ {total_revenue:,.2f}")
        
        # Cargar Total de Ventas
        total_sales = len(self.db_manager.get_all_ventas()) # O el método que uses
        
        if hasattr(self, 'total_sales_label'):
            self.total_sales_label.config(text=f"{total_sales}")
        
        # Cargar el gráfico principal (si la interfaz ya lo tiene)
        if hasattr(self, 'chart_frame'):
            self.show_top_products_chart()

    def load_sales_to_tree(self):
        self.clear_sales_tree()
        if not self.db_manager.connection:
            # No mostramos advertencia aquí para no ser repetitivos al conectar
            return

        sales = self.db_manager.get_all_ventas()
        for sale in sales:
            fecha_raw = sale.get('fecha')
            display_date = fecha_raw.strftime("%Y-%m-%d %H:%M:%S") if isinstance(fecha_raw, datetime) else str(fecha_raw)
            total_formateado = f"{sale.get('total', 0):.2f}"

            self.sales_tree.insert("", tk.END, values=(
                sale.get('id'),
                display_date,
                total_formateado,
                sale.get('forma_pago'),
                sale.get('estado')
            ))




        # --- MÉTODOS PARA LA PESTAÑA DE GRÁFICOS ---

        #dashboard_tab = ttk.Frame(notebook)
        #notebook.add(dashboard_tab, text="Dashboard")
        #self.create_dashboard_widgets(dashboard_tab)

    def create_dashboard_widgets(self, parent):
        """Crea los controles y el lienzo para los gráficos."""
        # Frame para botones de control
        control_frame = ttk.Frame(parent)
        control_frame.pack(padx=10, pady=10, fill="x")

        ttk.Button(control_frame, text="Ventas por Fecha",
                   command=self.show_sales_by_date_chart).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Formas de Pago",
                   command=self.show_payment_methods_chart).pack(side="left", padx=5)
        ttk.Button(control_frame, text="Top 5 Productos",
                   command=self.show_top_products_chart).pack(side="left", padx=5)

        # Frame para mostrar el gráfico
        self.chart_frame = ttk.Frame(parent, relief="sunken", borderwidth=1)
        self.chart_frame.pack(padx=10, pady=10, fill="both", expand=True)
        
        # Mensaje inicial
        ttk.Label(self.chart_frame, text="Selecciona un gráfico para visualizar los datos.", 
                  font=("Helvetica", 12)).pack(expand=True)

        # --- BLOQUE DE MÉTRICAS (KPIs) ---
        kpi_frame = ttk.Frame(parent)
        kpi_frame.pack(padx=10, pady=10, fill="x")

        # Ingreso Total (Necesario para self.total_revenue_label)
        revenue_frame = ttk.LabelFrame(kpi_frame, text="Ingresos Totales")
        revenue_frame.pack(side="left", padx=5, expand=True, fill="x")
        self.total_revenue_label = ttk.Label(revenue_frame, text="$ 0.00", font=("Helvetica", 24, "bold"))
        self.total_revenue_label.pack(pady=10)

        # Total de Ventas (Necesario para self.total_sales_label)
        sales_count_frame = ttk.LabelFrame(kpi_frame, text="Total de Ventas")
        sales_count_frame.pack(side="left", padx=5, expand=True, fill="x")
        self.total_sales_label = ttk.Label(sales_count_frame, text="0", font=("Helvetica", 24, "bold"))
        self.total_sales_label.pack(pady=10)

    def _clear_chart_frame(self):
        """Limpia el frame de gráficos antes de dibujar uno nuevo."""
        for widget in self.chart_frame.winfo_children():
            widget.destroy()

    def show_sales_by_date_chart(self):
        """Muestra un gráfico de líneas con las ventas por fecha."""
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos.")
            return

        self._clear_chart_frame()
        data = self.db_manager.get_sales_by_date()

        if not data:
            ttk.Label(self.chart_frame, text="No hay datos de ventas por fecha para mostrar.").pack(expand=True)
            return

        fechas = [item['fecha'] for item in data]
        ingresos = [item['total_ingresos'] for item in data]

        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(fechas, ingresos, marker='o', linestyle='-', color='b')
        ax.set_title("Ingresos por Fecha", fontsize=14)
        ax.set_ylabel("Total Ingresos ($)")
        ax.grid(True, which='both', linestyle='--', linewidth=0.5)
        fig.autofmt_xdate() # Rota las fechas para que no se superpongan
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def show_payment_methods_chart(self):
        """Muestra un gráfico de torta con la distribución de formas de pago."""
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos.")
            return

        self._clear_chart_frame()
        data = self.db_manager.get_payment_methods_distribution()

        if not data:
            ttk.Label(self.chart_frame, text="No hay datos de formas de pago para mostrar.").pack(expand=True)
            return

        labels = [item['forma_pago'] for item in data]
        sizes = [item['cantidad'] for item in data]
        
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90, shadow=True)
        ax.axis('equal')  # Asegura que el gráfico sea un círculo.
        ax.set_title("Distribución de Formas de Pago", fontsize=14)
        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def show_top_products_chart(self):
        """Muestra un gráfico de barras con los productos más vendidos."""
        if not self.db_manager.connection:
            messagebox.showwarning("Sin Conexión", "Por favor, conéctate a una base de datos.")
            return

        self._clear_chart_frame()
        data = self.db_manager.get_top_selling_products(limit=5)

        if not data:
            ttk.Label(self.chart_frame, text="No hay datos de productos vendidos para mostrar.").pack(expand=True)
            return

        productos = [item['nombre'] for item in data]
        cantidades = [item['total_vendido'] for item in data]
        
        # Invertir para que el más vendido quede arriba
        productos.reverse()
        cantidades.reverse()

        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.barh(productos, cantidades, color='skyblue')
        ax.set_xlabel("Cantidad Vendida")
        ax.set_title("Top 5 Productos Más Vendidos", fontsize=14)
        
        # Añadir etiquetas a las barras
        for bar in bars:
            ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2, 
                    f'{int(bar.get_width())}', va='center')

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def insert_fake_products(self, num_products=200):
        """Genera e inserta productos falsos en la base de datos."""
        # Se requiere la conexión a la BD (self.db_manager.connection)
        if not self.db_manager.connection:
            messagebox.showwarning("Error", "Debes conectarte a una base de datos para generar productos.")
            return

        try:
            # Llama a la función de generación de datos
            products_data = generate_fake_product_data(num_products)
            
            # Insertar los productos usando el gestor de DB
            inserted_count = 0
            for product in products_data:
                # La función insert_product se encarga de la lógica de SQL
                if self.db_manager.insert_product(
                    product['nombre'],
                    product['codigo_barras'],
                    product['precio'],
                    product['stock'],
                    product['categoria_id']
                ):
                    inserted_count += 1
            
            self.load_product_data() # Recarga el Treeview de productos
            messagebox.showinfo("Carga Completa", f"Se han insertado {inserted_count} productos falsos exitosamente.")

        except Exception as e:
            messagebox.showerror("Error de Inserción", f"Ocurrió un error al insertar productos: {e}")
