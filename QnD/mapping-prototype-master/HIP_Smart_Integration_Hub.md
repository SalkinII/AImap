# HIP Smart Integration Hub

An AI-powered platform for automated healthcare data integration, transforming external hospital data into openEHR-compliant formats with minimal manual effort.

---

## System Overview

The HIP Smart Integration Hub consists of six interconnected modules that work together to analyze, map, transform, and validate healthcare data.

```mermaid
flowchart TB
    subgraph Core["Core AI Services"]
        LLM[LLM Module]
    end

    subgraph Analysis["Data Analysis"]
        DA[Data Analyzer Module]
    end

    subgraph Transformation["Data Transformation"]
        MAP[Mapping Module]
        ETL[ETL Engine]
        GEN[Data Generator Module]
    end

    subgraph Quality["Quality Assurance"]
        TEST[Test and Validation Module]
        VAL[Quality Module]
    end

    DA --> LLM
    MAP --> LLM
    MAP --> DA
    GEN --> LLM
    GEN --> DA
    ETL --> MAP
    ETL --> TEST
    TEST --> VAL
```

**Data Flow:**
1. **Data Analyzer** ingests customer schemas and documentation
2. **Mapping Module** creates mappings between source data and openEHR templates
3. **ETL Engine** executes transformations using generated mappings
4. **Test & Validation** ensures data quality and mapping correctness
5. **LLM Module** provides AI capabilities to all other modules

---

## Module Specifications

### LLM Module

Central AI access point providing language model capabilities to all other modules.

```mermaid
flowchart LR
    subgraph Interface
        ADMIN((Admin UI))
    end

    subgraph Core
        INF[Inference Provider]
    end

    subgraph External
        PROV{LLM Provider<br/>Claude / OpenAI / Ollama}
    end

    subgraph Storage
        LOG[(Logging DB)]
    end

    ADMIN --> INF
    INF --> PROV
    INF --> LOG
```

**Capabilities:**
- Provider abstraction for Claude, OpenAI, and self-hosted models (Ollama)
- Per-use-case model configuration to optimize cost and performance
- Comprehensive logging for debugging and audit trails
- Easy provider switching without code changes

**Configuration Options:**

| Setting | Description | Example |
|---------|-------------|---------|
| Provider | LLM service to use | Claude, OpenAI, Ollama |
| Model | Specific model variant | claude-sonnet-4.5, gpt-4o, llama2 |
| Temperature | Response creativity | 0.0 - 1.0 |
| Use Case | Task-specific model selection | mapping, analysis, validation |

---

### Data Analyzer Module

Ingests customer-provided information and creates standardized schema descriptions.

```mermaid
flowchart LR
    subgraph Inputs["Customer Inputs"]
        SCHEMA{Data Schema<br/>SQL / CSV / API}
        DOCS{Documentation<br/>PDFs / Markdown}
        SAMPLES{Example Data<br/>CSV / JSON}
    end

    subgraph Processing
        UI((Data Upload UI))
        VDB[(Vector Database)]
        RAG[RAG Engine]
        AGENT[LLM Agent]
    end

    subgraph Outputs
        HIP_SCHEMA[[HIP Standard<br/>Schema Definition]]
        INT_UI((Integration UI))
    end

    SCHEMA --> UI
    DOCS --> UI
    SAMPLES --> UI
    UI --> VDB
    RAG --> VDB
    AGENT --> RAG
    INT_UI --> RAG
    AGENT --> HIP_SCHEMA
    INT_UI --> HIP_SCHEMA
```

**Process:**
1. Upload customer data schemas, documentation, and sample data
2. Content is embedded and stored in a vector database for semantic search
3. LLM Agent analyzes the data using RAG (Retrieval-Augmented Generation)
4. Agent generates a standardized HIP schema definition in JSON format
5. Human operators review and refine via the Integration UI


### Mapping Module

Creates mappings between customer data schemas and openEHR templates.

```mermaid
flowchart LR
    subgraph Inputs
        TEMPLATE[[openEHR Template]]
        SCHEMA[[HIP Standard<br/>Schema Definition]]
    end

    subgraph Processing
        AGENT[LLM Agent]
        MAP_UI((Mapping UI))
    end

    subgraph Output
        MAPPING[[HIP Standard<br/>Mapping Definition]]
    end

    TEMPLATE --> AGENT
    TEMPLATE --> MAP_UI
    SCHEMA --> AGENT
    SCHEMA --> MAP_UI
    AGENT --> MAPPING
    MAP_UI --> MAPPING
```

**Process:**
1. Load customer schema definition and target openEHR template
2. LLM Agent analyzes both structures and identifies compatible data points
3. Agent generates mapping rules between source columns and openEHR paths
4. Human operators validate and adjust mappings via the Mapping UI
5. Final mapping definition is stored for ETL execution


**Existing Prototype:** See [openEHR SQL-to-Template Mapping Engine](https://github.com/corim34/openehr_mapping_via_AI) for a working implementation with Flask UI, multi-provider LLM support, and automated Python code generation.

---

### ETL Engine

Executes data transformations using generated mapping definitions.

```mermaid
flowchart LR
    subgraph Input
        MAPPING[[HIP Standard<br/>Mapping Definition]]
    end

    subgraph Engine
        ETL[ETL Engine]
    end

    subgraph DataSources
        CUST[(Customer DB / API)]
        HIP[(HIP Platform)]
    end

    MAPPING --> ETL
    ETL <--> CUST
    ETL --> HIP
```

**Responsibilities:**
- Read data from customer systems (databases, APIs, files)
- Apply transformation rules from mapping definitions
- Validate transformed data against openEHR constraints
- Write validated compositions to the HIP platform
- Handle errors, retries, and transaction management

**Execution Modes:**

| Mode | Use Case | Description |
|------|----------|-------------|
| Batch | Initial migration | Process large datasets in scheduled jobs |
| Incremental | Daily sync | Process only new/changed records |
| Real-time | Live integration | Stream data as it arrives |

---

### Data Generator Module

Creates synthetic test data for customer schemas.

```mermaid
flowchart LR
    subgraph Methods
        LLM_GEN[LLM-Based Generation]
        ML_GEN[ML-Based Generation<br/>MostlyAI / SDV]
    end

    subgraph Inputs
        SCHEMA[[HIP Standard<br/>Schema Definition]]
        REAL_DATA[(Customer Sample Data)]
    end

    subgraph Output
        SYNTH[(Synthetic Data)]
    end

    SCHEMA --> LLM_GEN
    REAL_DATA --> ML_GEN
    LLM_GEN --> SYNTH
    ML_GEN --> SYNTH
```

**Generation Methods:**

| Method | Input Required | Best For |
|--------|----------------|----------|
| LLM-Based | Schema definition only | Quick prototypes, demos |
| ML-Based (MostlyAI) | Real sample data | Production-quality synthetic data |
| ML-Based (SDV) | Real sample data | Open-source alternative |

**Use Cases:**
- Product demonstrations without real patient data
- CI/CD pipeline testing
- ML model training data augmentation
- Development environments with realistic data

**Existing Prototype:** See [OpenEHR Generator](https://github.com/corim34/openEhrGenerator) for a working implementation with MostlyAI and SDV integration, quality comparison metrics, and Flask web UI.

---

### Test and Validation Module

Automatically tests and validates schema definitions and mappings.

```mermaid
flowchart LR
    subgraph Inputs
        SCHEMA[[HIP Standard<br/>Schema Definition]]
        MAPPING[[HIP Standard<br/>Mapping Definition]]
        EXAMPLE[[Example Data]]
    end

    subgraph Processing
        TEST[Test & Validation<br/>Engine]
        AGENT[LLM Agent]
    end

    subgraph Outputs
        NOTIFY{Notification<br/>Email / Slack}
    end

    SCHEMA --> TEST
    MAPPING --> TEST
    EXAMPLE --> TEST
    TEST --> AGENT
    TEST --> NOTIFY
```

**Validation Checks:**
- Schema completeness and consistency
- Mapping coverage (all required fields mapped)
- Transformation correctness with sample data
- openEHR constraint compliance
- Data type compatibility

**Error Handling:**
1. First failure: LLM Agent attempts automatic repair
2. Second failure: LLM Agent retries with alternative approach
3. Third failure: Human notification via configured channel

---

### Quality Module (Quality Scoring)

Calculates quality scores for openEHR data.
Could be done by rules and/or ML (TapPFN)
```mermaid
flowchart LR
    subgraph Input
        OPENEHR[[openEHR Data<br/>Compositions]]
    end

    subgraph Processing
        VALIDATOR[Quality Validator]
    end

    subgraph Output
        SCORE[[Quality Score<br/>0-100%]]
    end

    OPENEHR --> VALIDATOR
    VALIDATOR --> SCORE
```

**Quality Dimensions:**

| Dimension | Description | Weight |
|-----------|-------------|--------|
| Completeness | Required fields populated | 30% |
| Consistency | Values align across related fields | 25% |
| Validity | Values within acceptable ranges | 25% |
| Plausibility | Clinically reasonable combinations | 20% |



---

## Integration with Existing Prototypes

The HIP Smart Integration Hub builds upon two existing proof-of-concept projects:

### OpenEHR Generator (Project 1)
- **Repository:** [openEhrGenerator](https://github.com/corim34/openEhrGenerator)
- **Provides:** Synthetic data generation capabilities
- **Integration:** Powers the Data Generator Module

### SQL-to-Template Mapping Engine (Project 2)
- **Repository:** [openehr_mapping_via_AI](https://github.com/corim34/openehr_mapping_via_AI)
- **Provides:** Schema analysis, template matching, code generation
- **Integration:** Powers the Data Analyzer and Mapping Modules

---

## Technology Stack


## Implementation Roadmap


