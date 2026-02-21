from datetime import date
from dateutil import parser

def parse_date(date_str: str) -> date:
    return parser.parse(date_str).date()
