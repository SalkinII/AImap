# Modular CSV to OpenEHR Converter - Technical Specification

## Architecture

```mermaid
flowchart TD
    Main[main.py<br/>Orchestrator] --> CSVReader[csv_reader.py<br/>Read & parse CSV]
    Main --> Transformer[transformers.py<br/>Data transformations]
    Main --> EHRMgr[ehr_manager.py<br/>EHR create/lookup]
    Main --> CompBuilder[composition_builder.py<br/>Build FLAT format]
    Main --> APIClient[api_client.py<br/>EHRbase REST calls]
    Main --> ArchetypeMgr[archetype_manager.py<br/>Download/upload archetypes]
    
    CSVReader --> Transformer
    Transformer --> CompBuilder
    EHRMgr --> APIClient
    CompBuilder --> APIClient
    ArchetypeMgr --> APIClient
    
    TestCSV[test_csv_reader.py] --> CSVReader
    TestTransform[test_transformers.py] --> Transformer
    TestEHR[test_ehr_manager.py] --> EHRMgr
    TestComp[test_composition_builder.py] --> CompBuilder
    TestAPI[test_api_client.py] --> APIClient
    TestArchetype[test_archetype_manager.py] --> ArchetypeMgr
```

## Directory Structure

```
QnD/
├── src/
│   ├── __init__.py
│   ├── csv_reader.py          # CSV file reading and parsing
│   ├── transformers.py        # Data transformation functions
│   ├── ehr_manager.py         # EHR creation and lookup
│   ├── composition_builder.py # OpenEHR FLAT format builder
│   ├── api_client.py          # EHRbase REST API client
│   └── archetype_manager.py   # Archetype download/upload
├── tests/
│   ├── __init__.py
│   ├── test_csv_reader.py
│   ├── test_transformers.py
│   ├── test_ehr_manager.py
│   ├── test_composition_builder.py
│   ├── test_api_client.py
│   ├── test_archetype_manager.py
│   ├── fixtures/
│   │   ├── sample_data.csv    # Test CSV data
│   │   └── sample_composition.json
│   └── conftest.py            # pytest fixtures
├── main.py                    # CLI entry point
├── requirements.txt           # Python dependencies
├── README.md                  # Usage documentation
└── .env.example               # Environment variable template
```

## Module Specifications

### 1. csv_reader.py

**Purpose:** Read and parse CSV files into structured data

**Functions:**
- `read_csv(file_path: str) -> List[Dict[str, Any]]` - Read CSV and return list of row dictionaries
- `validate_csv_structure(rows: List[Dict]) -> bool` - Validate required columns exist
- `get_csv_metadata(file_path: str) -> Dict` - Return row count, column names, null counts

**Dependencies:** `csv` (stdlib)

### 2. transformers.py

**Purpose:** Transform CSV values to OpenEHR-compatible formats

**Functions:**
- `parse_datetime(dt_str: str) -> str` - Convert "YYYY-MM-DD HH:MM:SS" to ISO8601
- `parse_strength_unit(strength: str) -> Tuple[Optional[float], Optional[str]]` - Parse "500mg" or "125mg/5ml"
- `map_route(admin_form: str) -> str` - Map TAB/CAP/BAG/VIAL/mL to route names
- `map_setting(admission_type: str) -> Tuple[str, str]` - Map admission_type to (code, value)
- `parse_duration(days: int) -> str` - Convert days to ISO duration "P{n}D"
- `normalize_patient_id(cprnr: str) -> str` - Ensure patient ID format consistency

**Dependencies:** `datetime`, `re` (stdlib)

### 3. ehr_manager.py

**Purpose:** Manage EHR creation and lookup operations

**Functions:**
- `get_or_create_ehr(patient_id: str, api_client: APIClient) -> str` - Find existing or create new EHR, return ehr_id
- `find_ehr_by_patient_id(patient_id: str, api_client: APIClient) -> Optional[str]` - Query existing EHR

**Dependencies:** `api_client.py`

### 4. composition_builder.py

**Purpose:** Build OpenEHR FLAT format composition JSON

**Functions:**
- `build_composition(row: Dict[str, Any], transformers: Transformers) -> Optional[Dict]` - Build complete FLAT composition from CSV row
- `build_context(row: Dict, transformers: Transformers) -> Dict` - Build composition context section
- `build_medication_order(row: Dict, transformers: Transformers) -> Optional[Dict]` - Build medication instruction (returns None if no medication)
- `validate_composition(composition: Dict) -> bool` - Basic validation of required fields

**Dependencies:** `transformers.py`

### 5. api_client.py

**Purpose:** Low-level HTTP client for EHRbase REST API

**Class:** `APIClient`
- `__init__(base_url: str, timeout: int = 30)` - Initialize with EHRbase URL
- `get_ehr(patient_id: str, namespace: str = "hospital_system") -> Optional[Dict]` - GET /ehr
- `create_ehr(patient_id: str, namespace: str = "hospital_system") -> Dict` - POST /ehr
- `post_composition(ehr_id: str, composition: Dict, format: str = "FLAT") -> Dict` - POST /ehr/{ehr_id}/composition
- `upload_archetype(archetype_content: str, format: str = "adl1.4") -> Dict` - POST /definition/template/adl1.4
- `health_check() -> bool` - Check if EHRbase is accessible

**Dependencies:** `requests`

### 6. archetype_manager.py

**Purpose:** Download and upload OpenEHR archetypes

**Functions:**
- `download_archetype(url: str, output_path: str) -> str` - Download archetype file from URL
- `upload_archetype_to_ehrbase(file_path: str, api_client: APIClient) -> bool` - Upload archetype to EHRbase
- `get_required_archetypes() -> List[Dict]` - Return list of required archetypes with URLs
- `setup_archetypes(api_client: APIClient, download_dir: str = "archetypes") -> Dict` - Download and upload all required archetypes

**Dependencies:** `requests`, `api_client.py`

## Main Orchestrator (main.py)

**CLI Interface:**
```bash
python main.py input.csv [--ehrbase-url URL] [--dry-run] [--output FILE] [--setup-archetypes]
```

**Flow:**
1. Parse command-line arguments
2. Initialize API client and check EHRbase connectivity
3. Optionally setup archetypes (if `--setup-archetypes`)
4. Read CSV file
5. For each row:
   - Transform data
   - Build composition (skip if no medication)
   - Get/create EHR
   - Post composition (unless dry-run)
6. Generate summary report
7. Write results to JSON (if `--output` specified)

## Testing Strategy

### Unit Tests

Each module has corresponding test file:
- **test_csv_reader.py:** Test CSV parsing, validation, metadata extraction
- **test_transformers.py:** Test all transformation functions with edge cases
- **test_ehr_manager.py:** Mock API client, test EHR lookup/creation logic
- **test_composition_builder.py:** Test composition building with various data combinations
- **test_api_client.py:** Mock HTTP responses, test API error handling
- **test_archetype_manager.py:** Mock downloads, test archetype setup

### Integration Tests

- **test_integration.py:** End-to-end test with mock EHRbase server (using `responses` library)
- Test full workflow: CSV → composition → API call

### Test Fixtures

- `fixtures/sample_data.csv` - Small CSV with various scenarios (empty fields, different routes, etc.)
- `fixtures/sample_composition.json` - Expected output composition

### Test Coverage Goals

- Minimum 80% code coverage
- All edge cases covered (null values, invalid formats, API errors)

## Implementation Details

### Error Handling

- Graceful handling of missing CSV columns
- Skip rows with no medication data (log warning)
- Retry logic for API calls (3 attempts with exponential backoff)
- Clear error messages with row numbers

### Logging

- Use Python `logging` module
- Log levels: INFO (progress), WARNING (skipped rows), ERROR (failures)
- Optional verbose mode (`--verbose`)

### Configuration

- Environment variables for EHRbase URL (default: `http://localhost:8081/ehrbase`)
- Configurable patient namespace
- Configurable retry settings

## Dependencies

**requirements.txt:**
```
requests>=2.31.0
pytest>=7.4.0
pytest-cov>=4.1.0
responses>=0.24.0  # For mocking HTTP in tests
python-dotenv>=1.0.0  # For .env file support
```

## Files to Create

1. **QnD/src/csv_reader.py** - CSV reading module
2. **QnD/src/transformers.py** - Data transformation functions
3. **QnD/src/ehr_manager.py** - EHR management
4. **QnD/src/composition_builder.py** - Composition builder
5. **QnD/src/api_client.py** - API client
6. **QnD/src/archetype_manager.py** - Archetype management
7. **QnD/main.py** - CLI entry point
8. **QnD/requirements.txt** - Dependencies
9. **QnD/README.md** - Usage guide
10. **QnD/.env.example** - Environment template
11. **QnD/tests/test_*.py** - Test files (6 files)
12. **QnD/tests/fixtures/sample_data.csv** - Test data
13. **QnD/tests/conftest.py** - pytest configuration

## Verification Points

Each module can be verified independently:
1. **csv_reader:** Test with sample CSV, verify parsing
2. **transformers:** Test each transformation function with known inputs/outputs
3. **ehr_manager:** Test with mock API responses
4. **composition_builder:** Test composition structure matches FLAT format spec
5. **api_client:** Test HTTP calls with mock server
6. **archetype_manager:** Test download and upload flows
7. **Integration:** Run full workflow with dry-run mode

## Success Criteria

- All modules pass unit tests
- Integration test passes
- Can process sample CSV and generate valid compositions
- Dry-run mode works without EHRbase connection
- Archetype setup successfully downloads and uploads required archetypes
- Clear error messages for common failure scenarios
