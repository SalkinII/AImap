
from dotenv import load_dotenv
from sql_analyzer import analyze_sql_schema, find_template_ids,find_View,create_mapping,create_Python_Method
from data_model.openehr_model import get_all_templates
from data_model.mappings import Mapping,Mapping_Container,Mapping_Context,Pyhton_Method
from pathlib import Path
import langchain_core


def main():
    print("Hello from openehr-mapping-via-ai!")
    langchain_core.globals.set_debug(False)
    provider="openai"
    model ="gpt-5-mini"
    load_dotenv()
    # Analyze SQL schema with Claude (default)
    result = analyze_sql_schema('data/schema.sql', provider=provider,model=model)

    # Access the analyzed data
    for table in result.tables:
      print(f"Table: {table.table_name}:{table.sql}")
      print(f"Description: {table.description}")
      for column in table.columns:
        print(f"  - {column.name}: {column.python_type} : {column.description}")
    # Find template IDs
    template_ids = find_template_ids(result, provider=provider,model=model)
    print("Relevant Template IDs:", template_ids.template_ids)  

    # Find SQL View for a specific template
    all = get_all_templates()
    matching_templates = list(filter(lambda t: t.template_id in template_ids.template_ids, all.templates))
    if not matching_templates:
        print("No matching templates found!")
        return
    template = matching_templates[1]

    view = find_View(result, template=template, provider=provider,model=model)
    print(f"Generated SQL View: {view.table_name}")
    print("SQL:")
    print(view.sql)
    print(f"Description: {view.description}")
    for column in view.columns:
        print(f"  - {column.name}: {column.python_type} : {column.description}")   

    # Create mapping
    mapping: Mapping_Container = create_mapping( view, template, provider=provider,model=model)
    print("Generated Mapping:")
    for map_item in mapping.mappings:
        print(f"  - SQL Column: {map_item.SqlDataPoints} -> openEHR Path: {map_item.openEhrDataPoints}")    

    # Create Python Method
    methods: list[Pyhton_Method] = []
    for map_item in mapping.mappings:
        method: Pyhton_Method = create_Python_Method( map_item,mapping.context, provider=provider,model=model)
        print("Generated Python Method Code:")
        print(method.method_code)
        methods.append(method)  



if __name__ == "__main__":
    main()
