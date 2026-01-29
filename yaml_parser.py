"""
YAML configuration parser for data quality checks.
Handles empty configs and extracts table/column rules.
"""

import yaml
from typing import Dict, Optional, Any
from pathlib import Path


def parse_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """
    Parse YAML configuration file.
    
    Args:
        config_path: Path to YAML config file. If None or empty, returns empty config.
    
    Returns:
        Dictionary containing configuration with structure:
        {
            'tables': {
                'table_name': {
                    'columns': {
                        'column_name': {
                            'rule_type': 'regex|range|date_format|inferred',
                            'pattern': '...',  # for regex
                            'min': 0, 'max': 100,  # for range
                            'format': '%Y-%m-%d',  # for date_format
                        }
                    }
                }
            }
        }
    """
    if not config_path or not Path(config_path).exists():
        return {'tables': {}}
    
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f) or {}
        
        # Ensure proper structure
        if 'tables' not in config:
            config['tables'] = {}
        
        return config
    except yaml.YAMLError as e:
        print(f"Error parsing YAML file: {e}")
        return {'tables': {}}
    except Exception as e:
        print(f"Error reading config file: {e}")
        return {'tables': {}}


def get_table_config(config: Dict[str, Any], table_name: str) -> Optional[Dict[str, Any]]:
    """
    Get configuration for a specific table.
    
    Args:
        config: Parsed configuration dictionary
        table_name: Name of the table
    
    Returns:
        Table configuration or None if not found
    """
    return config.get('tables', {}).get(table_name)


def get_column_config(config: Dict[str, Any], table_name: str, column_name: str) -> Optional[Dict[str, Any]]:
    """
    Get configuration for a specific column.
    
    Args:
        config: Parsed configuration dictionary
        table_name: Name of the table
        column_name: Name of the column
    
    Returns:
        Column configuration or None if not found
    """
    table_config = get_table_config(config, table_name)
    if not table_config:
        return None
    
    return table_config.get('columns', {}).get(column_name)


def should_check_table(config: Dict[str, Any], table_name: str) -> bool:
    """
    Check if a table should be analyzed.
    If config is empty, all tables should be checked.
    
    Args:
        config: Parsed configuration dictionary
        table_name: Name of the table
    
    Returns:
        True if table should be checked
    """
    tables = config.get('tables', {})
    
    # If config is empty, check all tables
    if not tables:
        return True
    
    # Otherwise, only check tables in config
    return table_name in tables


def should_check_column(config: Dict[str, Any], table_name: str, column_name: str) -> bool:
    """
    Check if a column should be analyzed.
    If table config is empty, all columns should be checked.
    
    Args:
        config: Parsed configuration dictionary
        table_name: Name of the table
        column_name: Name of the column
    
    Returns:
        True if column should be checked
    """
    table_config = get_table_config(config, table_name)
    
    # If table not in config, check all columns
    if not table_config:
        return True
    
    columns = table_config.get('columns', {})
    
    # If columns config is empty, check all columns
    if not columns:
        return True
    
    # Otherwise, only check columns in config
    return column_name in columns
