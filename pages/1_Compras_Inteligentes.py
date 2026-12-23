import streamlit as st
import pandas as pd
import numpy as np
import gspread
from gspread.auth import DEFAULT_SCOPES
from google.oauth2.service_account import Credentials
from datetime import datetime, timedelta

st.set_page_config(page_title="Compras Inteligentes - MAGAR", page_icon="🧠", layout="wide")

@st.cache_resource
def conectar_sheets():
    scopes = DEFAULT_SCOPES
    try:
        creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    except Exception:
        creds = Credentials.from_service_account_file("llave_google.json", scopes=scopes)
    cliente = gspread.authorize(creds)
    return cliente.open("INVENTARIO_ACEITES")

st.title("🧠 Pronóstico y Compras Inteligentes")
st.caption("Calculado automáticamente con el ritmo real de tus ventas en Mercado Libre")

try:
    libro = conectar_sheets()
    df_cat = pd.DataFrame(libro.worksheet("CATALOGO").get_all_records())
    df_ent = pd.DataFrame(libro.worksheet("ENTRADAS").get_all_records())
    df_sal = pd.DataFrame(libro.worksheet("SALIDAS").get_all_records())
except Exception as e:
    st.error(f"Error al conectar con Google Sheets: {e}")
    st.stop()

df_cat.columns = [c.strip().replace(" ", "_") for c in df_cat.columns]

# Controles interactivos para el usuario
col_cfg1, col_cfg2, col_cfg3 = st.columns(3)
with col_cfg1:
    dias_analisis = st.selectbox("📅 Analizar ritmo de venta de los últimos:", [7, 15, 30], index=1, format_func=lambda x: f"{x} días")
with col_cfg2:
    dias_cobertura = st.selectbox("🎯 Proyectar compra para cubrir:", [7, 15, 30], index=0, format_func=lambda x: f"{x} días ({'1 Semana' if x==7 else '1 Quincena' if x==15 else '1 Mes'})")
with col_cfg3:
    solo_pedir = st.checkbox("Mostrar solo productos que urge pedir", value=False)

# Calcular Existencia Real actual
suma_ent = df_ent.groupby("SKU")["CANTIDAD"].sum().reset_index().rename(columns={"CANTIDAD": "ENTRADAS"}) if not df_ent.empty and "SKU" in df_ent.columns else pd.DataFrame(columns=["SKU", "ENTRADAS"])
suma_sal = df_sal.groupby("SKU")["CANTIDAD"].sum().reset_index().rename(columns={"CANTIDAD": "SALIDAS_TOTAL"}) if not df_sal.empty and "SKU" in df_sal.columns else pd.DataFrame(columns=["SKU", "SALIDAS_TOTAL"])

df = df_cat.merge(suma_ent, on="SKU", how="left").merge(suma_sal, on="SKU", how="left")
df["ENTRADAS"] = df["ENTRADAS"].fillna(0).astype(int)
df["SALIDAS_TOTAL"] = df["SALIDAS_TOTAL"].fillna(0).astype(int)
df["EXISTENCIA_REAL"] = df["EXISTENCIA_INICIAL"].astype(int) + df["ENTRADAS"] - df["SALIDAS_TOTAL"]

# Calcular velocidad de venta en el periodo elegido
if not df_sal.empty and "FECHA" in df_sal.columns:
    df_sal["FECHA_DT"] = pd.to_datetime(df_sal["FECHA"], errors="coerce")
    hoy = datetime.now()
    fecha_inicio = hoy - timedelta(days=dias_analisis)
    
    # Días reales desde el primer registro para no castigar el promedio los primeros días
    primer_registro = df_sal["FECHA_DT"].min()
    dias_reales = max(1, min(dias_analisis, (hoy - primer_registro).days + 1)) if pd.notnull(primer_registro) else 1
    
    sal_recientes = df_sal[df_sal["FECHA_DT"] >= fecha_inicio]
    ritmo = sal_recientes.groupby("SKU")["CANTIDAD"].sum().reset_index().rename(columns={"CANTIDAD": "VENDIDO_PERIODO"})
    df = df.merge(ritmo, on="SKU", how="left")
    df["VENDIDO_PERIODO"] = df["VENDIDO_PERIODO"].fillna(0)
    df["VENTA_DIARIA"] = (df["VENDIDO_PERIODO"] / dias_reales).round(2)
else:
    df["VENDIDO_PERIODO"] = 0
    df["VENTA_DIARIA"] = 0.0

# Días de vida del stock y sugerencia de compra
df["DIAS_STOCK"] = np.where(df["VENTA_DIARIA"] > 0, (df["EXISTENCIA_REAL"] / df["VENTA_DIARIA"]).round(1), 999.0)
df["SUGERIDO_PEDIR"] = np.ceil((df["VENTA_DIARIA"] * dias_cobertura) - df["EXISTENCIA_REAL"]).astype(int)
# Si no ha tenido ventas recientes pero está abajo de su STOCK_MINIMO manual, sugiere completar al mínimo
df["SUGERIDO_PEDIR"] = np.where(
    (df["SUGERIDO_PEDIR"] <= 0) & (df["EXISTENCIA_REAL"] <= df["STOCK_MINIMO"].astype(int)),
    df["STOCK_MINIMO"].astype(int) - df["EXISTENCIA_REAL"] + 2,
    df["SUGERIDO_PEDIR"]
)
df["SUGERIDO_PEDIR"] = df["SUGERIDO_PEDIR"].clip(lower=0)

def clasificar(row):
    if row["EXISTENCIA_REAL"] <= row["STOCK_MINIMO"] or row["DIAS_STOCK"] <= 4:
        return "🔴 URGENTE"
    elif row["DIAS_STOCK"] <= 10:
        return "🟡 PRONTO"
    return "🟢 OK"

df["ESTADO"] = df.apply(clasificar, axis=1)
df["DIAS_VIDA_TEXTO"] = df["DIAS_STOCK"].apply(lambda d: "Sin movimiento" if d >= 999 else f"{d} días")

# Métricas superiores
m1, m2, m3 = st.columns(3)
m1.metric("Productos a Pedir", len(df[df["SUGERIDO_PEDIR"] > 0]))
m2.metric("Total Unidades Sugeridas", int(df["SUGERIDO_PEDIR"].sum()))
m3.metric("Alertas Críticas (<= 4 días)", len(df[df["ESTADO"] == "🔴 URGENTE"]))

df_vista = df[df["SUGERIDO_PEDIR"] > 0] if solo_pedir else df
df_vista = df_vista.sort_values(by=["SUGERIDO_PEDIR", "VENTA_DIARIA"], ascending=[False, False])

st.dataframe(
    df_vista[["ESTADO", "SKU", "DESCRIPCION", "EXISTENCIA_REAL", "VENTA_DIARIA", "DIAS_VIDA_TEXTO", "SUGERIDO_PEDIR"]],
    use_container_width=True,
    hide_index=True
)
