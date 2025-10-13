from faker import Faker
import random
import math
from decimal import Decimal
from datetime import datetime, timedelta

def generate_fake_product_data(num_products):
    fake = Faker('es_ES')
    products = []
    
    # Productos de supermercado organizados por categoría (ID 1-7)
    productos_por_categoria = {
        1: [  # Lácteos y Huevos
            "Leche Entera 1L", "Leche Desnatada 1L", "Yogur Natural", "Yogur de Fresa", 
            "Queso Cheddar 200g", "Queso Mozzarella 200g", "Mantequilla 250g", "Nata para Cocinar 200ml",
            "Huevos Blancos Pack 12", "Huevos Camperos Pack 6", "Yogur Griego", "Queso Parmesano 150g"
        ],
        2: [  # Frutas y Verduras
            "Manzanas Royal Gala 1kg", "Plátanos Canarios 1kg", "Naranjas Valencia 1kg", 
            "Tomates Pera 500g", "Lechuga Iceberg", "Zanahorias 1kg", "Cebollas Blancas 1kg",
            "Patatas 2kg", "Brócoli", "Aguacates Hass", "Limones 500g", "Uvas Blancas 500g"
        ],
        3: [  # Carnes y Pescados
            "Pechuga de Pollo 500g", "Filete de Ternera 400g", "Salchichas Frescas Pack 6",
            "Salmón Fresco 300g", "Merluza 400g", "Lomo de Cerdo 500g", "Hamburguesas Vacuno 4ud",
            "Bacon Ahumado 200g", "Pulpa de Cangrejo 150g", "Filetes de Pescado Blanco 400g"
        ],
        4: [  # Panadería
            "Pan de Molde Integral", "Baguette Fresca", "Croissants Mantequilla Pack 4",
            "Donuts Chocolate Pack 6", "Magdalenas Caseras Pack 6", "Tarta de Santiago",
            "Pan de Centeno", "Bollos Leche Pack 4", "Palmeras Chocolate", "Napolitanas Pack 4"
        ],
        5: [  # Bebidas
            "Agua Mineral 1.5L", "Coca-Cola 2L", "Zumo de Naranja 1L", "Cerveza Lager Pack 6",
            "Vino Tinto Rioja 750ml", "Café Molido 250g", "Té Verde 20 bolsitas", "Refresco Naranja 2L",
            "Leche de Almendras 1L", "Batido de Fresa 1L", "Bebida Energética 500ml", "Sidra Natural 750ml"
        ],
        6: [  # Congelados
            "Pizza 4 Quesos", "Lasagna Congelada 500g", "Patatas Fritas 1kg", 
            "Helado Vainilla 1L", "Verduras Mixtas 1kg", "Filetes de Pescado 400g",
            "Croquetas Jamón 12ud", "Nuggets Pollo 20ud", "Frutas del Bosque 500g", "Empanadillas Carne 6ud"
        ],
        7: [  # Despensa
            "Arroz Largo 1kg", "Pasta Espagueti 500g", "Aceite de Oliva 1L", "Tomate Frito 500g",
            "Atún en Aceite Lata", "Garbanzos Cocidos 400g", "Salsa de Soja 250ml", "Harina Trigo 1kg",
            "Azúcar Blanco 1kg", "Sal Marina 1kg", "Vinagre de Vino 500ml", "Miel Natural 500g"
        ]
    }
    
    marcas_supermercado = [
        "Hacendado", "Blanc", "Bosque Verde", "Deliplus", "Mercadona", "Carrefour",
        "Aliada", "DIA", "Eroski", "Auchan", "El Corte Inglés", "Caprabo"
    ]
    
    # Precios realistas por categoría (mínimo, máximo)
    precios_por_categoria = {
        1: (0.80, 8.50),    # Lácteos
        2: (1.20, 6.00),    # Frutas/Verduras
        3: (3.50, 25.00),   # Carnes/Pescados
        4: (1.00, 12.00),   # Panadería
        5: (0.60, 15.00),   # Bebidas
        6: (2.50, 18.00),   # Congelados
        7: (0.50, 9.00)     # Despensa
    }

    for _ in range(num_products):
        categoria_id = random.randint(1, 7)  # Tus categorías van del 1 al 7
        producto_base = random.choice(productos_por_categoria[categoria_id])
        marca = random.choice(marcas_supermercado)
        
        # Formato de nombre con marca
        product_name = f"{marca} {producto_base}"
        
        # Precio según categoría
        precio_min, precio_max = precios_por_categoria[categoria_id]
        precio = round(random.uniform(precio_min, precio_max), 2)
        
        # Stock realista
        stock = random.randint(10, 200)
        
        products.append({
            'nombre': product_name,
            'codigo_barras': fake.ean(length=13),
            'precio': precio,
            'stock': stock,
            'categoria_id': categoria_id  # Ahora los IDs 1-7 existen en Categorias
        })
    
    return products

def distribucion_poisson(lamda):
    """Genera números siguiendo una distribución de Poisson"""
    L = math.exp(-lamda)
    k = 0
    p = 1
    while p > L:
        k += 1
        p *= random.random()
    return k - 1

def get_hora_pico_probabilidad():
    """Probabilidad de ventas por hora del día (distribución normal)"""
    hora_actual = datetime.now().hour
    # Media en las 14:00 (hora pico), desviación de 3 horas
    media = 14
    desviacion = 3
    probabilidad = math.exp(-((hora_actual - media) ** 2) / (2 * desviacion ** 2))
    return probabilidad

def simulate_and_insert_data(db_manager, num_sales):
    """
    Simula ventas realistas de supermercado con distribuciones de probabilidad
    """
    productos = db_manager.get_all_products()
    if not productos:
        return {"error": "No hay productos en la base de datos para simular ventas."}

    ventas_exitosas = 0
    productos_vendidos_totales = 0
    
    for i in range(num_sales):
        # Número de items por venta (distribución Poisson)
        num_items = distribucion_poisson(3.5) + 1  # Media de 4.5 items por venta
        num_items = min(num_items, 15)  # Máximo 15 items por venta
        
        # Ajustar por hora del día (más ventas en horas pico)
        prob_hora = get_hora_pico_probabilidad()
        if random.random() > prob_hora * 0.8:  # Reducir ventas en horas valle
            if random.random() < 0.3:  # 30% de probabilidad de saltar venta
                continue
        
        # Seleccionar productos aleatorios
        items_en_venta = random.sample(productos, min(num_items, len(productos)))
        
        if not items_en_venta:
            continue
        
        detalles_venta = []
        total_venta = Decimal('0.0')

        for item in items_en_venta:
            # Cantidad basada en distribución
            cantidad = distribucion_poisson(1.5) + 1  # 1-4 unidades normalmente
            cantidad = min(cantidad, 5)  # Máximo 5 unidades por producto
            
            # Verificar stock disponible
            if item['stock'] < cantidad:
                cantidad = item['stock']  # Vender solo lo disponible
                if cantidad <= 0:
                    continue  # Saltar producto sin stock

            # Cálculos financieros
            precio_unitario = Decimal(str(item['precio']))
            subtotal = precio_unitario * Decimal(str(cantidad))
            monto_iva = subtotal * Decimal('0.10')  # IVA reducido 10% para alimentación
            precio_final = subtotal + monto_iva

            detalles_venta.append({
                'producto_id': item['id_producto'],
                'cantidad': cantidad,
                'precio_unitario': float(precio_unitario),
                'subtotal': float(subtotal),
                'monto_iva': float(monto_iva),
                'precio_final': float(precio_final)
            })
            total_venta += precio_final
            productos_vendidos_totales += cantidad

        # Si no hay productos válidos, saltar esta venta
        if not detalles_venta:
            continue

        # Forma de pago con distribución realista
        formas_pago = ['EFECTIVO'] * 4 + ['TARJETA'] * 5 + ['TRANSFERENCIA'] * 1
        forma_pago = random.choice(formas_pago)
        
        # Observaciones realistas
        observaciones_opciones = [
            'Compra semanal', 'Compra diaria', 'Productos frescos',
            'Promoción especial', 'Cliente habitual', 'Compra online',
            'Recogida en tienda', 'Sin observaciones'
        ]
        
        venta_data = {
            'total': float(total_venta),
            'total_iva': float(sum(Decimal(str(d['monto_iva'])) for d in detalles_venta)),
            'forma_pago': forma_pago,
            'observaciones': random.choice(observaciones_opciones),
            'detalles': detalles_venta
        }

        # Insertar venta en la base de datos
        if db_manager.insert_venta(venta_data):
            ventas_exitosas += 1

    return {
        "ventas": ventas_exitosas,
        "productos_vendidos": productos_vendidos_totales,
        "message": f"{ventas_exitosas} ventas simuladas ({productos_vendidos_totales} productos vendidos)"
    }









"""from faker import Faker
import random
from decimal import Decimal

def generate_fake_product_data(num_products):
    fake = Faker('es_ES')
    products = []
    for _ in range(num_products):
        products.append({
            'nombre': fake.ecommerce_name(),
            'codigo_barras': fake.ean(length=13),
            'precio': round(random.uniform(5.0, 250.0), 2),
            'stock': random.randint(10, 200),
            'categoria_id': random.randint(1, 5) # Asumiendo 5 categorías existentes
        })
    return products

def simulate_and_insert_data(db_manager, num_sales):
    productos = db_manager.get_all_products()
    if not productos:
        return {"error": "No hay productos en la base de datos para simular ventas."}

    ventas_exitosas = 0
    for _ in range(num_sales):
        num_items = random.randint(1, 4)
        items_en_venta = random.sample(productos, min(num_items, len(productos)))
        
        detalles_venta = []
        total_venta = 0

        for item in items_en_venta:
            cantidad = random.randint(1, 3)
            if item['stock'] < cantidad:
                continue # No hay suficiente stock para este item

            precio_unitario = item['precio'] # Esto ya es un Decimal
            subtotal = Decimal(cantidad) * precio_unitario
            monto_iva = subtotal * Decimal('0.21') # Usar Decimal para el cálculo
            precio_final = subtotal + monto_iva

            detalles_venta.append({
                'producto_id': item['id_producto'],
                'cantidad': cantidad,
                'precio_unitario': precio_unitario,
                'subtotal': subtotal,
                'monto_iva': monto_iva,
                'precio_final': precio_final
            })
            total_venta += precio_final

        if not detalles_venta:
            continue # No se agregaron productos a esta venta

        forma_pago = random.choice(['EFECTIVO', 'TARJETA', 'TRANSFERENCIA'])
        
        venta_data = {
            'total': total_venta,
            'total_iva': sum(d['monto_iva'] for d in detalles_venta),
            'forma_pago': forma_pago,
            'observaciones': 'Venta generada por simulación',
            'detalles': detalles_venta
        }

        if db_manager.insert_venta(venta_data):
            ventas_exitosas += 1

    return {"ventas": ventas_exitosas, "message": f"{ventas_exitosas} de {num_sales} ventas fueron simuladas exitosamente."}"""