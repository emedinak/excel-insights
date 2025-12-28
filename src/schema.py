import re
from rapidfuzz import process, fuzz

REQUIRED_FIELDS = ["date", "product", "quantity", "unit_price"]
OPTIONAL_FIELDS = ["seller", "channel", "discount_pct", "unit_cost"]

SYNONYMS = {
    "date": ["date", "fecha", "fecha_venta", "fechaventa", "dia", "day", "sale_date"],
    "product": ["product", "producto", "item", "articulo", "sku", "nombre_producto"],
    "quantity": ["quantity", "qty", "cantidad", "unidades", "units"],
    "unit_price": ["unit_price", "price", "precio", "precio_unitario", "pvp", "importe_unit"],
    "seller": ["seller", "vendedor", "salesperson", "asesor", "employee"],
    "channel": ["channel", "canal", "origen", "source", "plataforma"],
    "discount_pct": ["discount", "descuento", "discount_pct", "discount_percent", "promo"],
    "unit_cost": ["unit_cost", "cost", "costo", "costo_unitario", "cost_price"],
}

def normalize_col(col: str) -> str:
    col = col.strip().lower()
    col = re.sub(r"\s+", "_", col)
    col = re.sub(r"[^a-z0-9_]", "", col)
    return col

def auto_map_columns(df_columns):
    normalized = {c: normalize_col(c) for c in df_columns}
    norm_list = list(normalized.values())

    mapping = {}

    # Direct synonym matches
    for field, syns in SYNONYMS.items():
        for original, normed in normalized.items():
            if normed in syns:
                mapping[field] = original
                break

    # Fuzzy matching for missing fields
    for field in REQUIRED_FIELDS + OPTIONAL_FIELDS:
        if field in mapping:
            continue

        choices = SYNONYMS.get(field, []) + [field]
        best = None
        best_score = -1

        for original, normed in normalized.items():
            match, score, _ = process.extractOne(
                normed, choices, scorer=fuzz.token_sort_ratio
            )
            if score > best_score:
                best_score = score
                best = original

        # Only accept if score is good enough
        if best_score >= 80:
            mapping[field] = best

    return mapping
