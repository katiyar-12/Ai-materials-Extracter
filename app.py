
import streamlit as st
import pandas as pd

from main import run_file


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Materials Finder",
    page_icon="🧪",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

.stApp {
    background-color: #101114;
}

.main-title {
    font-size: 43px;
    font-weight: 800;
    color: #F5F5F5;
}

.subtitle {
    color: #A5A5A5;
    font-size: 16px;
    margin-bottom: 30px;
}

.sidebar-title {
    font-size: 23px;
    font-weight: 700;
    margin-bottom: 15px;
}

.example {
    background-color: #24252A;
    border: 1px solid #3A3B40;
    padding: 14px;
    border-radius: 10px;
    margin-bottom: 12px;
    font-size: 14px;
    color: #E5E5E5;
}

.search-note {
    background-color: #202127;
    border: 1px solid #454650;
    padding: 16px;
    border-radius: 10px;
    margin-top: 20px;
    color: #D1D1D1;
}

div.stButton > button {
    background-color: #E34B5B;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 25px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #C93648;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ---------------- LEFT SIDEBAR ----------------

with st.sidebar:

    st.markdown(
        '<div class="sidebar-title">🧪 Query Examples</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "Describe the material type, property ranges, "
        "and number of results you need."
    )

    st.markdown("""
    <div class="example">
    <b>Example 1</b><br><br>
    Find the top 10 semiconductors with a band gap
    between 1.5 and 2.5 eV and density below 5 g/cm³.
    </div>

    <div class="example">
    <b>Example 2</b><br><br>
    Find 10 stable oxide materials with negative
    formation energy and energy above hull below
    0.05 eV/atom.
    </div>

    <div class="example">
    <b>Example 3</b><br><br>
    Find the top 10 lightweight materials with low
    density, negative formation energy, and suitable
    electronic properties for solar applications.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### 💡 Query Tips")

    st.markdown("""
    - Mention numerical property ranges.
    - Specify the material category.
    - Mention how many materials you need.
    """)

    st.markdown("---")

    st.caption("AI Materials Discovery Agent")


# ---------------- MAIN PAGE ----------------

st.markdown(
    '<div class="main-title">🧪 Materials Finder</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="subtitle">
    Describe the material you need in plain English.
    Our AI workflow extracts your requirements,
    searches Materials Project, and ranks matching materials.
    </div>
    """,
    unsafe_allow_html=True
)


# ---------------- QUERY INPUT ----------------

st.markdown("### What are you looking for?")

query = st.text_area(
    label="Research query",
    placeholder=(
        "Example: Find the top 10 semiconductor materials "
        "with band gap between 1.5 and 2.5 eV..."
    ),
    height=150,
    label_visibility="collapsed"
)


# ---------------- SEARCH TIME INFORMATION ----------------

st.markdown("""
<div class="search-note">
    ⏳ <b>Search may take approximately 2–4 minutes.</b>
    <br><br>
    The AI workflow searches a large database of materials
    (around 10,000 candidates) and identifies the 10 closest
    matches based on your research requirements.
</div>
""", unsafe_allow_html=True)


# ---------------- SEARCH FUNCTION ----------------

def get_materials(response):

    if not isinstance(response, dict):
        return []

    possible_keys = [
        "top_materials",
        "materials",
        "results",
        "ranked_materials"
    ]

    for key in possible_keys:

        value = response.get(key)

        if isinstance(value, list):
            return value

    return []


# ---------------- SEARCH BUTTON ----------------

st.markdown("")

if st.button("🔎 Search Materials"):

    if not query.strip():

        st.warning("Please enter your material requirements.")

    else:

        try:

            with st.spinner(
                "🔬 Searching thousands of materials and finding the closest matches... Please wait."
            ):

                response = run_file(query)

            materials = get_materials(response)

            if materials:

                st.success("Material search completed successfully!")

                st.markdown("## 🏆 Top Matching Materials")

                df = pd.DataFrame(materials)

                columns = [
                    "material_id",
                    "formula",
                    "band_gap",
                    "density",
                    "formation_energy_per_atom",
                    "volume"
                ]

                available = [
                    col for col in columns
                    if col in df.columns
                ]

                if available:
                    df = df[available]

                df.index = range(1, len(df) + 1)
                df.index.name = "Rank"

                st.dataframe(
                    df,
                    use_container_width=True
                )

                st.markdown("## Material Details")

                for i, material in enumerate(materials, start=1):

                    with st.expander(
                        f"Rank {i} | {material.get('formula', 'Unknown')}"
                    ):

                        col1, col2 = st.columns(2)

                        with col1:
                            st.metric(
                                "Band Gap",
                                f"{material.get('band_gap', 'N/A')} eV"
                            )

                            st.metric(
                                "Density",
                                f"{material.get('density', 'N/A')} g/cm³"
                            )

                        with col2:
                            st.metric(
                                "Formation Energy",
                                f"{material.get('formation_energy_per_atom', 'N/A')} eV/atom"
                            )

                            st.metric(
                                "Volume",
                                f"{material.get('volume', 'N/A')} Å³"
                            )

                        material_id = material.get("material_id")

                        if material_id:
                            st.markdown(
                                f"[View on Materials Project](https://materialsproject.org/materials/{material_id})"
                            )

            else:

                st.warning(
                    "No material list was found in the workflow response. "
                    "Check the output key returned by your final LangGraph node."
                )

        except Exception as e:

            st.error("An error occurred while searching for materials.")

            st.exception(e)