# SQLite Data Quality Checker

A Python application that analyzes SQLite databases for data quality issues and normalization problems. The tool reads configuration from YAML files and generates comprehensive HTML reports.

## Features

- **Data Quality Checks**: Validates data based on regex patterns, inferred rules, and custom validation logic
- **Column Name Inference**: Automatically detects and validates phone numbers, emails, dates, and other common data types
- **Normalization Analysis**: Analyzes database tables for 1NF, 2NF, and 3NF compliance
- **Comprehensive Reports**: Generates detailed HTML reports with quality scores and improvement suggestions
- **Flexible Configuration**: YAML-based configuration with intelligent defaults

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Generate Synthetic Test Database

```bash
python main.py generate-db --output test_database.db
```

### Run Quality Checks

```bash
python main.py check --db test_database.db --config config.yaml --output report.html
```

If no config file is provided, the tool will check all tables and columns using intelligent inference.

## Configuration

The `config.yaml` file allows you to specify:
- Tables and columns to check
- Custom validation rules (regex, ranges, date formats)
- Rule types: `regex`, `range`, `date_format`, `inferred`

See `config.yaml` for examples.

## Project Structure

- `main.py` - CLI entry point
- `db_generator.py` - Synthetic database creation
- `yaml_parser.py` - YAML configuration parsing
- `column_inference.py` - Column name pattern matching
- `quality_checker.py` - Data quality validation
- `normalization_analyzer.py` - Normalization analysis
- `report_generator.py` - HTML report generation
