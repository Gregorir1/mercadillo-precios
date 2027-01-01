import json
import os
import re
import time
from datetime import datetime
from urllib.parse import quote
import requests

ARCHIVO_SALIDA = "precios_base.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "es-CO,es;q=0.9",
}

TIENDAS_VTEX = {
    "carulla": "https://www.carulla.com",
    "jumbo": "https://www.tiendasjumbo.co",
    "olimpica": "https://www.olimpica.com",
    "makro": "https://tienda.makro.com.co",
}

INGREDIENTES = [
    # PROTEÍNAS (7)
    {"id": "huevos_aa", "nombre": "Huevos AA", "busqueda": "huevos aa", "categoria": "proteinas", "unidad_base": "unidad", "presentacion_default": 30, "peso_unidad_aprox": 1, "excluir": ["kinder", "chocolate", "codorniz"]},
    {"id": "pechuga_pollo", "nombre": "Pechuga de pollo", "busqueda": "pechuga de pollo", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 1000, "peso_unidad_aprox": 500, "excluir": ["jamón", "jamon", "mortadela", "salchicha", "nugget", "apanada", "caldo", "medallon"]},
    {"id": "carne_molida", "nombre": "Carne molida de res", "busqueda": "carne molida res", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["pollo", "cerdo", "soya", "hamburguesa", "albóndiga", "albondiga", "salsa", "condimento"]},
    {"id": "atun_lata", "nombre": "Atún en lata", "busqueda": "atun lomitos aceite", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 160, "peso_unidad_aprox": 160, "excluir": ["ensalada", "salsa", "gato", "perro"]},
    {"id": "jamon_pollo", "nombre": "Jamón de pollo", "busqueda": "jamon de pollo", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 230, "peso_unidad_aprox": 230, "excluir": ["perro", "salchicha", "medallon", "cena"]},
    {"id": "queso_campesino", "nombre": "Queso campesino", "busqueda": "queso campesino", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 250, "peso_unidad_aprox": 250, "excluir": ["snack", "papa", "dorito", "arepa", "empanada", "pan"]},
    {"id": "tilapia_filete", "nombre": "Filete de tilapia", "busqueda": "filete tilapia", "categoria": "proteinas", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["apanado", "nugget", "sopa"]},

    # CARBOHIDRATOS (6)
    {"id": "arroz_blanco", "nombre": "Arroz blanco", "busqueda": "arroz blanco", "categoria": "carbohidratos", "unidad_base": "g", "presentacion_default": 1000, "peso_unidad_aprox": 1000, "excluir": ["integral", "parbolizado", "saborizado", "leche", "harina", "bebida"]},
    {"id": "pasta_spaghetti", "nombre": "Pasta spaghetti", "busqueda": "pasta spaghetti", "categoria": "carbohidratos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["salsa", "sopa", "instantanea", "ramen", "gluten free"]},
    {"id": "papa_pastusa", "nombre": "Papa pastusa", "busqueda": "papa pastusa", "categoria": "carbohidratos", "unidad_base": "g", "presentacion_default": 1000, "peso_unidad_aprox": 150, "excluir": ["frita", "paquete", "margarita", "pringles", "congelada", "criolla"]},
    {"id": "platano_maduro", "nombre": "Plátano maduro", "busqueda": "platano maduro", "categoria": "carbohidratos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 300, "excluir": ["tajada", "congelado", "paquete", "snack"]},
    {"id": "arepa_blanca", "nombre": "Arepa blanca", "busqueda": "arepa maiz", "categoria": "carbohidratos", "unidad_base": "unidad", "presentacion_default": 5, "peso_unidad_aprox": 1, "excluir": ["harina", "chocolo", "queso", "congelada"]},
    {"id": "pan_tajado", "nombre": "Pan tajado blanco", "busqueda": "pan tajado blanco", "categoria": "carbohidratos", "unidad_base": "g", "presentacion_default": 450, "peso_unidad_aprox": 450, "excluir": ["integral", "artesanal", "hamburguesa", "perro", "rallado", "tostado"]},

    # GRANOS (3)
    {"id": "frijol_cargamanto", "nombre": "Fríjoles", "busqueda": "frijol cargamanto", "categoria": "granos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["lata", "salsa", "refrito", "sopa"]},
    {"id": "lentejas", "nombre": "Lentejas", "busqueda": "lenteja", "categoria": "granos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["lata", "sopa", "pasta"]},
    {"id": "arveja_seca", "nombre": "Arveja seca", "busqueda": "arveja verde seca", "categoria": "granos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["lata", "congelada", "bandeja"]},

    # VERDURAS (8)
    {"id": "tomate_chonto", "nombre": "Tomate chonto", "busqueda": "tomate chonto", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 130, "excluir": ["salsa", "pasta", "lata", "sopa", "pelado", "deshidratado"]},
    {"id": "cebolla_larga", "nombre": "Cebolla larga", "busqueda": "cebolla larga", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 250, "excluir": ["polvo", "deshidratada", "salsa"]},
    {"id": "cebolla_cabezona", "nombre": "Cebolla cabezona blanca", "busqueda": "cebolla cabezona", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 150, "excluir": ["polvo", "deshidratada", "encurtida", "aros", "roja"]},
    {"id": "zanahoria", "nombre": "Zanahoria", "busqueda": "zanahoria", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 150, "excluir": ["jugo", "torta", "compota", "lata", "congelada"]},
    {"id": "ajo", "nombre": "Ajo", "busqueda": "ajo malla", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 150, "peso_unidad_aprox": 50, "excluir": ["ajonjoli", "ajonjolí", "recipiente", "prensa", "picador", "polvo", "pasta", "salsa", "pan", "sal"]},
    {"id": "pimenton", "nombre": "Pimentón rojo", "busqueda": "pimenton rojo", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 200, "excluir": ["polvo", "paprika", "salsa", "conserva"]},
    {"id": "cilantro", "nombre": "Cilantro", "busqueda": "cilantro", "categoria": "verduras", "unidad_base": "g", "presentacion_default": 100, "peso_unidad_aprox": 100, "excluir": ["semilla", "polvo", "salsa"]},
    {"id": "lechuga", "nombre": "Lechuga batavia", "busqueda": "lechuga batavia", "categoria": "verduras", "unidad_base": "unidad", "presentacion_default": 1, "peso_unidad_aprox": 1, "excluir": ["mix", "aderezo"]},

    # FRUTAS (3)
    {"id": "banano", "nombre": "Banano criollo", "busqueda": "banano", "categoria": "frutas", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 120, "excluir": ["compota", "deshidratado", "yogur", "galleta", "helado", "pasas"]},
    {"id": "limon", "nombre": "Limón tahití", "busqueda": "limon tahiti", "categoria": "frutas", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 90, "excluir": ["jugo", "soda", "te", "limonada", "jabon", "lavaloza"]},
    {"id": "papaya", "nombre": "Papaya", "busqueda": "papaya", "categoria": "frutas", "unidad_base": "g", "presentacion_default": 1500, "peso_unidad_aprox": 1500, "excluir": ["jugo", "dulce", "deshidratada", "jabon"]},

    # LÁCTEOS Y DESAYUNO (4)
    {"id": "leche_entera", "nombre": "Leche entera", "busqueda": "leche entera bolsa", "categoria": "lacteos", "unidad_base": "ml", "presentacion_default": 900, "peso_unidad_aprox": 900, "excluir": ["polvo", "deslactosada", "condensada", "almendra", "avena", "coco"]},
    {"id": "avena_hojuelas", "nombre": "Avena en hojuelas", "busqueda": "avena hojuelas", "categoria": "lacteos", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["bebida", "galleta", "barra", "instantanea"]},
    {"id": "yogur_natural", "nombre": "Yogur natural", "busqueda": "yogurt natural", "categoria": "lacteos", "unidad_base": "ml", "presentacion_default": 1000, "peso_unidad_aprox": 1000, "excluir": ["griego", "fresa", "melocoton", "mora", "cereal", "baby"]},
    {"id": "mantequilla", "nombre": "Mantequilla", "busqueda": "mantequilla con sal", "categoria": "lacteos", "unidad_base": "g", "presentacion_default": 250, "peso_unidad_aprox": 250, "excluir": ["mani", "almendra", "palomitas", "galleta"]},

    # DESPENSA (4)
    {"id": "aceite_vegetal", "nombre": "Aceite vegetal", "busqueda": "aceite vegetal 1000ml", "categoria": "despensa", "unidad_base": "ml", "presentacion_default": 1000, "peso_unidad_aprox": 1000, "excluir": ["oliva", "coco", "spray", "ajonjoli", "sesamo", "aguacate"]},
    {"id": "sal_refinada", "nombre": "Sal refinada", "busqueda": "sal refisal", "categoria": "despensa", "unidad_base": "g", "presentacion_default": 1000, "peso_unidad_aprox": 1000, "excluir": ["marina", "himalaya", "ajo", "light", "parrilla"]},
    {"id": "panela", "nombre": "Panela", "busqueda": "panela", "categoria": "despensa", "unidad_base": "g", "presentacion_default": 500, "peso_unidad_aprox": 500, "excluir": ["pulverizada", "limon", "instantanea", "te", "galleta"]},
    {"id": "salsa_tomate", "nombre": "Salsa de tomate", "busqueda": "salsa de tomate doy pack", "categoria": "despensa", "unidad_base": "g", "presentacion_default": 400, "peso_unidad_aprox": 400, "excluir": ["pasta", "sopa", "pizza", "atun", "sardina"]},
]


def cargar_datos_previos():
    if os.path.exists(ARCHIVO_SALIDA):
        try:
            with open(ARCHIVO_SALIDA, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"ingredientes": []}


def extraer_presentacion(nombre_producto, ing):
    texto = nombre_producto.lower()
    unidad_base = ing["unidad_base"]

    # Detectar peso explícito (kg, kgr, g, gr, lb)
    m_kg = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:kg|kgr|kilo|kilos)\b", texto)
    m_g = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:g|gr|grs|gramos)\b", texto)
    m_lb = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:lb|libra|libras)\b", texto)
    m_l = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:l|lt|litro|litros)\b", texto)
    m_ml = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:ml|cc)\b", texto)
    m_und = re.search(r"\b(\d+)\s*(?:und|unid|unidades)\b", texto)

    if unidad_base == "g":
        if m_kg:
            return int(float(m_kg.group(1).replace(",", ".")) * 1000)
        if m_g:
            return int(float(m_g.group(1).replace(",", ".")))
        if m_lb:
            return int(float(m_lb.group(1).replace(",", ".")) * 500)
        if m_und:
            return int(m_und.group(1)) * ing.get("peso_unidad_aprox", 150)

    elif unidad_base == "ml":
        if m_l:
            return int(float(m_l.group(1).replace(",", ".")) * 1000)
        if m_ml:
            return int(float(m_ml.group(1).replace(",", ".")))
        if m_g:
            return int(float(m_g.group(1).replace(",", ".")))

    elif unidad_base == "unidad":
        m_u = re.search(r"(?:x|por|\()\s*(\d+)\s*(?:und|unid|unidades|u)?\b", texto)
        if m_u:
            return int(m_u.group(1))
        if m_und:
            return int(m_und.group(1))
        if m_g:
            # Ej: "Arepa 450 gr" -> ~5 unidades
            return ing["presentacion_default"]

    return ing["presentacion_default"]


def obtener_precio_vtex(tienda, base_url, ing):
    url = f"{base_url}/api/catalog_system/pub/products/search/{quote(ing['busqueda'])}?_from=0&_to=9"
    try:
        headers = {**HEADERS, "Referer": f"{base_url}/"}
        resp = requests.get(url, headers=headers, timeout=12)
        if resp.status_code not in (200, 206):
            return None

        productos = resp.json()
        if not isinstance(productos, list) or not productos:
            return None

        mejor = None
        excluidos = [p.lower() for p in ing.get("excluir", [])]

        for prod in productos:
            nombre = prod.get("productName", "")
            nombre_low = nombre.lower()
            if any(bad in nombre_low for bad in excluidos):
                continue

            items = prod.get("items") or []
            if not items:
                continue
            sellers = items[0].get("sellers") or []
            if not sellers:
                continue
            oferta = sellers[0].get("commertialOffer") or {}
            precio = oferta.get("Price") or 0
            precio_lista = oferta.get("ListPrice") or precio
            disponible = oferta.get("IsAvailable", False)

            if precio > 0 and disponible:
                presentacion = extraer_presentacion(nombre, ing)
                if presentacion <= 0:
                    presentacion = ing["presentacion_default"]
                precio_por_unidad = round(precio / presentacion, 4)

                if mejor is None or precio_por_unidad < mejor["precio_por_unidad"]:
                    mejor = {
                        "presentacion": presentacion,
                        "precio_regular": int(round(precio_lista)),
                        "precio_oferta": int(round(precio)) if precio < precio_lista else None,
                        "precio_actual": int(round(precio)),
                        "precio_por_unidad": precio_por_unidad,
                        "marca": prod.get("brand", ""),
                        "producto": nombre,
                    }
        return mejor
    except Exception:
        return None


def main():
    previos = cargar_datos_previos()
    mapa_previos = {item["id"]: item for item in previos.get("ingredientes", [])}

   resultado = {
        "ultima_actualizacion": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "moneda": "COP",
        "tiendas": ["carulla", "jumbo", "olimpica", "makro"],
        "ingredientes": [],
    }

    total = len(INGREDIENTES)
    for idx, ing in enumerate(INGREDIENTES, 1):
        print(f"[{idx}/{total}] {ing['nombre']}...")
        prev_precios = mapa_previos.get(ing["id"], {}).get("precios", {})
        precios_ing = {}

        for tienda, base_url in TIENDAS_VTEX.items():
            dato = obtener_precio_vtex(tienda, base_url, ing)
            if dato:
                precios_ing[tienda] = {
                    "presentacion": dato["presentacion"],
                    "precio_regular": dato["precio_regular"],
                    "precio_oferta": dato["precio_oferta"],
                    "precio_por_unidad": dato["precio_por_unidad"],
                    "marca": dato["marca"],
                    "producto": dato["producto"],
                }
                print(
                    f"  ✓ {tienda}: ${dato['precio_actual']:,} "
                    f"({dato['presentacion']} {ing['unidad_base']} | ${dato['precio_por_unidad']:.2f}/{ing['unidad_base']}) "
                    f"- {dato['producto'][:35]}"
                )
            elif tienda in prev_precios:
                precios_ing[tienda] = prev_precios[tienda]
                print(f"  ~ {tienda}: usando precio anterior")
            else:
                print(f"  ✗ {tienda}: sin datos")
            time.sleep(0.4)

        resultado["ingredientes"].append({
            "id": ing["id"],
            "nombre": ing["nombre"],
            "categoria": ing["categoria"],
            "unidad_base": ing["unidad_base"],
            "precios": precios_ing,
        })

    with open(ARCHIVO_SALIDA, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    print(f"\nListo. {total} ingredientes guardados en {ARCHIVO_SALIDA}")


if __name__ == "__main__":
    main()