"""
Normalization analyzer that checks database tables for 1NF, 2NF, and 3NF compliance.
"""

import sqlite3
from typing import Dict, List, Any, Optional, Set, Tuple


def analyze_1nf(cursor: sqlite3.Cursor, table_name: str) -> Dict[str, Any]:
    """
    Analyze table for 1NF compliance (atomic values, no repeating groups).
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
    
    Returns:
        Dictionary with 1NF analysis results
    """
    violations = []
    suggestions = []
    
    # Get table schema
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    column_names = [col[1] for col in columns_info]
    column_types = {col[1]: col[2] for col in columns_info}
    
    # Check for repeating groups (comma-separated values, JSON-like structures)
    for column_name, column_type in column_types.items():
        if column_type.upper() == 'TEXT':
            # Sample some values to check for repeating groups
            try:
                cursor.execute(f"SELECT DISTINCT {column_name} FROM {table_name} WHERE {column_name} IS NOT NULL LIMIT 100")
                sample_values = cursor.fetchall()
                
                for (value,) in sample_values:
                    if value and isinstance(value, str):
                        # Check for comma-separated values (common repeating group pattern)
                        if ',' in value and len(value.split(',')) > 1:
                            violations.append({
                                'type': 'repeating_group',
                                'column': column_name,
                                'example': value[:50] + '...' if len(value) > 50 else value,
                                'description': f"Column '{column_name}' contains comma-separated values (repeating group)"
                            })
                            suggestions.append({
                                'type': '1NF',
                                'column': column_name,
                                'suggestion': f"Create a separate table for {column_name} values and use a junction table"
                            })
                            break  # Found violation, no need to check more
            except sqlite3.Error:
                pass
    
    # Check for non-atomic values (multiple values in single cell)
    # This is similar to repeating groups but we check for other patterns
    for column_name in column_names:
        if column_types.get(column_name, '').upper() == 'TEXT':
            try:
                cursor.execute(f"SELECT {column_name} FROM {table_name} WHERE {column_name} LIKE '%;%' OR {column_name} LIKE '%|%' LIMIT 1")
                if cursor.fetchone():
                    violations.append({
                        'type': 'non_atomic',
                        'column': column_name,
                        'description': f"Column '{column_name}' may contain non-atomic values"
                    })
            except sqlite3.Error:
                pass
    
    score = 100.0 if len(violations) == 0 else max(0.0, 100.0 - (len(violations) * 20.0))
    
    return {
        'score': round(score, 2),
        'compliant': len(violations) == 0,
        'violations': violations,
        'suggestions': suggestions
    }


def get_primary_keys(cursor: sqlite3.Cursor, table_name: str) -> List[str]:
    """Get primary key columns for a table."""
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    pk_columns = [col[1] for col in columns_info if col[5] == 1]  # col[5] is pk flag
    
    # If no explicit PK, check for UNIQUE constraints or use rowid
    if not pk_columns:
        # Try to find unique constraints
        cursor.execute(f"PRAGMA index_list({table_name})")
        indexes = cursor.fetchall()
        for index in indexes:
            if index[2] == 1:  # unique index
                cursor.execute(f"PRAGMA index_info({index[1]})")
                index_info = cursor.fetchall()
                if index_info:
                    pk_columns = [col[2] for col in index_info]
                    break
    
    return pk_columns


def analyze_2nf(cursor: sqlite3.Cursor, table_name: str) -> Dict[str, Any]:
    """
    Analyze table for 2NF compliance (no partial dependencies).
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
    
    Returns:
        Dictionary with 2NF analysis results
    """
    violations = []
    suggestions = []
    
    # Get primary keys
    pk_columns = get_primary_keys(cursor, table_name)
    
    # 2NF only applies if there's a composite primary key
    if len(pk_columns) < 2:
        return {
            'score': 100.0,
            'compliant': True,
            'violations': [],
            'suggestions': [],
            'note': '2NF analysis not applicable (no composite primary key)'
        }
    
    # Get all columns
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    all_columns = [col[1] for col in columns_info]
    non_key_columns = [col for col in all_columns if col not in pk_columns]
    
    # Check for partial dependencies
    # A partial dependency exists when a non-key attribute depends on only part of the composite key
    # This is a heuristic check - we look for columns that might depend on a single PK column
    
    # Sample data to detect patterns
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 100")
        sample_data = cursor.fetchall()
        
        if sample_data:
            # Check if any non-key column has values that correlate with only one PK column
            for non_key_col in non_key_columns:
                non_key_idx = all_columns.index(non_key_col)
                
                # Check if values in non_key_col are determined by a single PK column
                for pk_col in pk_columns:
                    pk_idx = all_columns.index(pk_col)
                    
                    # Group by the single PK column and check if non_key_col values are consistent
                    pk_to_nonkey = {}
                    for row in sample_data:
                        pk_val = row[pk_idx]
                        nonkey_val = row[non_key_idx]
                        
                        if pk_val not in pk_to_nonkey:
                            pk_to_nonkey[pk_val] = set()
                        pk_to_nonkey[pk_val].add(nonkey_val)
                    
                    # If each PK value maps to a single non-key value, it's a partial dependency
                    if all(len(vals) == 1 for vals in pk_to_nonkey.values()) and len(pk_to_nonkey) > 1:
                        violations.append({
                            'type': 'partial_dependency',
                            'primary_key': pk_col,
                            'dependent_column': non_key_col,
                            'description': f"Column '{non_key_col}' depends only on '{pk_col}' (partial dependency)"
                        })
                        suggestions.append({
                            'type': '2NF',
                            'suggestion': f"Move '{non_key_col}' to a separate table with '{pk_col}' as primary key"
                        })
                        break
    except sqlite3.Error as e:
        pass
    
    score = 100.0 if len(violations) == 0 else max(0.0, 100.0 - (len(violations) * 25.0))
    
    return {
        'score': round(score, 2),
        'compliant': len(violations) == 0,
        'violations': violations,
        'suggestions': suggestions
    }


def analyze_3nf(cursor: sqlite3.Cursor, table_name: str) -> Dict[str, Any]:
    """
    Analyze table for 3NF compliance (no transitive dependencies).
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
    
    Returns:
        Dictionary with 3NF analysis results
    """
    violations = []
    suggestions = []
    
    # Get primary keys
    pk_columns = get_primary_keys(cursor, table_name)
    
    # Get all columns
    cursor.execute(f"PRAGMA table_info({table_name})")
    columns_info = cursor.fetchall()
    all_columns = [col[1] for col in columns_info]
    non_key_columns = [col for col in all_columns if col not in pk_columns]
    
    # Check for transitive dependencies
    # A transitive dependency: PK -> A -> B where A is not a key
    # We look for patterns where multiple columns seem to depend on a non-key column
    
    try:
        cursor.execute(f"SELECT * FROM {table_name} LIMIT 100")
        sample_data = cursor.fetchall()
        
        if sample_data and len(non_key_columns) >= 2:
            # Check each non-key column as potential intermediate
            for intermediate_col in non_key_columns:
                intermediate_idx = all_columns.index(intermediate_col)
                
                # Check if other non-key columns depend on this intermediate column
                for dependent_col in non_key_columns:
                    if dependent_col == intermediate_col:
                        continue
                    
                    dependent_idx = all_columns.index(dependent_col)
                    
                    # Group by intermediate column and check if dependent column values are consistent
                    intermediate_to_dependent = {}
                    for row in sample_data:
                        intermediate_val = row[intermediate_idx]
                        dependent_val = row[dependent_idx]
                        
                        if intermediate_val is not None:
                            if intermediate_val not in intermediate_to_dependent:
                                intermediate_to_dependent[intermediate_val] = set()
                            intermediate_to_dependent[intermediate_val].add(dependent_val)
                    
                    # If each intermediate value maps to a single dependent value, it's a transitive dependency
                    if all(len(vals) == 1 for vals in intermediate_to_dependent.values()) and len(intermediate_to_dependent) > 1:
                        # Check if intermediate column name suggests it's a foreign key (e.g., ends with _id)
                        is_likely_fk = intermediate_col.lower().endswith('_id') or 'id' in intermediate_col.lower()
                        
                        violations.append({
                            'type': 'transitive_dependency',
                            'intermediate_column': intermediate_col,
                            'dependent_column': dependent_col,
                            'description': f"Column '{dependent_col}' depends on '{intermediate_col}' (transitive dependency)"
                        })
                        suggestions.append({
                            'type': '3NF',
                            'suggestion': f"Move '{dependent_col}' to a separate table with '{intermediate_col}' as primary key"
                        })
                        break
    except sqlite3.Error:
        pass
    
    score = 100.0 if len(violations) == 0 else max(0.0, 100.0 - (len(violations) * 25.0))
    
    return {
        'score': round(score, 2),
        'compliant': len(violations) == 0,
        'violations': violations,
        'suggestions': suggestions
    }


def analyze_table_normalization(cursor: sqlite3.Cursor, table_name: str) -> Dict[str, Any]:
    """
    Analyze a table for all normalization levels.
    
    Args:
        cursor: SQLite cursor
        table_name: Name of the table
    
    Returns:
        Dictionary with normalization analysis results
    """
    nf1_result = analyze_1nf(cursor, table_name)
    nf2_result = analyze_2nf(cursor, table_name)
    nf3_result = analyze_3nf(cursor, table_name)
    
    # Calculate overall normalization score
    # Weighted: 1NF: 30%, 2NF: 35%, 3NF: 35%
    overall_score = (
        nf1_result['score'] * 0.30 +
        nf2_result['score'] * 0.35 +
        nf3_result['score'] * 0.35
    )
    
    all_violations = nf1_result['violations'] + nf2_result['violations'] + nf3_result['violations']
    all_suggestions = nf1_result['suggestions'] + nf2_result['suggestions'] + nf3_result['suggestions']
    
    return {
        'table': table_name,
        'overall_score': round(overall_score, 2),
        '1NF': nf1_result,
        '2NF': nf2_result,
        '3NF': nf3_result,
        'all_violations': all_violations,
        'all_suggestions': all_suggestions
    }


def analyze_database_normalization(db_path: str) -> Dict[str, Any]:
    """
    Analyze entire database for normalization compliance.
    
    Args:
        db_path: Path to SQLite database
    
    Returns:
        Dictionary with database normalization analysis results
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    table_results = []
    total_score = 0.0
    
    for table_name in tables:
        table_result = analyze_table_normalization(cursor, table_name)
        table_results.append(table_result)
        total_score += table_result['overall_score']
    
    # Calculate average normalization score
    avg_score = total_score / len(tables) if tables else 0.0
    
    conn.close()
    
    return {
        'database': db_path,
        'overall_score': round(avg_score, 2),
        'tables': table_results
    }
