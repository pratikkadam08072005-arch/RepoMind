from app import calculate_total

def test_calculate_total():
    assert calculate_total([{"active": True, "price": 5}]) == 5
