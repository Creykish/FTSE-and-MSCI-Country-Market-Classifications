"""
Test suite for FTSE region YAML files.
Validates structure, referential integrity, and mutual exclusivity.
"""
import pytest
import yaml
from pathlib import Path


# Fixture to get all FTSE YAML files
@pytest.fixture(scope="module")
def ftse_yaml_files():
    """Get all FTSE YAML files matching the pattern."""
    ftse_dir = Path(__file__).parent.parent / "FTSE"
    yaml_files = list(ftse_dir.glob("regions *.yaml"))
    assert len(yaml_files) > 0, "No FTSE YAML files found"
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

    def test_market_classification_complete(self, yaml_data, countries_set, regions_by_type, yaml_file):
        """Test that all countries are assigned to exactly one market classification."""
        market_regions = regions_by_type.get('market', [])
        
        # Get all countries assigned to market regions
        countries_in_markets = set()
        for region in market_regions:
            countries_in_markets.update(region['countries'])
        
        # All countries should be in exactly one market classification
        assert countries_in_markets == countries_set, (
            f"Countries not assigned to any market: {countries_set - countries_in_markets}, "
            f"Countries assigned but not defined: {countries_in_markets - countries_set} ({yaml_file.name})"
        )


class TestDataStructure:
    """Test the structure and format of the YAML data."""

    def test_yaml_has_required_keys(self, yaml_data, yaml_file):
        """Test that the YAML file has all required top-level keys."""
        required_keys = {'regions_as_of', 'provider', 'countries', 'regions'}
        assert required_keys.issubset(yaml_data.keys()), (
            f"YAML file missing required keys: {required_keys - yaml_data.keys()} ({yaml_file.name})"
        )

    def test_provider_is_ftse(self, yaml_data, yaml_file):
        """Test that the provider field is set to FTSE."""
        assert yaml_data['provider'] == 'FTSE', (
            f"Provider should be 'FTSE', got '{yaml_data['provider']}' ({yaml_file.name})"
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

    def test_has_four_market_classifications(self, regions_by_type, yaml_file):
        """Test that there are exactly 4 market classification regions."""
        market_regions = regions_by_type.get('market', [])
        assert len(market_regions) == 4, (
            f"Expected 4 market classification regions, found {len(market_regions)} ({yaml_file.name})"
        )

    def test_has_expected_market_names(self, yaml_data, yaml_file):
        """Test that all expected market classification names are present."""
        expected_markets = {
            'DEVELOPED_MARKETS',
            'ADVANCED_EMERGING_MARKETS',
            'SECONDARY_EMERGING_MARKETS',
            'FRONTIER_MARKETS'
        }
        actual_markets = {region['name'] for region in yaml_data['regions'] if region['type'] == 'market'}
        assert actual_markets == expected_markets, (
            f"Market classifications mismatch. Expected: {expected_markets}, Got: {actual_markets} ({yaml_file.name})"
        )


# Parametrize all test classes to run against each YAML file
def pytest_generate_tests(metafunc):
    """Generate tests for each FTSE YAML file."""
    if 'yaml_file' in metafunc.fixturenames:
        ftse_dir = Path(metafunc.config.rootdir) / "FTSE"
        yaml_files = sorted(ftse_dir.glob("regions *.yaml"))
        metafunc.parametrize('yaml_file', yaml_files, ids=[f.name for f in yaml_files])
