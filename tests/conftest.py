import pytest
import requests
import csv
from io import StringIO


@pytest.fixture(scope="session")
def iso3166_alpha3_codes():
    """
    Fetch ISO 3166-1 Alpha-3 country codes from the official dataset.
    
    Returns a dictionary mapping country Alpha-3 codes to their official names.
    Cached for the entire test session.
    """
    url = "https://raw.githubusercontent.com/datasets/country-codes/refs/heads/main/data/country-codes.csv"
    
    response = requests.get(url)
    response.raise_for_status()
    
    # Parse CSV
    csv_data = StringIO(response.text)
    reader = csv.DictReader(csv_data)
    
    # Extract Alpha-3 codes and official names
    codes = {}
    for row in reader:
        alpha3 = row.get('ISO3166-1-Alpha-3', '').strip()
        name = row.get('official_name_en', '').strip()
        
        if alpha3 and alpha3 != 'NULL':
            codes[alpha3] = name if name else row.get('CLDR display name', '').strip()
    
    return codes
