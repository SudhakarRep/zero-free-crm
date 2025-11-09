from app.agents import extract_crm_fields

def test_extract():
    text = "Hi, I'm Alice from Acme. Deal $15,000. Demo next week."
    data = extract_crm_fields(text)
    assert data["name"] == "Alice"
    assert data["deal_value"] == 15000