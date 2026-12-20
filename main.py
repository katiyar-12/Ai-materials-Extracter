
from langgraph.graph import StateGraph , START , END 
from dotenv import load_dotenv 
from langchain.chat_models import init_chat_model 
import requests 
from mp_api.client import MPRester
from typing import TypedDict


# importing nodes 
from nodes.structure_text_node_1 import extract_node 
from nodes.pydantic_output_node_2 import structured_output_node 
from nodes.material_extract_node_3 import material_extract_node 
from nodes.rank_materials_node_4 import get_top_results_node

load_dotenv() 


from nodes.model_and_pipeline import StatePipeline , model



builder = StateGraph(StatePipeline) 

builder.add_node("extract_text" , extract_node)
builder.add_node("structured_output" , structured_output_node)
builder.add_node("extract_materials" , material_extract_node)
builder.add_node("top_materials" , get_top_results_node)


builder.add_edge(START , "extract_text") 
builder.add_edge("extract_text" , "structured_output")
builder.add_edge("structured_output" , "extract_materials")
builder.add_edge("extract_materials" , "top_materials") 
builder.add_edge("top_materials" , END)


app = builder.compile() 


response = app.invoke({"raw_input" : "I want silicon-based materials with a band gap between 1 and 3 eV and density below 5 g/cm³. Exclude lead and mercury."})


def format_materials(materials):

    print("\n" + "=" * 100)
    print("                 TOP MATERIALS FOUND")
    print("=" * 100)

    for i, material in enumerate(materials, start=1):
        print(f"\nRank: {i}")
        print(f"Material ID              : {material.get('material_id')}")
        print(f"Chemical Formula         : {material.get('formula')}")
        print(f"Band Gap (eV)            : {material.get('band_gap')}")
        print(f"Density (g/cm³)          : {material.get('density')}")
        print(f"Formation Energy (eV/atom): {material.get('formation_energy_per_atom')}")
        print(f"Volume (Å³)              : {material.get('volume')}")
        print("-" * 100)

    print(f"\nTotal Materials Found: {len(materials)}")
    print("=" * 100)


format_materials(response["top_materials"])