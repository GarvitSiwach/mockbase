# MockBase

**Generate realistic data. Preserve relationships.**

![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Coverage](https://img.shields.io/badge/Coverage-96.02%25-brightgreen)
![Tests](https://img.shields.io/badge/Tests-57%20Passed-success)
![Version](https://img.shields.io/badge/Version-0.2.0-orange)
[![MockBase CI](https://github.com/GarvitSiwach/mockbase/actions/workflows/tests.yml/badge.svg)](https://github.com/GarvitSiwach/mockbase/actions/workflows/tests.yml)

## Overview

MockBase is a Python-based command-line application that
generates synthetic relational datasets for software
development, database testing and quality assurance.

It automatically inspects SQLite database schemas, identifies
table dependencies and generates synthetic records while
preserving supported database relationships.

Developers can generate reproducible datasets without manually
creating thousands of test records.

## Features

- Automatic database schema inspection
- Primary and foreign key detection
- Dependency resolution using topological sorting
- Dynamic synthetic data generation
- Referential integrity validation
- Database constraint validation
- Reproducible generation using random seeds
- Configurable batch processing
- Memory-efficient generation
- Interactive command-line interface
- JSON, CSV and SQL exports
- Automated testing and continuous integration

## Performance

Local generation benchmarks using Python 3.12 on an
Apple Silicon MacBook Air.

| Records | Execution Time | Peak Memory |
|---------|----------------|-------------|
| 1,000 | 0.037 s | 0.28 MiB |
| 10,000 | 0.386 s | 1.26 MiB |
| 50,000 | 1.933 s | 4.69 MiB |
| 100,000 | 3.922 s | 8.98 MiB |

Batch processing reduced peak traced Python memory consumption
by 74.40% at 100,000 records.

Benchmarks measure generation only. Database validation and
file exports are excluded.

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Core application |
| SQLAlchemy | Database reflection and interaction |
| SQLite | Relational database |
| Faker | Synthetic data generation |
| Typer | Command-line interface |
| Rich | Terminal formatting and progress bars |
| Pytest | Automated testing |
| GitHub Actions | Continuous integration |

## Installation

Requires Python 3.12 or later.

```bash
git clone https://github.com/GarvitSiwach/mockbase.git
cd mockbase
```

Create a virtual environment.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

Install MockBase.

```bash
python -m pip install -e .
```

Verify installation.

```bash
mockbase --version
```

## Quick Start

Create the sample e-commerce database.

```bash
python setup_database.py
```

Inspect the database schema.

```bash
mockbase inspect
```

Display table relationships.

```bash
mockbase dependencies
```

Generate synthetic data.

```bash
mockbase generate --users 100 --products 200 --orders 500
```

## Generated Output

Generated datasets are automatically saved inside
the `exports/` directory.

```text
exports/
└── dataset_YYYYMMDD_HHMMSS_microseconds/
    ├── dataset.json
    ├── dataset.sql
    └── csv/
        ├── users.csv
        ├── products.csv
        └── orders.csv
```

MockBase validates generated records using a temporary
database without modifying your original database.

## CLI Usage

### Display help

```bash
mockbase --help
```

### Generate 1,000 records per table

```bash
mockbase generate --rows 1000
```

### Generate CSV files

```bash
mockbase generate --rows 5000 --format csv
```

### Generate reproducible datasets

```bash
mockbase generate --rows 1000 --seed 42
```

### Configure batch size

```bash
mockbase generate --rows 10000 --batch-size 500
```

### Specify individual table counts

```bash
mockbase generate \
  --table users=100 \
  --table products=200 \
  --table orders=500
```

### Use an existing SQLite database

```bash
mockbase inspect --database hospital.db
```

```bash
mockbase generate \
  --database hospital.db \
  --table doctors=100 \
  --table patients=500 \
  --table appointments=2000
```

### Interactive mode

```bash
mockbase generate --interactive
```

### Validate generated data without exporting

```bash
mockbase validate --rows 1000
```

## Architecture

```mermaid
flowchart TD
    A[CLI] --> B[Database Inspector]
    B --> C[Dependency Resolver]
    C --> D[Data Generator]
    D --> E[Batch Processing]
    E --> F[Constraint Validation]
    F --> G[Export Engine]
    G --> H[JSON]
    G --> I[CSV]
    G --> J[SQL]
```

## Dependency Resolution

MockBase uses Kahn's algorithm to determine a valid
generation order for related database tables.

For example, users and products must be generated before
orders referencing them.

```mermaid
flowchart TD
    A[Users] --> C[Orders]
    B[Products] --> C
```

The dependency resolution algorithm has O(V + E) time
complexity, where V represents tables and E represents
dependency edges.

## Project Structure

```text
mockbase/
├── mockbase/
│   ├── __init__.py
│   ├── cli.py
│   ├── database.py
│   ├── dependency.py
│   ├── dynamic_generator.py
│   ├── exporter.py
│   ├── generator.py
│   ├── relational.py
│   └── validator.py
├── tests/
├── .github/
│   └── workflows/
│       └── tests.yml
├── benchmark.py
├── benchmark_optimized.py
├── setup_database.py
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Testing

Install development dependencies.

```bash
python -m pip install -e ".[dev]"
python -m pip install pytest-cov
```

Run automated tests.

```bash
python -m pytest -v
```

Generate a coverage report.

```bash
python -m pytest --cov=mockbase --cov-report=html
```

### Test Results

| Metric | Result |
|--------|--------|
| Automated tests | 57 |
| Passing tests | 57 |
| Statement coverage | 96.02% |
| Minimum CI coverage | 90% |

GitHub Actions automatically runs the test suite on
Python 3.12 and 3.13 for pushes and pull requests
targeting the main branch.

## Limitations

- Currently supports SQLite databases.
- Circular table dependencies are detected and rejected.
- Generic generation supports common column types.
- Arbitrary business rules require custom generation logic.
- Some unique constraints may require additional generation rules.
- SQL exports require an existing compatible database schema.

## Future Improvements

- PostgreSQL and MySQL support
- Custom field generation rules
- Advanced constraint-aware generation
- Circular dependency handling
- PyPI distribution

## Author

**Garvit Siwach**

- GitHub: [GarvitSiwach](https://github.com/GarvitSiwach)
- LinkedIn: [Garvit Siwach](https://www.linkedin.com/in/garvit-siwach/)