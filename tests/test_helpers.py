import pytest
from src.helpers import load_properties, get_property_by_id

def test_get_property_by_id_p003():
    df = load_properties()
    row = get_property_by_id(df, "P003")
    assert row is not None
    assert row.get("property_name") == "Marina Studio"
