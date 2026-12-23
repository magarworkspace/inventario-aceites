import streamlit as st
import pandas as pd
import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime
import re
import unicodedata
from pypdf import PdfReader

st.set_page_config(page_title="Inventario Aceites MAGAR", page_icon="🛢️", layout="wide")

@st.cache_resource
def conectar_sheets():
    from gspread.auth import DEFAULT_SCOPES
    scopes = DEFAULT_SCOPES
    try:
        creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    except Exception:
        creds = Credentials.from_service_account_file("llave_google.json", scopes=scopes)
    cliente = gspread.authorize(creds)
    return cliente.open("INVENTARIO_ACEITES")

def cargar_datos():
    libro = conectar_sheets()
    df_cat = pd.DataFrame(libro.worksheet("CATALOGO").get_all_records())
    df_ent = pd.DataFrame(libro.worksheet("ENTRADAS").get_all_records())
    df_sal = pd.DataFrame(libro.worksheet("SALIDAS").get_all_records())
    return libro, df_cat, df_ent, df_sal

def normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("utf-8")
    return texto.lower().strip()

def detectar_aceite_en_cadena(cadena, es_vw_25, cantidad):
    c = normalizar_texto(cadena)
    res = []

    v_530 = any(x in c for x in ["5w30", "5w-30", "5w/30", "5-30"])
    v_2050 = any(x in c for x in ["20w50", "20w-50", "20w/50", "20-50"])
    v_1540 = any(x in c for x in ["15w40", "15w-40", "15w/40", "15-40"])
    v_540 = any(x in c for x in ["5w40", "5w-40", "5w/40", "5-40"])
    v_2560 = any(x in c for x in ["25w60", "25w-60", "25w/60", "25-60"])

    m_mobil = any(x in c for x in ["mobil", "mbil"]) or bool(re.search(r"\bmob\b", c))
    m_hella = any(x in c for x in ["hella", "hlla", "hela"])
    m_motorcraft = any(x in c for x in ["motorcraft", "mtc"])
    m_acdelco = any(x in c for x in ["acdelco", "ac delco", "ac-delc"])
    m_mopar = "mopar" in c
    m_roshfrans = any(x in c for x in ["roshfrans", "rosfrans", "rosh", "roshpack"])
    m_total = "total" in c or "tot9000" in c or "tot5000" in c

    if v_540:
        res.append(("ORI540", cantidad))
        if es_vw_25: res.append(("ORI540-1", cantidad))
        return res

    if m_mobil:
        if v_530:
            res.append(("MOB530", cantidad))
            if es_vw_25: res.append(("MOB530-1", cantidad))
        elif v_2050:
            res.append(("MOB2050", cantidad))
        elif v_1540:
            res.append(("MOB1540", cantidad))
    elif m_hella:
        if v_530:
            res.append(("HEL530", cantidad))
            if es_vw_25: res.append(("HEL530-1", cantidad))
        elif v_2050:
            res.append(("HEL2050", cantidad))
        elif "anticongelante" in c or "33%" in c:
            res.append(("HEL33", cantidad))
    elif m_motorcraft:
        if v_530: res.append(("MOT530", cantidad))
        elif v_2050: res.append(("MOT2050", cantidad))
    elif m_acdelco:
        if v_530:
            if any(x in c for x in ["4l", "4 l", "4 litros", "3.78", "530-4"]):
                res.append(("ACD530-4", cantidad))
            else:
                res.append(("ACD530", cantidad))
                if es_vw_25: res.append(("ACD530-1", cantidad))
        elif v_2050:
            res.append(("ACD2050", cantidad))
    elif m_mopar and v_2050:
        res.append(("MOP2050", cantidad))
    elif "liqui moly" in c or "liquimoly" in c or "mol530" in c:
        if v_530 or "mol530" in c: res.append(("MOL530", cantidad))
    elif "castrol" in c or "cas2560" in c:
        if v_2560 or "cas2560" in c: res.append(("CAS2560", cantidad))
    elif m_roshfrans:
        if "anticongelante" in c or "5050" in c: res.append(("ROSH5050", cantidad))
        else: res.append(("ROS2050", cantidad))
    elif m_total:
        if "9000" in c: res.append(("TOT9000530", cantidad))
        elif v_530: res.append(("TOT5000530", cantidad))
    elif "elf" in c and v_2050:
        res.append(("ELF2050", cantidad))
    elif "quaker" in c:
        res.append(("QUAK33", cantidad))
import streamlit as st
import pandas as pd
import gspread
from gspread.auth import DEFAULT_SCOPES
from google.oauth2.service_account import Credentials
from datetime import datetime
import re
import unicodedata
from pypdf import PdfReader

st.set_page_config(page_title="Inventario Aceites MAGAR", page_icon="🛢️", layout="wide")

@st.cache_resource
def conectar_sheets():
    scopes = DEFAULT_SCOPES
    try:
        creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    except Exception:
        creds = Credentials.from_service_account_file("llave_google.json", scopes=scopes)
    cliente = gspread.authorize(creds)
    return cliente.open("INVENTARIO_ACEITES")

def cargar_datos():
    libro = conectar_sheets()
    df_cat = pd.DataFrame(libro.worksheet("CATALOGO").get_all_records())
    df_ent = pd.DataFrame(libro.worksheet("ENTRADAS").get_all_records())
    df_sal = pd.DataFrame(libro.worksheet("SALIDAS").get_all_records())
    return libro, df_cat, df_ent, df_sal

def normalizar_texto(texto):
    texto = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("utf-8")
    return texto.lower().strip()

def detectar_aceite_en_cadena(cadena, es_vw_25, cantidad):
    c = normalizar_texto(cadena)
    res = []

    v_530 = any(x in c for x in ["5w30", "5w-30", "5w/30", "5-30"])
    v_2050 = any(x in c for x in ["20w50", "20w-50", "20w/50", "20-50"])
    v_1540 = any(x in c for x in ["15w40", "15w-40", "15w/40", "15-40"])
    v_540 = any(x in c for x in ["5w40", "5w-40", "5w/40", "5-40"])
    v_2560 = any(x in c for x in ["25w60", "25w-60", "25w/60", "25-60"])

    m_mobil = any(x in c for x in ["mobil", "mbil"]) or bool(re.search(r"\bmob\b", c))
    m_hella = any(x in c for x in ["hella", "hlla", "hela"])
    m_motorcraft = any(x in c for x in ["motorcraft", "mtc"])
    m_acdelco = any(x in c for x in ["acdelco", "ac delco", "ac-delc", "acdlco", "acdlc"])
    m_mopar = "mopar" in c
    m_roshfrans = any(x in c for x in ["roshfrans", "rosfrans", "rosh", "roshpack"])
    m_total = "total" in c or "tot9000" in c or "tot5000" in c

    # Autos GM que llevan ACDelco 5W-30 por defecto si no dicen otra marca
    es_gm_530 = any(x in c for x in ["sonic", "cruze", "aveo", "tornado van", "spark", "g3", "trax", "onix"])

    if v_540:
        res.append(("ORI540", cantidad))
        if es_vw_25: res.append(("ORI540-1", cantidad))
        return res

    if m_mobil:
        if v_530:
            res.append(("MOB530", cantidad))
            if es_vw_25: res.append(("MOB530-1", cantidad))
        elif v_2050:
            res.append(("MOB2050", cantidad))
        elif v_1540:
            res.append(("MOB1540", cantidad))
    elif m_hella:
        if v_530:
            res.append(("HEL530", cantidad))
            if es_vw_25: res.append(("HEL530-1", cantidad))
        elif v_2050:
            res.append(("HEL2050", cantidad))
        elif "anticongelante" in c or "33%" in c:
            res.append(("HEL33", cantidad))
    elif m_motorcraft:
        if v_530: res.append(("MOT530", cantidad))
        elif v_2050: res.append(("MOT2050", cantidad))
    elif m_acdelco or (es_gm_530 and (v_530 or "dexos" in c or "sintetico" in c or "sintetic" in c or "spark ng" in c)):
        # Candado: Si solo dice "acdelco" sin mencionar aceite, viscosidad ni afinación (ej. balatas), no es aceite
        tiene_pista_aceite = any(x in c for x in ["aceite", "afinacion", "5w", "20w", "dexos", "sintetic", "3.75", "3.78", "5lts", "5 lts", "spark ng"])
        if not tiene_pista_aceite:
            return []
        if v_2050:
            res.append(("ACD2050", cantidad))
        else:
            if any(x in c for x in ["sonic", "cruze", "5lts", "5 lts", "4+1", "3.78+1", "3.75+1"]):
                res.append(("ACD530-4", cantidad))
                res.append(("ACD530-1", cantidad))
            elif any(x in c for x in ["4l", "4 l", "4 litros", "3.78", "3.75", "530-4", "aveo ng", "spark ng"]):
                res.append(("ACD530-4", cantidad))
            else:
                res.append(("ACD530", cantidad))
                if es_vw_25: res.append(("ACD530-1", cantidad))
    elif m_mopar and v_2050:
        res.append(("MOP2050", cantidad))
    elif "liqui moly" in c or "liquimoly" in c or "mol530" in c:
        if v_530 or "mol530" in c: res.append(("MOL530", cantidad))
    elif "castrol" in c or "cas2560" in c:
        if v_2560 or "cas2560" in c: res.append(("CAS2560", cantidad))
    elif m_roshfrans:
        if "anticongelante" in c or "5050" in c: res.append(("ROSH5050", cantidad))
        else: res.append(("ROS2050", cantidad))
    elif m_total:
        if "9000" in c: res.append(("TOT9000530", cantidad))
        elif v_530: res.append(("TOT5000530", cantidad))
    elif "elf" in c and v_2050:
        res.append(("ELF2050", cantidad))
    elif "quaker" in c:
        res.append(("QUAK33", cantidad))
    elif "refrigerante" in c or bool(re.search(r"\btf\b", c)):
        res.append(("TF", cantidad))

    return res

def analizar_producto(titulo, sku_ml, cantidad):
    t = normalizar_texto(titulo)
    s = normalizar_texto(sku_ml)

    # 1. Lista negra: Refacciones sueltas que NUNCA llevan aceite (aunque sean ACDelco, Hella, Motorcraft, etc.)
    no_son_aceite = [
        "balata", "bujia", "cable", "bobina", "bomba", "rotula", "bieleta",
        "terminal", "amortiguador", "horquilla", "maza", "balero", "termostato",
        "deposito", "sensor", "valvula", "banda", "distribucion", "junta", "soporte", "manguera"
    ]
    if any(palabra in t for palabra in no_son_aceite) and "afinacion" not in t and "cambio de aceite" not in t:
        return []

    # 2. Filtro de kits de "solo 3 filtros" sin aceite
    es_solo_filtros = ("3 filtros" in t or "3filtros" in t or "3fil" in s) and not any(
        x in t for x in ["aceite", "5w", "20w", "15w", "mobil", "mob", "hella", "hlla", "motorcraft", "mopar", "acdelco", "acdlco"]
    )
    if es_solo_filtros:
        return []

    palabras_generales = [
        "aceite", "afinacion", "anticongelante", "refrigerante",
        "5w", "20w", "15w", "25w", "mobil", "mob", "mbil", "hella", "hlla",
        "motorcraft", "acdelco", "acdlco", "mopar", "liqui moly", "castrol",
        "roshfrans", "total", "elf", "quaker"
    ]
    if not any(p in t for p in palabras_generales) and not any(p in s for p in palabras_generales):
        return []

    es_vw_25 = ("2.5" in t or "6lt" in t or "6tl" in t or "6l" in s) and any(
        x in t for x in ["vw", "volkswagen", "jetta", "bora", "passat", "beetle", "bettle", "golf"]
    )

    resultados = detectar_aceite_en_cadena(titulo, es_vw_25, cantidad)
    if not resultados:
        resultados = detectar_aceite_en_cadena(f"{titulo} {sku_ml}", es_vw_25, cantidad)

    return resultados

def analizar_producto(titulo, sku_ml, cantidad):
    t = normalizar_texto(titulo)
    s = normalizar_texto(sku_ml)

    es_solo_filtros = ("3 filtros" in t or "3filtros" in t or "3fil" in s) and not any(
        x in t for x in ["aceite", "5w", "20w", "15w", "mobil", "mob", "hella", "hlla", "motorcraft", "mopar", "acdelco", "acdlco"]
    )
    if es_solo_filtros:
        return []

    palabras_generales = [
        "aceite", "afinacion", "anticongelante", "refrigerante",
        "5w", "20w", "15w", "25w", "mobil", "mob", "mbil", "hella", "hlla",
        "motorcraft", "acdelco", "acdlco", "mopar", "liqui moly", "castrol",
        "roshfrans", "total", "elf", "quaker"
    ]
    if not any(p in t for p in palabras_generales) and not any(p in s for p in palabras_generales):
        return []

    es_vw_25 = ("2.5" in t or "6lt" in t or "6tl" in t or "6l" in s) and any(
        x in t for x in ["vw", "volkswagen", "jetta", "bora", "passat", "beetle", "bettle", "golf"]
    )

    resultados = detectar_aceite_en_cadena(titulo, es_vw_25, cantidad)
    if not resultados:
        resultados = detectar_aceite_en_cadena(f"{titulo} {sku_ml}", es_vw_25, cantidad)

    return resultados

def leer_pdf_ml(archivo_subido):
    reader = PdfReader(archivo_subido)
    salidas_detectadas = []

    for num_pag, page in enumerate(reader.pages):
        texto = page.extract_text()
        if "Despacha tus productos cuanto antes" not in texto:
            continue

        lineas = [l.strip() for l in texto.split("\n") if l.strip()]
        pedidos = []
        envio_actual = "SIN_ENVIO"
        sku_actual = "SIN SKU"

        for linea in lineas:
            if linea.startswith("Envio:") or linea.startswith("Envío:"):
                envio_actual = linea.split(":", 1)[1].strip()
            elif linea.startswith("SKU:"):
                sku_actual = linea.replace("SKU:", "").strip()
            elif linea.startswith("Cantidad:"):
                match = re.search(r"Cantidad:\s*(\d+)", linea)
                if match:
                    pedidos.append({
                        "envio": envio_actual,
                        "sku": sku_actual,
                        "cantidad": int(match.group(1))
                    })
                    envio_actual = "SIN_ENVIO"
                    sku_actual = "SIN SKU"

        idx_despacha = next((i for i, l in enumerate(lineas) if "Despacha tus productos cuanto antes" in l), -1)
        titulos = []
        if idx_despacha != -1:
            for l in lineas[idx_despacha + 1:]:
                if not l.startswith("Color:") and l.lower() not in ["mercado", "libre"]:
                    titulos.append(l)

        for idx, titulo in enumerate(titulos):
            if idx < len(pedidos):
                cant = pedidos[idx]["cantidad"]
                sku_ml = pedidos[idx]["sku"]
                envio_id = pedidos[idx]["envio"]
                productos = analizar_producto(titulo, sku_ml, cant)
                for sku_real, cant_real in productos:
                    salidas_detectadas.append({
                        "ENVIO_ID": envio_id,
                        "SKU": sku_real,
                        "CANTIDAD": cant_real,
                        "TITULO_ML": titulo,
                        "SKU_ML": sku_ml
                    })
    return salidas_detectadas

st.title("🛢️ Control de Inventario Real - Aceites y Anticongelantes")

try:
    libro, df_cat, df_ent, df_sal = cargar_datos()
except Exception as e:
    st.error(f"Error al conectar con Google Sheets: {e}")
    st.stop()

df_cat.columns = [c.strip().replace(" ", "_") for c in df_cat.columns]

suma_ent = df_ent.groupby("SKU")["CANTIDAD"].sum().reset_index().rename(columns={"CANTIDAD": "ENTRADAS"}) if not df_ent.empty and "SKU" in df_ent.columns else pd.DataFrame(columns=["SKU", "ENTRADAS"])
suma_sal = df_sal.groupby("SKU")["CANTIDAD"].sum().reset_index().rename(columns={"CANTIDAD": "SALIDAS"}) if not df_sal.empty and "SKU" in df_sal.columns else pd.DataFrame(columns=["SKU", "SALIDAS"])

inv = df_cat.merge(suma_ent, on="SKU", how="left").merge(suma_sal, on="SKU", how="left")
inv["ENTRADAS"] = inv["ENTRADAS"].fillna(0).astype(int)
inv["SALIDAS"] = inv["SALIDAS"].fillna(0).astype(int)
inv["EXISTENCIA_INICIAL"] = inv["EXISTENCIA_INICIAL"].astype(int)
inv["STOCK_MINIMO"] = inv["STOCK_MINIMO"].astype(int)
inv["EXISTENCIA_REAL"] = inv["EXISTENCIA_INICIAL"] + inv["ENTRADAS"] - inv["SALIDAS"]
inv["ESTADO"] = inv.apply(lambda x: "🔴 PEDIR URGENTE" if x["EXISTENCIA_REAL"] <= x["STOCK_MINIMO"] else "🟢 OK", axis=1)

tab1, tab2, tab3, tab4 = st.tabs(["📊 Inventario", "📄 Subir PDF ML", "📥 Registrar Entradas", "📜 Historial"])

with tab1:
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Productos", len(inv))
    c2.metric("Unidades en Almacén", int(inv["EXISTENCIA_REAL"].sum()))
    c3.metric("Alertas Stock Bajo", len(inv[inv["EXISTENCIA_REAL"] <= inv["STOCK_MINIMO"]]))
    busqueda = st.text_input("🔍 Buscar por SKU o Descripción:", "")
    df_mostrar = inv[inv["SKU"].str.contains(busqueda, case=False, na=False) | inv["DESCRIPCION"].str.contains(busqueda, case=False, na=False)] if busqueda else inv
    st.dataframe(df_mostrar[["ESTADO", "SKU", "DESCRIPCION", "EXISTENCIA_INICIAL", "ENTRADAS", "SALIDAS", "EXISTENCIA_REAL", "STOCK_MINIMO"]], use_container_width=True, hide_index=True)

with tab2:
    archivo_pdf = st.file_uploader("Sube el PDF de Mercado Libre", type=["pdf"])
    if archivo_pdf is not None:
        nombre_pdf = archivo_pdf.name
        detectados = leer_pdf_ml(archivo_pdf)

        # Filtramos los envíos que ya existen en Google Sheets
        envios_guardados = set()
        if not df_sal.empty and "ENVIO_ID" in df_sal.columns:
            envios_guardados = set(df_sal["ENVIO_ID"].astype(str).str.strip())

        nuevos = [d for d in detectados if str(d["ENVIO_ID"]).strip() not in envios_guardados]
        repetidos_count = len(detectados) - len(nuevos)

        if repetidos_count > 0:
            st.warning(f"🛡️ Candado activo: Se ignoraron **{repetidos_count}** movimientos porque su número de Envío ya estaba registrado.")

        if not nuevos:
            st.info("No hay envíos nuevos con aceite o anticongelante para descontar en este PDF.")
        else:
            df_det = pd.DataFrame(nuevos)
            st.dataframe(df_det.groupby("SKU")["CANTIDAD"].sum().reset_index(), hide_index=True)
            with st.expander("Ver detalle pedido por pedido"):
                st.dataframe(df_det, use_container_width=True, hide_index=True)
            if st.button("✅ Confirmar y Descontar del Inventario", type="primary"):
                fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M")
                filas = [[fecha_hoy, nombre_pdf, i["SKU"], int(i["CANTIDAD"]), i["TITULO_ML"], str(i["ENVIO_ID"])] for i in nuevos]
                libro.worksheet("SALIDAS").append_rows(filas)
                st.success(f"¡Listo! Se descontaron {len(filas)} movimientos nuevos.")
                st.rerun()

with tab3:
    with st.form("form_entrada", clear_on_submit=True):
        opciones = [f"{r['SKU']} - {r['DESCRIPCION']}" for _, r in df_cat.iterrows()]
        sel = st.selectbox("Producto:", opciones)
        cant = st.number_input("Cantidad que entra:", min_value=1, step=1, value=1)
        tipo = st.selectbox("Tipo:", ["Compra Proveedor", "Devolución Cliente", "Ajuste Inventario"])
        nota = st.text_input("Nota o Factura (Opcional):")
        if st.form_submit_button("💾 Guardar Entrada"):
            sku_el = sel.split(" - ")[0]
            libro.worksheet("ENTRADAS").append_row([datetime.now().strftime("%Y-%m-%d %H:%M"), sku_el, int(cant), tipo, nota])
            st.success(f"✅ Se sumaron +{cant} a {sku_el}.")
            st.rerun()

with tab4:
    col_a, col_b = st.columns(2)
    with col_a:
        st.write("### 📥 Entradas")
        st.dataframe(df_ent.tail(30), use_container_width=True, hide_index=True)
    with col_b:
        st.write("### 📤 Salidas")
        st.dataframe(df_sal.tail(30), use_container_width=True, hide_index=True)
