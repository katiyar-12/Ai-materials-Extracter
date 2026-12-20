import pandas as pd
import streamlit as st

# Importing main compiles the LangGraph pipeline and loads the .env file
from main import run_file

st.set_page_config(page_title="Materials Finder", page_icon="🧪", layout="wide")

st.title("🧪 Materials Finder")
st.caption("Describe the material you need in plain English. The pipeline will extract "
           "the requirements and rank matching materials from Materials Project.")


# ---------- helpers ----------
def find_materials(state: dict):
    """Pull the final list of material dicts out of the graph state.

    Checks common key names first, then falls back to any list of dicts
    that looks like material records. Adjust the keys below if your
    StatePipeline uses a different name for the ranked output.
    """
    for key in ("top_materials", "top_results", "ranked_materials", "materials", "results"):
        value = state.get(key)
        if isinstance(value, list) and value and isinstance(value[0], dict):
            return value

    for value in state.values():
        if isinstance(value, list) and value and isinstance(value[0], dict) \
                and "material_id" in value[0]:
            return value
    return []


def to_dataframe(materials: list) -> pd.DataFrame:
    df = pd.DataFrame(materials)
    rename = {
        "material_id": "Material ID",
        "formula": "Formula",
        "band_gap": "Band Gap (eV)",
        "density": "Density (g/cm³)",
        "formation_energy_per_atom": "Formation Energy (eV/atom)",
        "volume": "Volume (Å³)",
    }
    df = df.rename(columns=rename)
    ordered = [c for c in rename.values() if c in df.columns]
    others = [c for c in df.columns if c not in ordered]
    df = df[ordered + others]
    df.insert(0, "Rank", range(1, len(df) + 1))
    return df


# ---------- sidebar ----------
with st.sidebar:
    st.header("Examples")
    examples = [
        "A stable semiconductor with a band gap between 1 and 2 eV",
        "Lightweight material with low density and negative formation energy",
        "Wide band gap insulator for high-voltage applications",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True):
            st.session_state["query"] = ex

# ---------- main input ----------
query = st.text_area(
    "What are you looking for?",
    key="query",
    height=120,
    placeholder="e.g. A stable semiconductor with a band gap between 1 and 2 eV",
)

if st.button("Search", type="primary"):
    if not query.strip():
        st.warning("Please enter a query first.")
    else:
        with st.spinner("Running pipeline..."):
            try:
                state = run_file(query.strip())
                st.session_state["state"] = state
            except Exception as e:
                st.session_state.pop("state", None)
                st.error(f"Pipeline failed: {e}")

# ---------- results ----------
state = st.session_state.get("state")
if state:
    materials = find_materials(state)

    if materials:
        df = to_dataframe(materials)
        st.subheader(f"Top Materials Found ({len(df)})")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.download_button(
            "Download as CSV",
            df.to_csv(index=False).encode("utf-8"),
            file_name="top_materials.csv",
            mime="text/csv",
        )
    else:
        st.info("No materials matched your query. Try loosening the constraints.")

    with st.expander("Pipeline details (extracted requirements & raw state)"):
        debug = {
            k: (v if not isinstance(v, list) else f"{len(v)} items")
            for k, v in state.items()
            if k != "raw_input"
        }
        st.json(debug, expanded=False)