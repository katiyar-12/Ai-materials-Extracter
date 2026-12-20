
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



print("Final response")
print(response["top_materials"])
print(type(response["top_materials"]))