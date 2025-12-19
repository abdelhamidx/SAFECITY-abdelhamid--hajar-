import glob
import pandas as pd
import geopandas as gpd
import streamlit as st

from utils.charts import (
    fig_map_taux,
    fig_line_faits_over_time,
    fig_france_faits_over_time,
    fig_bar_top_taux,
    fig_bar_top_faits,
)
from utils.llm import llm_chat, default_models
from utils.report_pdf import build_pdf

st.set_page_config(page_title="SafeCity", layout="wide")
st.title("🏛️ SafeCity — Tableau de bord sécurité urbaine")

# -------------------------
# Load data
# -------------------------
enriched_files = sorted(glob.glob("data/processed/safecity_enriched_*.parquet"))
geo_files = sorted(glob.glob("data/processed/safecity_departements_geo_*.parquet"))

if not enriched_files or not geo_files:
    st.warning("Aucune donnée. Lance d’abord: python -m pipeline.run_pipeline")
    st.stop()

df = pd.read_parquet(enriched_files[-1])
gdf = gpd.read_parquet(geo_files[-1])

df["dep"] = df["dep"].astype(str).str.strip().str.upper()
gdf["code_insee"] = gdf["code_insee"].astype(str).str.strip().str.upper()

# Nom départements
if "nom_dep" in gdf.columns:
    name_map = dict(zip(gdf["code_insee"], gdf["nom_dep"]))
else:
    name_map = {d: d for d in df["dep"].unique()}

deps = sorted(df["dep"].unique())
inds = sorted(df["indicator"].astype(str).unique())
years = sorted(df["year"].unique())

# -------------------------
# Sidebar filters
# -------------------------
st.sidebar.header("Filtres")

ind_sel = st.sidebar.selectbox("Type d'infraction", inds, index=0)
year_sel = st.sidebar.selectbox("Année (carte + classements)", years, index=len(years) - 1)

# ✅ NEW: Département unique "détails" (comme année)
dep_labels_all = [f"{name_map.get(d, d)} ({d})" for d in deps]
label_to_code = {f"{name_map.get(d, d)} ({d})": d for d in deps}

default_focus = f"{name_map.get('75', '75')} (75)" if "75" in deps else dep_labels_all[0]
dep_focus_label = st.sidebar.selectbox("Département (détails)", dep_labels_all, index=dep_labels_all.index(default_focus))
dep_focus = label_to_code[dep_focus_label]

st.sidebar.divider()

# ✅ Multi-dep ONLY for the evolution graph
default_codes = ["75"] if "75" in deps else deps[:1]
default_labels = [f"{name_map.get(d, d)} ({d})" for d in default_codes]

dep_compare_labels = st.sidebar.multiselect(
    "Départements à comparer (graph évolution)",
    options=dep_labels_all,
    default=default_labels,
)
dep_compare = [label_to_code[x] for x in dep_compare_labels] if dep_compare_labels else []

st.sidebar.caption("💡 Carte = taux/1000 (comparaison). Courbe = faits (volume).")

# -------------------------
# Data filtered sets
# -------------------------
df_ind = df[df["indicator"].astype(str) == str(ind_sel)].copy()  # France entière pour cet indicateur
df_year = df_ind[df_ind["year"] == year_sel].copy()              # année sélectionnée (carte + classements)

df_focus_year = df_year[df_year["dep"] == dep_focus].copy()      # focus dep + année + indicateur
df_compare = df_ind[df_ind["dep"].isin(dep_compare)].copy()      # comparaison (courbe)

# -------------------------
# KPI (clean)
# -------------------------
st.subheader("📌 Focus département (détails)")

c1, c2, c3 = st.columns(3)

focus_faits = int(df_focus_year["count"].sum()) if len(df_focus_year) else 0
focus_taux = float(df_focus_year["rate_per_1000"].mean()) if len(df_focus_year) else 0.0

c1.metric("Département", f"{name_map.get(dep_focus, dep_focus)} ({dep_focus})")
c2.metric("Faits (année sélectionnée)", f"{focus_faits:,}".replace(",", " "))
c3.metric("Taux / 1000 (année sélectionnée)", f"{focus_taux:.3f}")

st.divider()

# =========================
# 1) MAP (France)
# =========================
st.header("🗺️ Carte — taux / 1000 habitants (France)")
st.write("La couleur représente le **taux pour 1 000 habitants** (plus lisible que le volume pour comparer les territoires).")
st.plotly_chart(fig_map_taux(gdf, df_year), use_container_width=True)

# =========================
# 2) France evolution (static)
# =========================
st.header("🇫🇷 France entière — évolution annuelle (faits)")
st.write("Évolution du **volume total** de faits en France (tous départements) pour l’indicateur choisi.")
st.plotly_chart(fig_france_faits_over_time(df_ind), use_container_width=True)

# =========================
# 3) Evolution graph (compare deps)
# =========================
st.header("📈 Évolution annuelle — comparaison de départements (faits)")
st.write("La courbe compare le **nombre de faits** par année pour les départements sélectionnés dans le filtre.")
st.plotly_chart(fig_line_faits_over_time(df_compare, name_map=name_map), use_container_width=True)

# =========================
# 4) Rankings (2 charts)
# =========================
st.header("📊 Classements — année sélectionnée")
st.write("Deux lectures complémentaires : **Top par taux** (comparaison) et **Top par faits** (volume brut).")

left, right = st.columns(2)
with left:
    st.subheader("Top 15 — Taux / 1000 habitants")
    st.plotly_chart(fig_bar_top_taux(df_year, name_map=name_map, top_n=15), use_container_width=True)

with right:
    st.subheader("Top 15 — Faits (volume)")
    st.plotly_chart(fig_bar_top_faits(df_year, name_map=name_map, top_n=15), use_container_width=True)

st.divider()

# =========================
# 5) Chatbot then Report
# =========================
st.header("🤖 Assistant IA (Chatbot)")

fast, smart = default_models()
models = [m for m in [fast, smart] if m]
model = models[0] if models else None
if model:
    st.caption(f"Modèle utilisé : {model}")

# Calcul fiable (ex: meilleur progression) — optionnel, mais utile au chatbot
best_dep = None
best_val = None
if "rate_yoy_diff" in df_year.columns:
    dep_yoy = df_year.groupby("dep", as_index=False)["rate_yoy_diff"].mean().dropna()
    if len(dep_yoy):
        best = dep_yoy.sort_values("rate_yoy_diff", ascending=False).head(1)
        best_dep = best.iloc[0]["dep"]
        best_val = float(best.iloc[0]["rate_yoy_diff"])

context = f"""
SafeCity — Contexte de réponse
Indicateur : {ind_sel}
Année sélectionnée : {year_sel}
Département focus : {name_map.get(dep_focus, dep_focus)} ({dep_focus})
- Faits (année): {focus_faits}
- Taux/1000 (année): {focus_taux:.3f}

France entière:
- Faits total (année {year_sel}): {int(df_year["count"].sum()) if len(df_year) else 0}

Comparaison (courbe):
- Départements: {", ".join([f"{name_map.get(d,d)} ({d})" for d in dep_compare])}

Si disponible:
- Dép. le plus en hausse (YoY Δ taux/1000): {name_map.get(best_dep, best_dep)} ({best_dep}) = {best_val}
Règle: réponse claire, structurée, chiffres + unités.
""".strip()

q = st.text_input("Pose ta question (ex: quel département progresse le plus ? ou décris la tendance France)")
if st.button("Répondre") and q.strip():
    if model is None:
        st.error("Aucun modèle IA configuré. Vérifie ton .env (MODEL_FAST et GEMINI_API_KEY).")
    else:
        messages = [
            {"role": "system", "content": "Tu es un analyste sécurité urbaine. Réponse claire (5-8 lignes), chiffrée, avec unités."},
            {"role": "user", "content": context + "\n\nQuestion: " + q.strip()},
        ]
        ans = llm_chat(messages, model=model)
        st.success(ans)

# ---- Report AFTER chatbot ----
st.subheader("🧾 Rapport automatique — par Hajar Berouag")
st.write("Génère un mini-rapport actionnable : tendance France, focus département, et recommandations.")

if st.button("Générer le rapport"):
    if model is None:
        st.error("Aucun modèle IA configuré. Vérifie ton .env (MODEL_FAST et GEMINI_API_KEY).")
    else:
        messages = [
            {"role": "system", "content": "Rédige un rapport (10-12 lignes max) : 1) constat 2) tendance France 3) focus département 4) 3 recommandations."},
            {"role": "user", "content": context},
        ]
        report = llm_chat(messages, model=model)
        st.write(report)

        pdf_bytes = build_pdf(
            title=f"SafeCity — Rapport ({ind_sel}, {year_sel}) — Hajar Berouag",
            lines=[f"Rapport — par Hajar Berouag", "", context, "", report],
        )
        st.download_button(
            "📥 Télécharger le PDF",
            data=pdf_bytes,
            file_name="safecity_rapport_hajar_berouag.pdf",
            mime="application/pdf",
        )
