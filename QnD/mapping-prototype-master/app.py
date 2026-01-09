import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import langchain_core
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session
from werkzeug.utils import secure_filename

from data_model.openehr_model import get_all_templates
from data_model.sql_model import SqlModel
from sql_analyzer import (
    analyze_sql_schema,
    create_mapping,
    create_Python_Method,
    find_View,
    find_template_ids,
)

load_dotenv()
langchain_core.globals.set_debug(False)

app = Flask(__name__)


def _create_python_method_wrapper(
    args: tuple,
) -> dict:
    """
    Wrapper function for parallel execution of create_Python_Method.

    Args:
        args: Tuple of (map_item, mapping_container, provider, model)

    Returns:
        Dictionary containing method code and mapping details
    """
    map_item, mapping_context, provider, model, index = args
    print(f"[PARALLEL] Starting method generation {index}...")
    method = create_Python_Method(
        map_item, mapping_context, provider=provider, model=model
    )
    print(f"[PARALLEL] Completed method generation {index}")
    return {
        "sql_columns": [dp.name for dp in map_item.SqlDataPoints],
        "openehr_paths": [dp.aql_path for dp in map_item.openEhrDataPoints],
        "code": method.method_code,
    }
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16MB max file size
app.config["UPLOAD_FOLDER"] = Path("temp_uploads")
app.config["UPLOAD_FOLDER"].mkdir(exist_ok=True)

VALID_PROVIDERS = ["openai", "claude", "ollama", "mistral"]
VALID_MODELS = {
    "openai": ["gpt-5-mini", "gpt-5", "gpt-4", "gpt-3.5-turbo"],
    "claude": ["claude-opus-4-1", "claude-sonnet-4.5", "claude-haiku"],
    "ollama": ["llama3.2", "qwen2.5-coder:3b", "neural-chat"],
    "mistral": ["mistral-large-latest", "mistral-medium-latest", "mistral-small-latest"],
}


@app.route("/")
def index() -> str:
    """Display the main page with provider/model selection."""
    print("[ROUTE] Loading main index page")
    return render_template("index.html", providers=VALID_PROVIDERS)


@app.route("/api/models/<provider>")
def get_models(provider: str) -> dict:
    """Get available models for a given provider."""
    print(f"[API] Getting models for provider: {provider}")
    if provider not in VALID_MODELS:
        print(f"[ERROR] Invalid provider: {provider}")
        return jsonify({"error": "Invalid provider"}), 400
    print(f"[API] Returning {len(VALID_MODELS[provider])} models for {provider}")
    return jsonify({"models": VALID_MODELS[provider]})


@app.route("/api/upload-schema", methods=["POST"])
def upload_schema() -> dict:
    """Upload and analyze SQL schema file."""
    print("[API] Received schema upload request")
    if "file" not in request.files:
        print("[ERROR] No file provided in request")
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    provider = request.form.get("provider", "claude")
    model = request.form.get("model")

    print(f"[INFO] File: {file.filename}, Provider: {provider}, Model: {model}")

    if not file or file.filename == "":
        print("[ERROR] File is empty or no filename")
        return jsonify({"error": "No file selected"}), 400

    if not provider or provider not in VALID_PROVIDERS:
        print(f"[ERROR] Invalid provider: {provider}")
        return jsonify({"error": "Invalid provider"}), 400

    if not model or model not in VALID_MODELS.get(provider, []):
        print(f"[ERROR] Invalid model: {model}")
        return jsonify({"error": "Invalid model"}), 400

    try:
        # Save uploaded file
        print("[INFO] Saving uploaded file...")
        filename = secure_filename(file.filename)
        filepath = app.config["UPLOAD_FOLDER"] / filename
        file.save(filepath)

        # Store in session
        print("[INFO] Storing session data...")
        session["provider"] = provider
        session["model"] = model
        session["schema_path"] = str(filepath)

        # Analyze SQL schema
        print("[INFO] Analyzing SQL schema...")
        sql_result = analyze_sql_schema(str(filepath), provider=provider, model=model)
        print("[INFO] SQL schema analysis complete")

        # Find matching templates
        print("[INFO] Finding matching templates...")
        template_ids = find_template_ids(sql_result, provider=provider, model=model)
        print(f"[INFO] Found {len(template_ids.template_ids)} matching templates")
        all_templates = get_all_templates()

        matching_template_ids = set(template_ids.template_ids)
        templates_data = [
            {
                "template_id": t.template_id,
                "description": t.description,
                "is_mappable": t.template_id in matching_template_ids,
                "data_points_count": len(t.data_points),
            }
            for t in all_templates.templates
        ]

        # Store analyzed data in session
        print("[INFO] Storing SQL analysis in session...")
        sql_analysis_data = {
            "tables": [
                {
                    "name": table.table_name,
                    "description": table.description,
                    "columns": [
                        {
                            "name": col.name,
                            "type": col.python_type,
                            "description": col.description,
                        }
                        for col in table.columns
                    ],
                }
                for table in sql_result.tables
            ]
        }
        session["sql_analysis"] = sql_analysis_data
        session["template_ids"] = template_ids.template_ids
        session.modified = True

        print(
            f"[SUCCESS] Upload complete - {len(sql_result.tables)} tables, "
            f"{len(templates_data)} templates"
        )
        return jsonify(
            {
                "success": True,
                "templates": templates_data,
                "sql_model": sql_analysis_data,
                "sql_summary": {
                    "table_count": len(sql_result.tables),
                    "total_columns": sum(len(t.columns) for t in sql_result.tables),
                },
            }
        )

    except Exception as e:
        print(f"[ERROR] Analysis failed: {str(e)}")
        import traceback

        traceback.print_exc()
        return jsonify({"error": f"Analysis failed: {str(e)}"}), 500


@app.route("/api/template/<template_id>")
def get_template_details(template_id: str) -> dict:
    """Get detailed view of a selected template."""
    try:
        print(f"[ROUTE] Getting template details for: {template_id}")
        all_templates = get_all_templates()
        template = next(
            (t for t in all_templates.templates if t.template_id == template_id), None
        )

        if not template:
            print(f"[ERROR] Template not found: {template_id}")
            return jsonify({"error": "Template not found"}), 404

        provider = session.get("provider", "claude")
        model = session.get("model")
        schema_path = session.get("schema_path")

        print(
            f"[INFO] Provider: {provider}, Model: {model}, Schema: {schema_path}"
        )

        if not schema_path:
            return jsonify({"error": "No schema uploaded"}), 400

        # Use cached SQL analysis from session if available
        print("[INFO] Checking SQL analysis cache...")
        if "sql_result_cached" not in session:
            print("[INFO] Cache miss - analyzing SQL schema...")
            sql_result = analyze_sql_schema(schema_path, provider=provider, model=model)
            # Cache it in session for subsequent template selections
            session["sql_result_cached"] = str(sql_result.model_dump_json())
            print("[INFO] SQL schema cached")
        else:
            # Reconstruct from cached JSON
            print("[INFO] Cache hit - using cached SQL analysis")
            sql_data = json.loads(session["sql_result_cached"])
            sql_result = SqlModel(**sql_data)

        # Generate SQL view
        print("[INFO] Generating SQL view...")
        view = find_View(sql_result, template=template, provider=provider, model=model)
        print("[INFO] SQL view generated")

        # Create mappings
        print("[INFO] Creating mappings...")
        mapping_container = create_mapping(
            sql_result, template, provider=provider, model=model
        )
        print(
            f"[INFO] Mappings created - count: {len(mapping_container.mappings)}"
        )

        # Generate Python methods in parallel
        print(
            f"[INFO] Generating {len(mapping_container.mappings)} Python methods in parallel..."
        )
        methods = []
        mapping_args = [
            (
                map_item,
                mapping_container.context,
                provider,
                model,
                idx,
            )
            for idx, map_item in enumerate(mapping_container.mappings)
        ]

        with ThreadPoolExecutor(max_workers=4) as executor:
            results = executor.map(_create_python_method_wrapper, mapping_args)
            methods = list(results)

        print(f"[INFO] All {len(methods)} Python methods generated")

        return jsonify(
            {
                "success": True,
                "template": {
                    "template_id": template.template_id,
                    "description": template.description,
                    "data_points": [
                        {
                            "name": dp.name,
                            "aql_path": dp.aql_path,
                            "type": dp.pyton_type,
                            "description": dp.description,
                        }
                        for dp in template.data_points
                    ],
                },
                "sql_view": {
                    "name": view.table_name,
                    "description": view.description,
                    "sql": view.sql,
                    "columns": [
                        {
                            "name": col.name,
                            "type": col.python_type,
                            "description": col.description,
                        }
                        for col in view.columns
                    ],
                },
                "mappings": methods,
                "mapping_count": len(methods),
            }
        )

    except Exception as e:
        print(f"[ERROR] Failed to generate template details: {str(e)}")
        import traceback

        traceback.print_exc()
        return jsonify({"error": f"Failed to generate template details: {str(e)}"}), 500


@app.route("/api/export/<template_id>")
def export_mapping(template_id: str) -> dict:
    """Export the mapping configuration as JSON."""
    try:
        print(f"[EXPORT] Exporting mapping for template: {template_id}")
        all_templates = get_all_templates()
        template = next(
            (t for t in all_templates.templates if t.template_id == template_id), None
        )

        if not template:
            print(f"[ERROR] Template not found for export: {template_id}")
            return jsonify({"error": "Template not found"}), 404

        provider = session.get("provider", "claude")
        model = session.get("model")
        schema_path = session.get("schema_path")

        if not schema_path:
            return jsonify({"error": "No schema uploaded"}), 400

        # Use cached SQL analysis from session
        print("[INFO] Retrieving SQL analysis for export...")
        if "sql_result_cached" not in session:
            print("[INFO] Cache miss - analyzing SQL schema...")
            sql_result = analyze_sql_schema(schema_path, provider=provider, model=model)
            session["sql_result_cached"] = str(sql_result.model_dump_json())
        else:
            print("[INFO] Cache hit - using cached SQL analysis")
            sql_data = json.loads(session["sql_result_cached"])
            sql_result = SqlModel(**sql_data)

        print("[INFO] Generating SQL view for export...")
        view = find_View(sql_result, template=template, provider=provider, model=model)
        print("[INFO] Creating mappings for export...")
        mapping_container = create_mapping(
            sql_result, template, provider=provider, model=model
        )

        print(
            f"[INFO] Generating Python methods for export "
            f"({len(mapping_container.mappings)} methods)..."
        )
        mapping_args = [
            (
                m,
                mapping_container.context,
                provider,
                model,
                idx,
            )
            for idx, m in enumerate(mapping_container.mappings)
        ]

        python_methods = []
        with ThreadPoolExecutor(max_workers=4) as executor:
            results = executor.map(_create_python_method_wrapper, mapping_args)
            python_methods = list(results)

        print("[INFO] All methods generated for export")

        export_data = {
            "template_id": template.template_id,
            "template_description": template.description,
            "sql_view": {
                "name": view.table_name,
                "description": view.description,
                "sql": view.sql,
            },
            "mappings": [
                {
                    "sql_columns": [dp.name for dp in m.SqlDataPoints],
                    "openehr_paths": [dp.aql_path for dp in m.openEhrDataPoints],
                }
                for m in mapping_container.mappings
            ],
            "python_methods": python_methods,
        }

        print(f"[SUCCESS] Export complete for template: {template_id}")
        return jsonify(export_data)

    except Exception as e:
        print(f"[ERROR] Export failed: {str(e)}")
        import traceback

        traceback.print_exc()
        return jsonify({"error": f"Export failed: {str(e)}"}), 500


@app.route("/template-details")
def template_details() -> str:
    """Display the template details page."""
    template_id = request.args.get("id")
    print(f"[ROUTE] Loading template details page for: {template_id}")
    if not template_id:
        print("[ERROR] Template ID not provided")
        return "Template ID not provided", 400
    return render_template("template_details.html", template_id=template_id)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
