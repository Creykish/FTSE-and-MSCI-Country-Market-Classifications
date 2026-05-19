# Market Regions

This repository contains historical market region classifications from two major index providers: **FTSE** and **MSCI**. The data tracks how countries are classified into different market categories and geographic regions over time.

## What are Regions?

In the context of financial indices, **regions** are groupings of countries based on specific classification criteria. Each region is defined by:

- **Name**: The identifier for the region (e.g., `DEVELOPED_MARKETS`, `EMERGING_MARKETS`, `AMERICAS`, `EMEA`)
- **Type**: The classification system used (see Region Types below)
- **Countries**: The list of countries that belong to that region at a specific point in time

## Region Types

Regions are organized into different **types** to represent different classification systems. Within each type, regions are **mutually exclusive** - a country can only belong to one region per type at any given time.

### Why Multiple Types?

The same country may be classified differently depending on the perspective:
- **Market classification** (e.g., Developed, Emerging, Frontier) - categorizes countries by market maturity
- **Geographic classification** (e.g., Americas, EMEA, APAC) - categorizes countries by location

By maintaining separate types, you can:
1. View a country's classification from different perspectives simultaneously
2. Combine regions across different types to create composite views
3. Track how a country's market status evolves over time while its geographic classification remains constant

### Available Region Types

#### FTSE Russell
- **`market`**: Market development classifications
  - Developed Markets
  - Advanced Emerging Markets
  - Secondary Emerging Markets
  - Frontier Markets

#### MSCI
- **`MSCI Market`**: Market development classifications
  - Developed Markets
  - Emerging Markets
  - Frontier Markets
  - Advanced Frontier Markets
  - Standalone Markets

- **`MSCI Geographic`**: Geographic classifications
  - Americas
  - EMEA (Europe, Middle East, and Africa)
  - APAC (Asia Pacific)

## Repository Structure

```
.
├── FTSE/
│   ├── regions YYYY-MM-DD.yaml    # Historical FTSE region snapshots
│   └── Evidence/                   # Source PDFs and documentation
├── MSCI/
│   ├── regions.yaml                # Current MSCI regions
│   ├── create_snapshots.py         # Script to generate historical snapshots
│   ├── snapshots/
│   │   └── regions YYYY-MM-DD.yaml # Historical MSCI region snapshots
│   └── Evidence/                   # Source PDFs and documentation
├── tests/                          # YAML validation tests
├── regions_countries.csv           # Country reference data
└── wrangle.ipynb                   # Data analysis notebook
```

## Data Format

Each YAML file contains:

```yaml
regions_as_of: YYYY-MM-DD
provider: FTSE | MSCI

countries:
  Country Name: ISO_CODE
  # ...

regions:
  - name: REGION_NAME
    type: region_type
    countries:
      - Country Name
      - Country Name
      # ...
```

## Data Quality Notice

⚠️ **Important**: This data was extracted from PDF documents using AI-assisted tools. While efforts have been made to ensure accuracy, **errors may exist** in the classification data.

### Contributing

We welcome contributions to improve data accuracy! If you notice any errors or inconsistencies:

1. Fork this repository
2. Make your corrections (please include evidence/documentation in the PR description)
3. Submit a pull request

All contributions are appreciated and help make this resource more reliable for everyone.

## Usage Examples

### Tracking Market Reclassifications

View how a country's market status has changed over time by comparing snapshots:
- Poland: Added to FTSE Developed Markets in 2024
- Greece: Reclassified from Developed to Emerging by various providers

### Creating Composite Regions

Combine different region types to create custom groupings:
- "Developed Markets in APAC" = countries in both `DEVELOPED_MARKETS` (Market type) and `APAC` (Geographic type)
- "Emerging Markets excluding China" = `EMERGING_MARKETS` minus China

## Testing

Run the test suite to validate YAML structure and data integrity:

```bash
pytest tests/
```

## Requirements

See [requirements.txt](requirements.txt) for Python dependencies.

## License

Please refer to the original index provider documentation for usage rights and licensing of the classification data.
