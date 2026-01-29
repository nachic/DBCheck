"""
Column name inference for automatic data quality rule detection.
Detects common patterns in column names and applies appropriate validation.
"""

import re
from typing import Optional, Dict, Any, Callable


# Phone number patterns
PHONE_PATTERNS = ['phone', 'tel', 'telephone', 'mobile', 'cell', 'contact']
PHONE_REGEX = re.compile(r'^\d{3}-\d{3}-\d{4}$|^\d{10}$')

# Email patterns
EMAIL_PATTERNS = ['email', 'e_mail', 'mail', 'e-mail']
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

# Date patterns
DATE_PATTERNS = ['date', 'created_at', 'updated_at', 'timestamp', 'time', 'dob', 'birthdate']
DATE_FORMAT = '%Y-%m-%d'

# Age patterns
AGE_PATTERNS = ['age', 'years', 'year']
AGE_MIN = 0
AGE_MAX = 120

# Price patterns
PRICE_PATTERNS = ['price', 'cost', 'amount', 'total', 'salary', 'wage', 'fee']
PRICE_MIN = 0
PRICE_MAX = 1000000


def normalize_column_name(column_name: str) -> str:
    """Normalize column name for pattern matching."""
    return column_name.lower().replace('_', '').replace('-', '')


def infer_column_type(column_name: str) -> Optional[str]:
    """
    Infer the data type/validation rule based on column name.
    
    Args:
        column_name: Name of the column
    
    Returns:
        Inferred type: 'phone', 'email', 'date', 'age', 'price', or None
    """
    normalized = normalize_column_name(column_name)
    
    # Check phone patterns
    for pattern in PHONE_PATTERNS:
        if pattern in normalized:
            return 'phone'
    
    # Check email patterns
    for pattern in EMAIL_PATTERNS:
        if pattern in normalized:
            return 'email'
    
    # Check date patterns
    for pattern in DATE_PATTERNS:
        if pattern in normalized:
            return 'date'
    
    # Check age patterns
    for pattern in AGE_PATTERNS:
        if pattern in normalized:
            return 'age'
    
    # Check price patterns
    for pattern in PRICE_PATTERNS:
        if pattern in normalized:
            return 'price'
    
    return None


def get_validation_function(column_type: str) -> Optional[Callable[[Any], bool]]:
    """
    Get validation function for a given column type.
    
    Args:
        column_type: Type of column ('phone', 'email', 'date', 'age', 'price')
    
    Returns:
        Validation function or None
    """
    if column_type == 'phone':
        return validate_phone
    elif column_type == 'email':
        return validate_email
    elif column_type == 'date':
        return validate_date
    elif column_type == 'age':
        return validate_age
    elif column_type == 'price':
        return validate_price
    
    return None


def validate_phone(value: Any) -> bool:
    """Validate phone number format."""
    if value is None:
        return False
    value_str = str(value).strip()
    if not value_str:
        return False
    return bool(PHONE_REGEX.match(value_str))


def validate_email(value: Any) -> bool:
    """Validate email format."""
    if value is None:
        return False
    value_str = str(value).strip()
    if not value_str:
        return False
    return bool(EMAIL_REGEX.match(value_str))


def validate_date(value: Any) -> bool:
    """Validate date format (YYYY-MM-DD)."""
    if value is None:
        return False
    value_str = str(value).strip()
    if not value_str:
        return False
    
    try:
        from datetime import datetime
        datetime.strptime(value_str, DATE_FORMAT)
        return True
    except (ValueError, TypeError):
        return False


def validate_age(value: Any) -> bool:
    """Validate age range."""
    if value is None:
        return False
    
    try:
        age = int(value)
        return AGE_MIN <= age <= AGE_MAX
    except (ValueError, TypeError):
        return False


def validate_price(value: Any) -> bool:
    """Validate price range."""
    if value is None:
        return False
    
    try:
        price = float(value)
        return PRICE_MIN <= price <= PRICE_MAX
    except (ValueError, TypeError):
        return False


def get_inferred_rule_config(column_name: str) -> Optional[Dict[str, Any]]:
    """
    Get rule configuration for an inferred column type.
    
    Args:
        column_name: Name of the column
    
    Returns:
        Rule configuration dictionary or None
    """
    column_type = infer_column_type(column_name)
    
    if not column_type:
        return None
    
    config = {'rule_type': 'inferred', 'inferred_type': column_type}
    
    if column_type == 'phone':
        config['pattern'] = PHONE_REGEX.pattern
    elif column_type == 'email':
        config['pattern'] = EMAIL_REGEX.pattern
    elif column_type == 'date':
        config['format'] = DATE_FORMAT
    elif column_type == 'age':
        config['min'] = AGE_MIN
        config['max'] = AGE_MAX
    elif column_type == 'price':
        config['min'] = PRICE_MIN
        config['max'] = PRICE_MAX
    
    return config
