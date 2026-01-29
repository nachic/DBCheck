"""
Data quality checker that validates data based on rules and calculates quality scores.
"""

import sqlite3
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from yaml_parser import parse_config, should_check_table, should_check_column, get_column_config
from column_inference import infer_column_type, get_validation_function, get_inferred_rule_config


def validate_value(value: Any, rule_config: Dict[str, Any]) -> bool:
    """
    Validate a single value based on rule configuration.
    
    Args:
        value: Value to validate
        rule_config: Rule configuration dictionary
    
    Returns:
        True if value is valid, False otherwise
    """
    rule_type = rule_config.get('rule_type')
    
    if rule_type == 'regex':
        pattern = rule_config.get('pattern', '')
        if value is None:
            return False
        return bool(re.match(pattern, str(value)))
    
    elif rule_type == 'range':
        try:
            num_value = float(value) if value is not None else None
            if num_value is None:
                return False
            min_val = rule_config.get('min')
            max_val = rule_config.get('max')
            if min_val is not None and num_value < min_val:
                return False
            if max_val is not None and num_value > max_val:
                return False
            return True
        except (ValueError, TypeError):
            return False
    
    elif rule_type == 'date_format':
        date_format = rule_config.get('format', '%Y-%m-%d')
        if value is None:
            return False
        try:
            datetime.strptime(str(value), date_format)
            return True
        except (ValueError, TypeError):
            return False
    
    elif rule_type == 'inferred':
        inferred_type = rule_config.get('inferred_type')
        if inferred_type:
            validation_func = get_validation_function(inferred_type)
            if validation_func:
                return validation_func(value)
        return True  # If no inference, assume valid
    
    return True  # Default: assume valid if no rule


def check_column_quality(
    cursor: sqlite3.Cursor,
    table_name: str,
    column_name: str,
    rule_config: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Check data quality for a specific column.
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
        column_name: Name of the column
        rule_config: Optional rule configuration
    
    Returns:
        Dictionary with quality metrics
    """
    # Get all values from the column
    try:
        cursor.execute(f"SELECT {column_name} FROM {table_name}")
        rows = cursor.fetchall()
        values = [row[0] for row in rows]
    except sqlite3.Error as e:
        return {
            'column': column_name,
            'error': str(e),
            'validity': 0.0,
            'completeness': 0.0,
            'uniqueness': 0.0,
            'quality_score': 0.0,
            'total_rows': 0,
            'valid_rows': 0,
            'null_rows': 0,
            'unique_rows': 0
        }
    
    total_rows = len(values)
    
    if total_rows == 0:
        return {
            'column': column_name,
            'validity': 0.0,
            'completeness': 0.0,
            'uniqueness': 0.0,
            'quality_score': 0.0,
            'total_rows': 0,
            'valid_rows': 0,
            'null_rows': 0,
            'unique_rows': 0
        }
    
    # Determine rule config
    if not rule_config:
        inferred_type = infer_column_type(column_name)
        if inferred_type:
            rule_config = get_inferred_rule_config(column_name)
        else:
            rule_config = {'rule_type': 'none'}  # No validation
    
    # Calculate metrics
    valid_rows = 0
    null_rows = 0
    non_null_values = []
    
    for value in values:
        if value is None:
            null_rows += 1
        else:
            non_null_values.append(value)
            if rule_config.get('rule_type') != 'none':
                if validate_value(value, rule_config):
                    valid_rows += 1
            else:
                valid_rows += 1  # No rule means all non-null are valid
    
    # Completeness: non-null / total
    completeness = (total_rows - null_rows) / total_rows if total_rows > 0 else 0.0
    
    # Validity: valid / total (only for non-null values if rule exists)
    if rule_config.get('rule_type') != 'none':
        validity = valid_rows / total_rows if total_rows > 0 else 0.0
    else:
        validity = completeness  # If no rule, validity = completeness
    
    # Uniqueness: unique / total
    unique_values = set(non_null_values)
    unique_rows = len(unique_values)
    uniqueness = unique_rows / total_rows if total_rows > 0 else 0.0
    
    # Quality score: weighted average
    # validity * 0.4 + completeness * 0.3 + uniqueness * 0.3
    quality_score = (validity * 0.4) + (completeness * 0.3) + (uniqueness * 0.3)
    
    return {
        'column': column_name,
        'validity': round(validity, 4),
        'completeness': round(completeness, 4),
        'uniqueness': round(uniqueness, 4),
        'quality_score': round(quality_score, 4),
        'total_rows': total_rows,
        'valid_rows': valid_rows,
        'null_rows': null_rows,
        'unique_rows': unique_rows,
        'rule_type': rule_config.get('rule_type', 'none')
    }


def check_table_quality(
    cursor: sqlite3.Cursor,
    table_name: str,
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Check data quality for all columns in a table.
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
        config: Configuration dictionary
    
    Returns:
        Dictionary with table quality metrics
    """
    # Get all columns in the table
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    column_names = [col[1] for col in columns_info]
    
    column_results = []
    total_quality_score = 0.0
    checked_columns = 0
    
    for column_name in column_names:
        # Check if column should be checked
        if not should_check_column(config, table_name, column_name):
            continue
        
        # Get column rule config
        column_config = get_column_config(config, table_name, column_name)
        
        # Check column quality
        column_result = check_column_quality(cursor, table_name, column_name, column_config)
        column_results.append(column_result)
        
        if column_result.get('quality_score') is not None:
            total_quality_score += column_result['quality_score']
            checked_columns += 1
    
    # Calculate table quality score (average of column scores)
    table_quality_score = total_quality_score / checked_columns if checked_columns > 0 else 0.0
    
    return {
        'table': table_name,
        'quality_score': round(table_quality_score, 4),
        'columns': column_results,
        'total_columns': len(column_names),
        'checked_columns': checked_columns
    }


def check_database_quality(
    db_path: str,
    config_path: Optional[str] = None
) -> Dict[str, Any]:
    """
    Check data quality for entire database.
    
    Args:
        db_path: Path to SQLite database
        config_path: Optional path to YAML configuration file
    
    Returns:
        Dictionary with database quality metrics
    """
    # Parse configuration
    config = parse_config(config_path)
    
    # Connect to database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    table_results = []
    total_quality_score = 0.0
    checked_tables = 0
    
    for table_name in tables:
        # Check if table should be checked
        if not should_check_table(config, table_name):
            continue
        
        # Check table quality
        table_result = check_table_quality(cursor, table_name, config)
        table_results.append(table_result)
        
        if table_result.get('quality_score') is not None:
            total_quality_score += table_result['quality_score']
            checked_tables += 1
    
    # Calculate database quality score (weighted average of table scores)
    # For simplicity, equal weight for all tables
    database_quality_score = total_quality_score / checked_tables if checked_tables > 0 else 0.0
    
    conn.close()
    
    return {
        'database': db_path,
        'quality_score': round(database_quality_score, 4),
        'tables': table_results,
        'total_tables': len(tables),
        'checked_tables': checked_tables
    }
