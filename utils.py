def format_currency(value):
    """Formats value as Billion KRW (억원)"""
    return f"{value:,.1f} 억원"

def format_quantity(value):
    """Formats quantity with commas"""
    return f"{value:,.0f}"
