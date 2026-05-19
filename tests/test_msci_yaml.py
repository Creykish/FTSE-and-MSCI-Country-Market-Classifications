"""
Test suite for MSCI region YAML files.
Validates structure, referential integrity, and mutual exclusivity.
"""
import yaml
import pytest
from pathlib import Path


# Fixture to get all MSCI YAML files
@pytest.fixture(scope="module")
def msci_yaml_files():
    """Get all MSCI YAML files from the snapshots directory."""
    msci_dir = Path(__file__).parent.parent / "MSCI" / "snapshots"
    yaml_files = list(msci_dir.glob("regions *.yaml"))
    assert len(yaml_files) > 0, "No MSCI YAML files found"
    return sorted(yaml_files)


# Parametrized fixture to load each YAML file
@pytest.fixture
def yaml_file(request):
    """Parametrized fixture that provides each YAML file path."""
    return request.param


@pytest.fixture
def yaml_data(yaml_file):
    """Load and parse a YAML file."""
    with open(yaml_file, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


@pytest.fixture
def countries_set(yaml_data):
    """Get the set of all country names from the YAML."""
    return set(yaml_data['countries'].keys())


@pytest.fixture
def regions_by_type(yaml_data):
    """Group regions by their type."""
    regions = {}
    for region in yaml_data['regions']:
        region_type = region['type']
        if region_type not in regions:
            regions[region_type] = []
        regions[region_type].append(region)
    return regions


class TestReferentialIntegrity:
    """Test that all country references are valid."""

    def test_all_region_countries_exist(self, yaml_data, countries_set, yaml_file):
        """Test that all countries in regions are defined in the countries dictionary."""
        for region in yaml_data['regions']:
            for country in region['countries']:
                assert country in countries_set, (
                    f"Country '{country}' in region '{region['name']}' "
                    f"is not defined in countries dictionary ({yaml_file.name})"
                )

    def test_all_country_codes_are_valid(self, yaml_data, yaml_file):
        """Test that all country codes are exactly 3 uppercase letters."""
        for country, code in yaml_data['countries'].items():
            assert isinstance(code, str), (
                f"Country code for '{country}' must be a string ({yaml_file.name})"
            )
            assert len(code) == 3, (
                f"Country code '{code}' for '{country}' must be exactly 3 characters ({yaml_file.name})"
            )
            assert code.isupper(), (
                f"Country code '{code}' for '{country}' must be uppercase ({yaml_file.name})"
            )
            assert code.isalpha(), (
                f"Country code '{code}' for '{country}' must contain only letters ({yaml_file.name})"
            )

    def test_country_codes_match_iso3166(self, yaml_data, iso3166_alpha3_codes, yaml_file):
        """Test that all country codes are valid ISO 3166-1 Alpha-3 codes."""
        for country, code in yaml_data['countries'].items():
            assert code in iso3166_alpha3_codes, (
                f"Country code '{code}' for '{country}' is not a valid "
                f"ISO 3166-1 Alpha-3 code ({yaml_file.name})"
            )


class TestMutualExclusivity:
    """Test that regions of the same type have no overlapping countries."""

    def test_regions_same_type_no_overlap(self, regions_by_type, yaml_file):
        """Test that regions of the same type have mutually exclusive country sets."""
        for region_type, regions in regions_by_type.items():
            if len(regions) <= 1:
                continue
            
            for i, region1 in enumerate(regions):
                for region2 in regions[i+1:]:
                    set1 = set(region1['countries'])
                    set2 = set(region2['countries'])
                    overlap = set1 & set2
                    assert len(overlap) == 0, (
                        f"Regions '{region1['name']}' and '{region2['name']}' "
                        f"of type '{region_type}' have overlapping countries: {overlap} ({yaml_file.name})"
                    )

class TestDataStructure:
    """Test the structure and format of the YAML data."""

    def test_yaml_has_required_keys(self, yaml_data, yaml_file):
        """Test that the YAML file has all required top-level keys."""
        required_keys = {'regions_as_of', 'provider', 'countries', 'regions'}
        assert required_keys.issubset(yaml_data.keys()), (
            f"YAML file missing required keys: {required_keys - yaml_data.keys()} ({yaml_file.name})"
        )

    def test_provider_is_msci(self, yaml_data, yaml_file):
        """Test that the provider field is set to MSCI."""
        assert yaml_data['provider'] == 'MSCI', (
            f"Provider should be 'MSCI', got '{yaml_data['provider']}' ({yaml_file.name})"
        )

    def test_region_names_are_unique(self, yaml_data, yaml_file):
        """Test that all region names are unique."""
        region_names = [region['name'] for region in yaml_data['regions']]
        duplicates = set([name for name in region_names if region_names.count(name) > 1])
        assert len(duplicates) == 0, (
            f"Duplicate region names found: {duplicates} ({yaml_file.name})"
        )

    def test_country_codes_are_unique(self, yaml_data, yaml_file):
        """Test that all country codes are unique."""
        country_codes = list(yaml_data['countries'].values())
        duplicates = set([code for code in country_codes if country_codes.count(code) > 1])
        assert len(duplicates) == 0, (
            f"Duplicate country codes found: {duplicates} ({yaml_file.name})"
        )

    def test_regions_have_required_fields(self, yaml_data, yaml_file):
        """Test that all regions have required fields."""
        required_fields = {'name', 'type', 'countries'}
        for region in yaml_data['regions']:
            assert required_fields.issubset(region.keys()), (
                f"Region '{region.get('name', 'unknown')}' missing required fields: "
                f"{required_fields - region.keys()} ({yaml_file.name})"
            )


class TestRegionTypes:
    """Test that the expected region types exist."""

    def test_has_geographic_regions(self, regions_by_type, yaml_file):
        """Test that there are geographic classification regions."""
        geographic_regions = regions_by_type.get('MSCI Geographic', [])
        assert len(geographic_regions) >= 3, (
            f"Expected at least 3 geographic regions (AMERICAS, EMEA, APAC), "
            f"found {len(geographic_regions)} ({yaml_file.name})"
        )

    def test_has_expected_geographic_names(self, yaml_data, yaml_file):
        """Test that core geographic classification names are present."""
        expected_geographies = {'AMERICAS', 'EMEA', 'APAC'}
        actual_geographies = {
            region['name'] for region in yaml_data['regions'] 
            if region['type'] == 'MSCI Geographic'
        }
        assert expected_geographies.issubset(actual_geographies), (
            f"Missing core geographic regions. "
            f"Expected at least: {expected_geographies}, Got: {actual_geographies} ({yaml_file.name})"
        )

    def test_has_market_classifications(self, regions_by_type, yaml_file):
        """Test that there are market classification regions."""
        market_regions = regions_by_type.get('MSCI Market', [])
        assert len(market_regions) >= 1, (
            f"Expected at least 1 market classification region, "
            f"found {len(market_regions)} ({yaml_file.name})"
        )

    def test_has_core_market_names(self, yaml_data, yaml_file):
        """Test that at least one of the core market classification names is present."""
        core_markets = {'DEVELOPED_MARKETS', 'EMERGING_MARKETS', 'FRONTIER_MARKETS'}
        actual_markets = {
            region['name'] for region in yaml_data['regions'] 
            if region['type'] == 'MSCI Market'
        }
        # At least one core market should be present
        assert len(actual_markets & core_markets) > 0, (
            f"No core market classifications found. "
            f"Expected at least one of: {core_markets}, Got: {actual_markets} ({yaml_file.name})"
        )

    def test_valid_region_types(self, yaml_data, yaml_file):
        """Test that all regions have valid type values."""
        valid_types = {'MSCI Geographic', 'MSCI Market'}
        for region in yaml_data['regions']:
            assert region['type'] in valid_types, (
                f"Region '{region['name']}' has invalid type '{region['type']}'. "
                f"Valid types are: {valid_types} ({yaml_file.name})"
            )


# Parametrize all test classes to run against each YAML file
def pytest_generate_tests(metafunc):
    """Generate tests for each MSCI YAML file."""
    if 'yaml_file' in metafunc.fixturenames:
        msci_dir = Path(metafunc.config.rootdir) / "MSCI" / "snapshots"
        yaml_files = sorted(msci_dir.glob("regions *.yaml"))
        metafunc.parametrize('yaml_file', yaml_files, ids=[f.name for f in yaml_files])
