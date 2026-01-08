# CSV to OpenEHR via n8n - Technical Spec

**Stack:** n8n (Docker:5678) + ARQ + EHRBase  
**Data:** Anonymous/synthetic - no PHI constraints

---

## Architecture

```mermaid
flowchart LR
    CSV[CSV Files] --> Registry[Template Registry]
    Registry --> ARQ[Semantic Analysis]
    ARQ --> Match[Template Matching]
    Match --> Assembly[Composition Assembly]
    Assembly --> CDR[EHRBase CDR]
```

**Pattern:** Each CSV table maps to one or more OpenEHR compositions. ARQ handles semantic interpretation and template selection.

---

## Pipeline Stages

### Stage 1: Input & Registry
**Nodes:** Read Binary Files → Spreadsheet File → Code (registry init)

- Batch read CSV files from `/data/csv` (mapped from `.context/csv-data/`)
- Parse to JSON arrays (column names as keys)
- Detect FK relationships via shared columns
- Load OpenEHR templates from `/data/templates` (mapped from `.context/n8n/templates/`, Web Template JSON `.t.json` preferred)
- Build registry: `{template_id → structure + semantic_tags}`

### Stage 2: Semantic Analysis (ARQ)
**Nodes:** HTTP Request (Claude/Ollama) → Code (matcher)

- Send ARQ query per table with column metadata
- LLM returns: `{column: semantic_concept, archetype_match, confidence}`
- If confidence < 0.8, trigger follow-up query with template options
- Output: `{table_name, selected_template_id, column_to_path_mappings}`

### Stage 3: FK Resolution
**Nodes:** Code (JavaScript)

- Identify primary keys (`pat_id`, `encounter_id`)
- Build join graph: `{parent_table, child_table, join_column}`
- Denormalize: merge related tables for complete records
- Track data lineage per composition

### Stage 4: Composition Assembly
**Nodes:** HTTP Request (ARQ) → Code (template filler)

- Generate path mappings: `{csv_column → template_path}`
- Convert datatypes: strings/numbers → DV_QUANTITY, DV_TEXT, DV_CODED_TEXT
- Apply terminology codes (SNOMED, LOINC) via ARQ lookup
- Add mandatory metadata:
  - `language: {code: "en", terminology: "ISO_639-1"}`
  - `territory: {code: "EN", terminology: "ISO_3166-1"}`
  - `context.start_time`, `context.setting`

### Stage 5: EHRBase Integration
**Nodes:** HTTP Request (EHRBase API)

- Create EHR per patient, store `{csv_patient_id → ehr_id}`
- POST compositions with retry logic
- Extract `compositionUid` for audit trail

### Stage 6: Validation & Audit
**Nodes:** Code (validate) → Set → Spreadsheet File

- Validate against web template constraints before commit
- Log: `{csv_row_id, ehr_id, composition_uid, template_id, status}`
- Output audit CSV

---

## n8n Workflow Structure

```
1. Trigger (Manual/Schedule)
2. CSV Loader (Read Binary + Spreadsheet File)
3. Template Registry Init (HTTP/Read Binary)
4. Semantic Analysis (Function + ARQ)
5. Template Matcher (Code)
6. FK Resolution (Code)
7. Composition Builder (Function + ARQ)
8. EHR Creation (HTTP Request)
9. Composition Commit (HTTP Request)
10. Audit Export (Set + Spreadsheet File)
```

**Subworkflows:**
- ARQ Query Handler (reusable)
- Template Validator (pre-flight)
- Error Recovery (retry with backoff)

---

## EHRBase API

### Create EHR
```
POST http://localhost:8081/ehrbase/rest/openehr/v1/ehr
Content-Type: application/json

{
  "_type": "EHR_STATUS",
  "subject": {
    "external_ref": {
      "id": {"value": "csv_patient_123"},
      "namespace": "local_csv_import"
    }
  }
}
```

### Commit Composition
```
POST http://localhost:8081/ehrbase/rest/openehr/v1/ehr/{ehr_id}/composition
  ?templateId={template_id}&format=STRUCTURED
Content-Type: application/json

{composition JSON}
```

### Error Codes
| Code | Action |
|------|--------|
| 200/201 | Success → log compositionUid |
| 400 | Validation error → ARQ refinement |
| 404 | Template not found → verify upload |
| 500 | CDR error → log and skip/halt |

---

## ARQ Query Patterns

### Column Classification
```json
{
  "current_context": "Column: 'bp_sys', values: [120, 135, 110]",
  "active_guideline": "Determine semantic type and unit of measure",
  "next_step": "Return: {type, concept, unit}"
}
```

### Template Selection
```json
{
  "current_context": "Table has: timestamp, temperature, pulse. Candidates: [templates...]",
  "active_guideline": "Select template with best coverage",
  "confidence_threshold": 0.85,
  "next_step": "Calculate coverage scores and select"
}
```

### Path Mapping
```json
{
  "current_context": "Template path requires DV_CODED_TEXT with SNOMED",
  "active_guideline": "Map free-text to SNOMED concept",
  "requires_tool": true,
  "tool_name": "snomed_lookup",
  "next_step": "Return code or flag for human review"
}
```

---

## Docker Setup

**Option 1: Docker Compose (recommended)**
```powershell
docker-compose up -d
```
All services (n8n, EHRBase, PostgreSQL) start together with proper dependencies and health checks.

**Option 2: Manual Docker commands**
**n8n:** `docker run -d --rm --name n8n -p 5678:5678 -v ${PWD}/n8n:/home/node/.n8n docker.n8n.io/n8nio/n8n`  
**EHRBase:** `docker network create ehrbase-net && docker run -d --name ehrbase-postgres --network ehrbase-net -e POSTGRES_PASSWORD=postgres -p 5435:5432 ehrbase/ehrbase-postgres:13.4.v2 && docker run -d --name ehrbase --network ehrbase-net -e DB_URL=jdbc:postgresql://ehrbase-postgres:5432/ehrbase -e DB_USER=ehrbase -e DB_PASS=ehrbase -e DB_USER_ADMIN=ehrbase -e DB_PASS_ADMIN=ehrbase -e SERVER_NODENAME=local.ehrbase.org -p 8081:8080 -v ${PWD}/.context/ehrbase:/opt/ehrbase/data ehrbase/ehrbase`

**Access:**
- n8n UI: `http://localhost:5678`
- EHRBase API: `http://localhost:8081/ehrbase` (Swagger: `/swagger-ui.html`)
- PostgreSQL: `localhost:5435` (host port, avoids conflict with other instances)

---

## Implementation Order

1. [ ] Docker setup (n8n + EHRBase)
2. [ ] CSV loader + template registry
3. [ ] ARQ integration (Claude/Ollama)
4. [ ] Semantic analysis workflow
5. [ ] EHRBase connectivity
6. [ ] Composition assembly
7. [ ] Full pipeline integration
8. [ ] Audit trail + error handling

---

## Success Criteria

- Templates have all mandatory fields with defaults
- ARQ uses consistent terminology across stages
- FK resolution preserves parent-child relationships
- Validation failures trigger refinement, not silent skips
- Every composition traces to source CSV rows

---

## Template Management

**Location:** `.context/n8n/templates/` (Web Template JSON `.t.json` format)  
**Sources:** See `.context/template-download-guide.md` for download instructions  
**Current:** `vg_BloodPressure.v1.0.1.t.json` (vitagroupag)

---

*Detailed spec: .context/260108_csv-to-openehr-n8n-specification.md*
