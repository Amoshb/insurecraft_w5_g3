# InsureCraft ELT — week 5 starter (cp3)
Airflow extracts and loads; dbt transforms. Read `docs/brief.md`.
- `dags/insurecraft_elt.py` — finish the TODOs. The DAG ID gets your username automatically. Task code is ready in `dags/insurecraft_etl/elt_tasks.py`.
- `dbt/insurecraft/` — sources, macros, `stg_claim_payments` and `stg_postcodes` are done; finish `stg_claims`, `stg_policyholders`, `claims_summary` and the tests.
- `python run_local.py` runs the pipeline without Airflow for debugging (needs `.env`).

# InsureCraft ELT Pipeline
## Project Overview
Redesign the Week 3 ETL pipeline using an ELT architecture, so that the new pipeline loads the raw data into the database first and then performs transformations using dbt. Rather tat transforming data in Python before loading it into PostgreSQL.
Airflow is used to orchestrate the pipeline, manage task dependencies and monitor eecution.
From Week 3, the same data sources and rules were used to get an equivalent `claims_summary` table

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | data extraction and loading |
| PostgreSQL | data storage |
| Airflow | pipeline orchestration |
| dbt | data transformation, testing and documentation |
| SQL | data cleaning and business logic |
| Postcodes.io API | geographical enrichment |
| Git and GitHub | version control and collaboration |

## Pipeline Architecture

```mermaid
flowchart TD
    A[Claims] --> E[Extract and Load]
    B[Claim Payments] --> E
    C[Policyholders CSV] --> E
    D[Postcodes.io API] --> E
    E --> F[PostgreSQL Raw Tables]
    F --> G[dbt Staging Models]
    G --> H[claims_summary Mart]
    H --> I[Reconciliation Against Week 3]
```
Airflow orchestrates the entire process, to make sure that tasks run in the correct order.

## What Changed from Week 3?

| Feature | Week 3 | Week 5 |
|---|---|---|
| Architecture | ETL | ELT |
| Extraction | Python | Python |
| Transformation | Python and Pandas | dbt and SQL |
| Loading | Transformed data | Raw data first |
| Orchestration | Manual execution | Airflow |
| Testing | Python tests | dbt data tests |
| Documentation | README | README and dbt documentation |
| Task dependencies | Managed through Python | Managed through Airflow and dbt |
| Validation | Pipeline output checks | Reconciliation against Week 3 |

Week 5 architecture separates extraction and loading from transformation, to improve maintainability, visibility and reproducibility.

## Airflow Orchestration

The Airflow DAG is defined in:
`dags/insurecraft_elt.py`

The extraction and loading functions are located in:
`dags/insurecraft_elt/elt_tasks.py`

### DAG Tasks

| Task | Description |
|---|---|
| `extract_load_claims` | Extracts claims and loads them into PostgreSQL |
| `extract_load_payments` | Extracts claim payments and loads them into PostgreSQL |
| `extract_load_policyholders` | Extracts policyholder data from the CSV file and loads it into PostgreSQL |
| `lookup_load_postcodes` | Retrieves geographical information using the Postcodes.io API |
| `dbt_build` | Executes dbt transformations and data quality tests |
| `reconcile_task` | Compares the Week 5 output against the Week 3 output |

### Task Dependencies

```mermaid
flowchart LR
    A[extract_load_policyholders] --> B[lookup_load_postcodes]
    B --> E[dbt_build]
    C[extract_load_payments] --> E
    D[extract_load_claims] --> E
    E --> F[reconcile_task]
```

The claims, payments and policyholder extraction tasks can run independently in parallel.
The postcode lookup task depends on the successful completion of the policyholder extraction task because it requires postcode information from the policyholder data.
Once all extraction and loading tasks have completed successfully, `dbt_build` executes the dbt models and data quality tests using a BashOperator.
Finally, `reconcile_task` compares the Week 5 ELT output against the Week 3 ETL output to validate consistency.

## dbt Transformations

dbt performs data transformations directly within PostgreSQL using SQL models and reusable macros.

### Staging Models

The staging layer cleans and standardises raw data before it is used in the final analytics model.
The staging layer consists of four SQL models:

| Model | Purpose |
|---|---|
| `stg_claims.sql` | Cleans and standardises claims data |
| `stg_claim_payments.sql` | Prepares claim payment data |
| `stg_policyholders.sql` | Cleans and standardises policyholder information |
| `stg_postcodes.sql` | Prepares geographical information |

The staging directory also contains:
- `_sources.yml` – defines the raw data sources used by dbt.
- `_staging.yml` – contains staging model definitions and documentation.

During Week 5, the team completed the `stg_claims` and `stg_policyholders` models alongside the existing claim payments and postcode staging models.
The provided dbt macros are used to apply consistent transformation rules and reduce repeated SQL code.
Staging models are materialised as tables to avoid repeatedly performing cleaning operations during joins and improve query performance.

### Staging Directory Structure

```text
models/
└── staging/
    ├── _sources.yml
    ├── _staging.yml
    ├── stg_claim_payments.sql
    ├── stg_claims.sql
    ├── stg_policyholders.sql
    └── stg_postcodes.sql
```

### Claims Summary Mart

The `claims_summary` mart combines the relevant staging models and applies the business rules established in Week 3.
The final table provides an analytics-ready dataset for insurance claims analysis.

### dbt Model Lineage

```mermaid
flowchart LR
    A[Raw Claims] --> E[stg_claims]
    B[Raw Claim Payments] --> F[stg_claim_payments]
    C[Raw Policyholders] --> G[stg_policyholders]
    D[Raw Postcodes] --> H[stg_postcodes]
    E --> I[claims_summary]
    F --> I
    G --> I
    H --> I
```

The lineage graph illustrates how raw data is transformed through the staging layer before being combined into the final claims summary mart.

## Data Quality and Testing

Data quality tests are defined in `_staging.yml` and `_marts.yml` to ensure the reliability, consistency and integrity of the transformed data.

### Staging Tests

The following tests are defined in `_staging.yml`:

| Model | Column | Tests |
|---|---|---|
| `stg_claims` | `claim_id` | Unique, not null |
| `stg_claims` | `policy_id` | Relationships |
| `stg_claim_payments` | `payment_id` | Unique, not null |
| `stg_policyholders` | `policy_id` | Unique, not null |
| `stg_postcodes` | `postcode` | Unique, not null |

### Mart Tests

The `claims_summary` mart contains one row per valid claim, joined to its policy and location, with payment and timing metrics.
The following tests are defined in `_marts.yml`:

| Column | Tests |
|---|---|
| `claim_id` | Unique, not null |
| `policy_ref` | Not null |
| `peril` | Accepted values |
| `status` | Accepted values |
| `total_paid` | Not null |

The accepted peril values are:
- Escape of water
- Storm
- Flood
- Theft
- Fire
- Accidental damage
- Subsidence

The accepted claim status values are:
- Open
- Settled
- Declined
- Closed
- Reopened

### Purpose of the Tests

- `unique`: Prevents duplicate identifiers.
- `not_null`: Ensures required fields are populated.
- `relationships`: Checks that claim policy IDs exist in the policyholder staging model.
- `accepted_values`: Ensures categorical values conform to the agreed business rules.

### Orphan Claims

Some claims reference policies that are missing from the policyholder export. These are known as orphan claims.
The relationship test between `stg_claims` and `stg_policyholders` is configured with `severity: warn`.
This allows the pipeline to continue running while highlighting a known data quality issue for further investigation.

### Running the Tests

The pipeline contains 15 dbt data quality tests across the staging and mart layers.
The models and their associated tests can be executed using:

```bash
dbt build --profiles-dir .
```

This command is also executed automatically through the `dbt_build` task in the Airflow DAG

## How to Run the Pipeline

### 1. Clone the Repository

Clone the project repository into the Airflow and dbt sandbox.

```bash
git clone https://github.com/Amoshb/insurecraft_w5_g3.git
cd insurecraft_w5_g3
```

Switch to the team's completed project branch if required.

### 2. Configure the Environment

Ensure the database connection settings are configured correctly.
Configure:

- The Week 5 target database schema.
- The Week 3 reconciliation schema using `RECONCILE_SCHEMA`.
- The database connection credentials.
- The required source data files.

Database credentials and sensitive configuration values must not be committed to GitHub.

### 3. Run the Airflow DAG

1. Open the Airflow interface.
2. Locate the InsureCraft ELT DAG.
3. Unpause the DAG if necessary.
4. Trigger a new DAG run.
5. Monitor the tasks using the Grid or Graph view.
6. Confirm that all tasks complete successfully.

The DAG automatically performs extraction, loading, transformation, testing and reconciliation.

### 4. Run dbt Independently

Navigate to the dbt project directory and run:

```bash
dbt build --profiles-dir .
```

This command builds the dbt models and executes the configured data quality tests.

### 5. Generate dbt Documentation

Run the following command from the dbt project directory:

```bash
dbt docs generate --profiles-dir .
```

To view the generated documentation, run:

```bash
dbt docs serve --profiles-dir .
```

The dbt documentation and lineage graph provide visibility into model dependencies and how data flows from the raw tables to the final `claims_summary` mart.

### 6. Debug the Pipeline Locally

Individual pipeline steps can be investigated outside Airflow using:

```bash
python run_local.py
```

This allows issues to be investigated without triggering the entire DAG.

## Reconciliation

The `reconcile_task` compares the Week 5 `claims_summary` output against the Week 3 output using the configured `RECONCILE_SCHEMA`.
The purpose of reconciliation is to ensure that changing from ETL to ELT has not introduced unintended changes to the business logic or final results.
Reconciliation helps validate the consistency and reliability of the redesigned pipeline.
Any differences between the two outputs must be investigated and explained.
