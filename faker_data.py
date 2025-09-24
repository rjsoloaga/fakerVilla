def generate_fake_ventas(num_ventas, puntos_venta, productos, hora_inicio=8, hora_fin=22):
    """
    Genera ventas simuladas utilizando una distribución de probabilidad ponderada para la hora,
    concentrando las ventas en horarios pico para mayor realismo.
    """
    fake = Faker('es_ES')
    ventas = []
    detalle_ventas = []

    # Definición de bloques horarios y sus pesos (probabilidades relativas)
    # (Bloque, Peso) -> Mayor peso = más ventas en ese bloque.
    bloques_horarios = [
        (range(8, 11),  10),  # Mañana (baja actividad)
        (range(11, 14), 35),  # Pico Mediodía (muy alta actividad)
        (range(14, 18), 20),  # Tarde (actividad media)
        (range(18, 21), 30),  # Pico Tarde/Noche (alta actividad)
        (range(21, 23), 5),   # Cierre (muy baja actividad)
    ]
    horas_posibles, pesos = zip(*bloques_horarios)

    # Horarios pico para determinar la cantidad de cajas abiertas
    horarios_pico_cajas = list(range(11,15)) + list(range(18,22))

    for _ in range(num_ventas):
        # 1. Elegir un bloque horario basado en la distribución de probabilidad (pesos)
        bloque_elegido = random.choices(horas_posibles, weights=pesos, k=1)[0]
        
        # 2. Elegir una hora y minuto aleatorios DENTRO de ese bloque
        hora = random.choice(bloque_elegido)
        minuto = random.randint(0, 59)
        fecha = datetime.combine(date.today(), time(hour=hora, minute=minuto))

        # 3. Determinar puntos de venta activos (cajas abiertas)
        if hora in horarios_pico_cajas:
            puntos_activos = puntos_venta  # Todas las cajas abiertas
        else:
            # Fuera de hora pico, solo la mitad de las cajas (mínimo 1)
            num_cajas_abiertas = max(1, len(puntos_venta) // 2)
            puntos_activos = random.sample(puntos_venta, k=num_cajas_abiertas)
        punto_venta = random.choice(puntos_activos)
        # Generar venta
        venta_id = len(ventas)+1
        total_productos = random.randint(1,6)
        productos_venta = random.sample(productos, k=total_productos)
        total = 0
        total_iva = 0
        descuento = round(random.uniform(0, 50),2) if random.random() < 0.2 else 0
        for prod in productos_venta:
            cantidad = random.randint(1,5)
            precio_unitario = round(random.uniform(100, 2000),2)
            monto_iva = round(precio_unitario * cantidad * 0.21,2)
            subtotal = round(precio_unitario * cantidad,2)
            precio_final = subtotal + monto_iva
            detalle_ventas.append({
                "venta_id": venta_id,
                "producto_id": prod.get("id", 1),
                "cantidad": cantidad,
                "precio_unitario": precio_unitario,
                "precio_final": precio_final,
                "monto_iva": monto_iva,
                "subtotal": subtotal
            })
            total += precio_final
            total_iva += monto_iva
        ventas.append({
            "id": venta_id,
            "fecha": fecha,
            "total": total,
            "total_iva": total_iva,
            "descuento": descuento,
            "forma_pago": random.choice(["EFECTIVO","TARJETA","DEBITO","QR"]),
            "estado": "FINALIZADA",
            "observaciones": fake.sentence(),
            "punto_venta_id": punto_venta["id"]
        })
    return ventas, detalle_ventas

from faker import Faker
from datetime import date, timedelta, datetime, time
import random

def generate_fake_puntos_venta(num_puntos=12):
    """Genera una lista de puntos de venta simulados (caja1 a caja12)"""
    fake = Faker('es_ES')
    puntos_venta = []
    for i in range(1, num_puntos+1):
        puntos_venta.append({
            "id": i,
            "nombre": f"caja{i}",
            "direccion": fake.address(),
            "telefono": fake.phone_number()
        })
    return puntos_venta

def generate_fake_product_data(num_products):
    fake = Faker('es_ES') # Puedes usar 'es_ES' para datos en español o 'en_US'
    products = []

    # Lista de tipos de productos alimenticios para combinar
    tipos_alimentos = [
        # Lácteos y panificados
        "Leche", "Yogur", "Queso", "Pan", "Galletas", "Manteca", "Crema", "Flan", "Postre", "Budín",
        # Cereales y harinas
        "Arroz", "Pasta", "Harina", "Cereal", "Avena", "Polenta", "Fideos", "Tortillas",
        # Azúcares y aceites
        "Aceite", "Azúcar", "Sal", "Vinagre", "Miel", "Salsa", "Mayonesa", "Ketchup",
        # Bebidas
        "Café", "Té", "Jugo", "Agua", "Gaseosa", "Cerveza", "Vino", "Energizante",
        # Carnes y proteínas
        "Carne", "Pollo", "Pescado", "Cerdo", "Hamburguesa", "Salchicha", "Chorizo", "Milanesa",
        # Frutas y verduras
        "Frutas", "Verduras", "Banana", "Manzana", "Naranja", "Papa", "Tomate", "Lechuga", "Cebolla",
        # Conservas y congelados
        "Mermelada", "Chocolate", "Sopa", "Enlatados", "Congelados", "Embutidos", "Pickles", "Helado",
        # Limpieza y hogar
        "Detergente", "Lavandina", "Jabón", "Shampoo", "Acondicionador", "Papel Higiénico", "Servilleta", "Toalla",
        # Higiene personal
        "Desodorante", "Pasta Dental", "Cepillo de Dientes", "Toallitas", "Algodón", "Hisopos"
    ]

    # Lista de adjetivos o complementos para hacer los nombres más variados
    complementos = [
        "entero", "descremado", "integral", "blanco", "de trigo", "extra virgen",
        "refinado", "molido", "instantáneo", "negro", "verde", "000", "0000",
        "fresco", "magro", "trozado", "enlatado", "orgánico", "natural", "light",
        "con fibra", "sin azúcar", "premium", "artesanal", "casero", "condensada",
        "de colores", "de frutas", "de verduras", "ahumado", "dulce", "salado"
    ]

    for i in range(num_products):
        # Elegir un tipo de alimento principal
        nombre_base = random.choice(tipos_alimentos)

        # Opcionalmente, añadir un complemento para mayor variedad
        if random.random() > 0.3: # 70% de probabilidad de añadir un complemento
            complemento_aleatorio = random.choice(complementos)
            # Asegurarse de que el complemento tenga sentido con el nombre base
            if "Leche" in nombre_base and ("entero" in complemento_aleatorio or "descremado" in complemento_aleatorio):
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Pan" in nombre_base and "integral" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Aceite" in nombre_base and "extra virgen" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Arroz" in nombre_base and "integral" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Café" in nombre_base and ("molido" in complemento_aleatorio or "instantáneo" in complemento_aleatorio):
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Chocolate" in nombre_base and ("amargo" in complemento_aleatorio or "con leche" in complemento_aleatorio):
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Jugo" in nombre_base and "natural" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif "Embutidos" in nombre_base and "ahumado" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            elif nombre_base in ["Frutas", "Verduras"] and "orgánico" in complemento_aleatorio:
                nombre = f"{nombre_base} {complemento_aleatorio}"
            else:
                nombre = f"{nombre_base} {fake.word()}" # Si no hay un match directo, usar una palabra al azar de faker

        else:
            nombre = nombre_base


        codigo = fake.unique.ean13() # esto es para tratar de ponerle un codigo de barras lo mas realista posible

        # Fecha de vencimiento: entre 1 mes y 1 año (365 días) a partir de hoy
        
        dias_para_vencimiento = random.randint(30, 365)
        fecha_vencimiento = date.today() + timedelta(days=dias_para_vencimiento)

        products.append({
            "id": i+1,
            "nombre_producto": nombre,
            "codigo": codigo,
            "fecha_vencimiento": fecha_vencimiento
        })
    return products

def simulate_and_insert_data(db_manager, num_ventas):
    """
    Orquesta la simulación e inserción de datos de ventas en la base de datos.
    """
    total_puntos_venta = 12

    # 1. Insertar puntos de venta si no existen
    if db_manager.check_existing_data('puntos_venta') == 0:
        print("No se encontraron puntos de venta. Generando e insertando...")
        puntos_venta_data = generate_fake_puntos_venta(total_puntos_venta)
        for pv in puntos_venta_data:
            db_manager.insert_punto_venta(pv)
        print(f"{total_puntos_venta} puntos de venta insertados.")
    else:
        print("Puntos de venta ya existen en la base de datos.")
        puntos_venta_data = [{'id': i, 'nombre': f'caja{i}'} for i in range(1, total_puntos_venta + 1)]

    # 2. Obtener productos de la base de datos
    productos_en_db = db_manager.get_all_products()
    if not productos_en_db:
        return {"error": "No hay productos en la base de datos. Por favor, carga productos primero."}

    # 3. Generar ventas y detalles
    print(f"Generando {num_ventas} ventas simuladas...")
    ventas, detalle_ventas = generate_fake_ventas(num_ventas, puntos_venta_data, productos_en_db)

    # 4. Insertar ventas y detalles en la base de datos
    ventas_insertadas = 0
    detalles_insertados = 0
    for venta in ventas:
        # Insertar la venta y obtener su nuevo ID
        venta_id_en_db = db_manager.insert_venta(venta)
        if venta_id_en_db:
            ventas_insertadas += 1
            # Filtrar los detalles correspondientes a esta venta
            detalles_de_esta_venta = [d for d in detalle_ventas if d['venta_id'] == venta['id']]
            for detalle in detalles_de_esta_venta:
                detalle['venta_id'] = venta_id_en_db # Actualizar con el ID real de la BD
                if db_manager.insert_detalle_venta(detalle):
                    detalles_insertados += 1
            db_manager.connection.commit() # Commit por cada venta y sus detalles

    return {
        "message": f"Simulación completada. Ventas insertadas: {ventas_insertadas}. Detalles insertados: {detalles_insertados}.",
        "ventas": ventas_insertadas,
        "detalles": detalles_insertados
    }

if __name__ == '__main__':
    print("Este script ahora se importa como un módulo. Ejecútalo a través de app.py.")
    print("Generando 5 productos alimenticios de ejemplo para demostración:")
    sample_products = generate_fake_product_data(5)
    for product in sample_products:
        print(f"  - {product['nombre_producto']} (Código: {product['codigo']})")