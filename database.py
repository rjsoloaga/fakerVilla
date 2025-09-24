import mysql.connector
import pyodbc
from dotenv import load_dotenv
import os


load_dotenv()

class DatabaseManager:
    def __init__(self):
        self.db_type = None
        self.connection = None
        self.cursor = None

    def connect_mysql(self):
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv("MYSQL_HOST"),
                user=os.getenv("MYSQL_USER"),
                password=os.getenv("MYSQL_PASSWORD"),
                database=os.getenv("MYSQL_DATABASE"),
                port=int(os.getenv("MYSQL_PORT", 3306))
            )
            self.cursor = self.connection.cursor()
            self.db_type = "MySQL"
            print("Conexión a la base de datos MySQL establecida.")
            return True
        except mysql.connector.Error as err:
            print(f"Error al conectar a MySQL: {err}")
            self.connection = None
            self.cursor = None
            return False
        except Exception as e:
            print(f"Ocurrió un error inesperado durante la conexión a MySQL: {e}")
            self.connection = None
            self.cursor = None
            return False

    def connect_sqlserver(self):
        try:
            sql_server_host = os.getenv("SQLSERVER_HOST")
            sql_server_user = os.getenv("SQLSERVER_USER")
            sql_server_password = os.getenv("SQLSERVER_PASSWORD")
            sql_server_database = os.getenv("SQLSERVER_DATABASE")
            sql_server_port = os.getenv("SQLSERVER_PORT", "1433")

            connection_string = (
                f"DRIVER={{SQL Server}};"
                f"SERVER={sql_server_host},{sql_server_port};"
                f"DATABASE={sql_server_database};"
                f"UID={sql_server_user};"
                f"PWD={sql_server_password};"
            )
            
            print(f"DEBUG - Connection String: {connection_string}")

            self.connection = pyodbc.connect(connection_string)
            self.cursor = self.connection.cursor()
            self.db_type = "SQL Server"
            print("Conexión a la base de datos SQL Server establecida.")
            return True
        except pyodbc.Error as err:
            sqlstate = err.args[0]
            message = err.args[1]
            print(f"Error al conectar a SQL Server (pyodbc): SQLSTATE {sqlstate} - {message}")
            self.connection = None
            self.cursor = None
            return False
        except Exception as e:
            print(f"Ocurrió un error inesperado durante la conexión a SQL Server: {e}")
            self.connection = None
            self.cursor = None
            return False

    def close_connection(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        self.connection = None
        self.cursor = None
        self.db_type = None
        print("Conexión a la base de datos cerrada.")

    def insert_product(self, nombre_producto, codigo, fecha_vencimiento):
        if not self.connection:
            print("No hay conexión a la base de datos.")
            return False

        try:
            if self.db_type == "MySQL":
                sql = "INSERT INTO productos (nombre_producto, codigo, fecha_vencimiento) VALUES (%s, %s, %s)"
                self.cursor.execute(sql, (nombre_producto, codigo, fecha_vencimiento))
            elif self.db_type == "SQL Server":
                sql = "INSERT INTO productos (nombre_producto, codigo, fecha_vencimiento) VALUES (?, ?, ?)"
                # Aseguramos que la fecha_vencimiento sea una cadena en formato YYYY-MM-DD
                # y pasamos los parámetros como una tupla.
                fecha_vencimiento_str = fecha_vencimiento.strftime("%Y-%m-%d") if fecha_vencimiento else None
                self.cursor.execute(sql, (nombre_producto, codigo, fecha_vencimiento_str))
            else:
                print("Tipo de base de datos no reconocido para la inserción.")
                return False

            self.connection.commit()
            return True
        except Exception as e:
            print(f"Error al insertar producto: {e}")
            self.connection.rollback()
            return False

    def get_all_products(self):
        if not self.connection:
            print("No hay conexión a la base de datos.")
            return []
        try:
            sql = "SELECT id_producto, nombre_producto, codigo, fecha_vencimiento FROM productos"
            self.cursor.execute(sql)
            # Devolver como lista de diccionarios para facilitar el acceso
            columns = [column[0] for column in self.cursor.description]
            return [dict(zip(columns, row)) for row in self.cursor.fetchall()]
        except Exception as e:
            print(f"Error al obtener productos: {e}")
            return []

    def check_existing_data(self, table_name):
        if not self.connection:
            return 0
        try:
            self.cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
            return self.cursor.fetchone()[0]
        except Exception as e:
            # La tabla podría no existir, lo cual es un caso de uso válido
            print(f"Nota: No se pudo verificar la tabla {table_name}. Puede que no exista aún. Error: {e}")
            return 0

    def insert_punto_venta(self, punto_venta):
        if not self.connection:
            print("No hay conexión a la base de datos.")
            return False
        try:
            if self.db_type == "MySQL":
                sql = "INSERT INTO puntos_venta (id_punto_venta, nombre, direccion, telefono) VALUES (%s, %s, %s, %s)"
                params = (punto_venta['id'], punto_venta['nombre'], punto_venta['direccion'], punto_venta['telefono'])
            elif self.db_type == "SQL Server":
                # Habilitar IDENTITY_INSERT para poder insertar IDs manualmente
                self.cursor.execute("SET IDENTITY_INSERT puntos_venta ON")
                sql = "INSERT INTO puntos_venta (id_punto_venta, nombre, direccion, telefono) VALUES (?, ?, ?, ?)"
                params = (punto_venta['id'], punto_venta['nombre'], punto_venta['direccion'], punto_venta['telefono'])
            else:
                return False

            self.cursor.execute(sql, params)

            if self.db_type == "SQL Server":
                self.cursor.execute("SET IDENTITY_INSERT puntos_venta OFF")

            self.connection.commit()
            return True
        except Exception as e:
            print(f"Error al insertar punto de venta: {e}")
            self.connection.rollback()
            return False

    def insert_venta(self, venta):
        if not self.connection:
            return None
        try:
            if self.db_type == "MySQL":
                sql = "INSERT INTO ventas (fecha, total, total_iva, descuento, forma_pago, estado, observaciones, id_punto_venta) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
                params = (venta['fecha'], venta['total'], venta['total_iva'], venta['descuento'], venta['forma_pago'], venta['estado'], venta['observaciones'], venta['punto_venta_id'])
                self.cursor.execute(sql, params)
                self.connection.commit()
                return self.cursor.lastrowid
            elif self.db_type == "SQL Server":
                sql = "INSERT INTO ventas (fecha, total, total_iva, descuento, forma_pago, estado, observaciones, id_punto_venta) OUTPUT INSERTED.id_venta VALUES (?, ?, ?, ?, ?, ?, ?, ?)"
                params = (venta['fecha'], venta['total'], venta['total_iva'], venta['descuento'], venta['forma_pago'], venta['estado'], venta['observaciones'], venta['punto_venta_id'])
                self.cursor.execute(sql, params)
                venta_id = self.cursor.fetchone()[0]
                self.connection.commit()
                return venta_id
        except Exception as e:
            print(f"Error al insertar venta: {e}")
            self.connection.rollback()
            return None

    def insert_detalle_venta(self, detalle):
        if not self.connection:
            return False
        try:
            if self.db_type == "MySQL":
                sql = "INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal, monto_iva, precio_final) VALUES (%s, %s, %s, %s, %s, %s, %s)"
            else: # SQL Server
                sql = "INSERT INTO detalle_ventas (id_venta, id_producto, cantidad, precio_unitario, subtotal, monto_iva, precio_final) VALUES (?, ?, ?, ?, ?, ?, ?)"
            
            params = (detalle['venta_id'], detalle['producto_id'], detalle['cantidad'], detalle['precio_unitario'], detalle['subtotal'], detalle['monto_iva'], detalle['precio_final'])
            self.cursor.execute(sql, params)
            # El commit se hará de forma masiva en la lógica de negocio
            return True
        except Exception as e:
            print(f"Error al insertar detalle de venta: {e}")
            return False

    def get_all_ventas(self):
        if not self.connection:
            return []
        try:
            sql = """
                SELECT v.id_venta, v.fecha, v.total, pv.nombre, v.forma_pago, v.estado
                FROM ventas v
                JOIN puntos_venta pv ON v.id_punto_venta = pv.id_punto_venta
                ORDER BY v.fecha DESC
            """
            self.cursor.execute(sql)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error al obtener ventas: {e}")
            return []