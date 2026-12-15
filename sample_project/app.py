from .utils import normalize_name

class AccountService:
    def create_account(self, name):
        cleaned = normalize_name(name)
        if not cleaned:
            raise ValueError("Name is required")
        return {"name": cleaned, "active": True}

def calculate_total(items):
    total = 0
    for item in items:
        if item.get("active"):
            total += item.get("price", 0)
    return total
