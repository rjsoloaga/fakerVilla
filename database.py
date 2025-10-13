import os
import mysql.connector
import pyodbc
from datetime import datetime
from dotenv import load_dotenv 
from decimal import Decimal 

# --- Carga de Variables ---
# SÓLO cargamos el .env. La lógica de conexión NO se ejecuta al importar.
load_dotenv() 


class DatabaseManager:
    def __init__(self):
        self.db_type = None
        self.connection = None
        self.cursor = None

    def connect_mysql(self):
        """Conecta a MySQL usando credenciales de .env"""
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv('MYSQL_HOST'),
                user=os.getenv('MYSQL_USER'),
                password=os.getenv('MYSQL_PASSWORD'),
                database=os.getenv('MYSQL_DATABASE'),
                port=os.getenv('MYSQL_PORT', 3306)
            )
            self.cursor = self.connection.cursor()
            self.db_type = "MySQL"
            print("Conexión exitosa a MySQL.")
            return True
        except Exception as e:
            print(f"Error conectando a MySQL: {e}")
            return False

    def connect_sqlserver(self):
        """Conecta a SQL Server alternando entre credenciales LOCAL (Autenticación Windows) y REMOTE (Autenticación SQL)"""
        
        # Esto se define al presionar el botón 'Conectar'.
        DB_MODE = os.getenv('DB_MODE', 'REMOTE').upper() 
        print(f"Modo de conexión SQL Server activo: {DB_MODE}")
        
        # Variables Comunes
        DATABASE = os.getenv('SQLSERVER_DATABASE')
        DRIVER = os.getenv('SQL_SERVER_DRIVER')

        if DB_MODE == 'LOCAL':
            # 1. Modo LOCAL: Usa Autenticación de Windows (Trusted_Connection=yes)
            SERVER = os.getenv('LOCAL_SQLSERVER_HOST') 
            
            # NOTA: No necesitamos USER ni PASSWORD para la conexión local.
            connection_string = (
                f"DRIVER={DRIVER};"
                f"SERVER={SERVER};"
                f"DATABASE={DATABASE};"
                "Trusted_Connection=yes;" # <--- CLAVE PARA QUE FUNCIONE EN LOCAL
                "Encrypt=no;" 
            )
            
        else: # Modo 'REMOTE' (usa Autenticación de SQL Server con UID/PWD)
            SERVER = os.getenv('SQLSERVER_HOST') 
            USER = os.getenv('SQLSERVER_USER')   
            PASSWORD = os.getenv('SQLSERVER_PASSWORD')
            
            connection_string = (
                f"DRIVER={DRIVER};"
                f"SERVER={SERVER};" 
                f"DATABASE={DATABASE};"
                f"UID={USER};"
                f"PWD={PASSWORD};"
                "Encrypt=no;" 
            )

        try:
            self.connection = pyodbc.connect(connection_string, timeout=5)
            self.cursor = self.connection.cursor()
            self.db_type = "SQL Server"
            print(f"Conexión exitosa a SQL Server en modo: {DB_MODE} (Host: {SERVER})")
            return True
        except Exception as e:
            print(f"Error CONECTANDO a SQL Server en modo {DB_MODE} (Host: {SERVER}): {e}")
            self.connection = None 
            return False


    def close_connection(self):
        """Cierra la conexión a la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        self.connection = None
        self.cursor = None
        self.db_type = None

    def insert_product(self, nombre, codigo_barras, precio, stock, categoria_id=None):
        """Inserta un nuevo producto en la base de datos"""
        if not self.connection: return False
        try:
            if self.db_type == "MySQL":
                # MySQL asume nombre_producto, fecha_creacion
                sql = """
                INSERT INTO Productos 
                (nombre, codigo_barras, precio, stock, categoria_id, fecha_creacion)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
            else:
                # SQL Server usa 'nombre' de tu esquema.
                sql = """
                INSERT INTO Productos 
                (nombre, codigo_barras, precio, stock, categoria_id, fecha_creacion)
                VALUES (?, ?, ?, ?, ?, ?)
                """
            
            params = (nombre, codigo_barras, precio, stock, categoria_id, datetime.now())
            self.cursor.execute(sql, params)
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Error insertando producto: {e}")
            self.connection.rollback()
            return False

    def get_all_products(self):
        """Obtiene todos los productos de la base de datos"""
        if not self.connection:
            print("ERROR: No hay conexión a la base de datos.")
            return []
        try:
            # ESTA ES LA CONSULTA CORREGIDA QUE USA TUS NOMBRES DE COLUMNA (id, nombre, codigo_barras)
            # Y USA ALIAS (AS) para que Python reciba id_producto, nombre_producto, etc.
            sql = """
            SELECT 
                id AS id_producto,             
                nombre AS nombre_producto,     
                codigo_barras AS codigo,       
                precio, stock, categoria_id
            FROM Productos
            ORDER BY nombre
            """
            self.cursor.execute(sql)
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo productos: {e}")
            return []

    def insert_venta(self, venta_data):
        """Inserta una venta completa con sus detalles"""
        if not self.connection:
            print("ERROR: No hay conexión a la base de datos. No se puede insertar la venta.")
            return False
        
        try:
            # La tabla Ventas usa (fecha, total, total_iva, forma_pago, estado, observaciones)
            if self.db_type == "MySQL":
                sql_venta = """
                INSERT INTO Ventas 
                (fecha, total, total_iva, forma_pago, estado, observaciones)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
            else:
                sql_venta = """
                INSERT INTO Ventas 
                (fecha, total, total_iva, forma_pago, estado, observaciones)
                VALUES (?, ?, ?, ?, ?, ?)
                """
            
            params_venta = (
                datetime.now(),
                venta_data['total'],
                venta_data['total_iva'],
                venta_data['forma_pago'],
                'COMPLETADA',
                venta_data.get('observaciones', '')
            )
            
            self.cursor.execute(sql_venta, params_venta)
            
            # ✅ CORRECCIÓN - SOLO CAMBIA ESTE BLOQUE:
            if self.db_type == "MySQL":
                venta_id = self.cursor.lastrowid
            else:
                # SOLUCIÓN CONFIABLE PARA SQL SERVER
                self.cursor.execute("SELECT @@IDENTITY")
                venta_id_result = self.cursor.fetchone()
                venta_id = int(venta_id_result[0]) if venta_id_result and venta_id_result[0] is not None else None
                
                # Verificar que tenemos un ID válido
                if venta_id is None or venta_id == 0:
                    print("ERROR: No se pudo obtener el ID de la venta insertada")
                    self.connection.rollback()
                    return False
            # ✅ FIN DE LA CORRECCIÓN
            
            for detalle in venta_data['detalles']:
                self.insert_detalle_venta(venta_id, detalle)
                self.update_product_stock(detalle['producto_id'], -detalle['cantidad'])
            
            self.connection.commit()
            return True
        except Exception as e:
            print(f"Error insertando venta: {e}")
            self.connection.rollback()
            return False

    def insert_detalle_venta(self, venta_id, detalle):
        """Inserta un detalle de venta"""
        # La tabla Detalleventa usa (venta_id, producto_id, cantidad, precio_unitario, subtotal, monto_iva, precio_final)
        if self.db_type == "MySQL":
            sql = """
            INSERT INTO Detalleventa 
            (venta_id, producto_id, cantidad, precio_unitario, subtotal, monto_iva, precio_final)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
        else:
            sql = """
            INSERT INTO Detalleventa 
            (venta_id, producto_id, cantidad, precio_unitario, subtotal, monto_iva, precio_final)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """
        
        params = (
            venta_id,
            detalle['producto_id'],
            detalle['cantidad'],
            float(detalle['precio_unitario']) if isinstance(detalle['precio_unitario'], Decimal) else detalle['precio_unitario'],
            float(detalle['subtotal']) if isinstance(detalle['subtotal'], Decimal) else detalle['subtotal'],
            float(detalle['monto_iva']) if isinstance(detalle['monto_iva'], Decimal) else detalle['monto_iva'],
            float(detalle['precio_final']) if isinstance(detalle['precio_final'], Decimal) else detalle['precio_final']
        )
        
        self.cursor.execute(sql, params)


    def update_product_stock(self, producto_id, cantidad_cambio):
        """Actualiza el stock de un producto"""
        # CORRECCIÓN: Usamos 'id' de la tabla Productos
        if self.db_type == "MySQL":
            sql = "UPDATE Productos SET stock = stock + %s WHERE id = %s"
        else:
            sql = "UPDATE Productos SET stock = stock + ? WHERE id = ?"
        
        self.cursor.execute(sql, (cantidad_cambio, producto_id))

    def get_all_ventas(self):
        """Obtiene todas las Ventas"""
        if not self.connection: return []
        try:
            # CORRECCIÓN: Usamos 'id' de la tabla Ventas
            sql = """
            SELECT id, fecha, total, forma_pago, estado
            FROM Ventas
            ORDER BY fecha DESC
            """
            self.cursor.execute(sql)
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo Ventas: {e}")
            return []

    def get_sale_details(self, venta_id):
        """Obtiene los detalles de una venta específica"""
        if not self.connection: return []
        try:
            # CORRECCIÓN: JOIN Productos p ON dv.producto_id = p.id (Productos usa 'id')
            if self.db_type == "MySQL":
                 sql = """
                SELECT p.nombre_producto as nombre, dv.cantidad, dv.precio_unitario, dv.precio_final
                FROM Detalleventa dv
                JOIN Productos p ON dv.producto_id = p.id_item
                WHERE dv.venta_id = %s
                """
            else:
                 sql = """
                SELECT p.nombre as nombre_producto, dv.cantidad, dv.precio_unitario, dv.precio_final
                FROM Detalleventa dv
                JOIN Productos p ON dv.producto_id = p.id 
                WHERE dv.venta_id = ?
                """
            
            self.cursor.execute(sql, (venta_id,))
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo detalles de venta: {e}")
            return []

    def get_total_revenue(self):
        """Obtiene el ingreso total de todas las Ventas"""
        if not self.connection: return 0.0
        try:
            sql = "SELECT COALESCE(SUM(total), 0) as total FROM Ventas WHERE estado = 'COMPLETADA'"
            self.cursor.execute(sql)
            result = self.cursor.fetchone()
            return float(result[0]) if result and result[0] is not None else 0.0
        except Exception as e:
            print(f"Error obteniendo ingresos totales: {e}")
            return 0.0

    def get_top_selling_products(self, limit=5):
        """Obtiene los productos más vendidos"""
        if not self.connection: return []
        try:
            if self.db_type == "MySQL":
                sql = """
                SELECT p.nombre_producto as nombre, SUM(dv.cantidad) as total_vendido
                FROM Detalleventa dv
                JOIN Productos p ON dv.producto_id = p.id_item
                JOIN Ventas v ON dv.venta_id = v.id
                WHERE v.estado = 'COMPLETADA'
                GROUP BY p.id_item, p.nombre_item
                ORDER BY total_vendido DESC
                LIMIT %s
                """
                self.cursor.execute(sql, (limit,))
            else:
                # CORRECCIÓN: Usamos p.id y p.nombre (los campos reales)
                sql = """
                SELECT TOP {} p.nombre as nombre, SUM(dv.cantidad) as total_vendido
                FROM Detalleventa dv
                JOIN Productos p ON dv.producto_id = p.id 
                JOIN Ventas v ON dv.venta_id = v.id
                WHERE v.estado = 'COMPLETADA'
                GROUP BY p.id, p.nombre
                ORDER BY total_vendido DESC
                """.format(limit)
                self.cursor.execute(sql)
            
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error obteniendo top productos: {e}")
            return []

    # --- Métodos Dashboard (sin cambios, solo devuelven [] para evitar crash) ---
    def get_sales_by_hour(self):
        return []

    def get_payment_methods_distribution(self):
        return []

    def get_sales_by_date(self):
        return []