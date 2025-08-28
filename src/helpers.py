import os
import csv
import pandas as pd
from datetime import datetime
import requests

# Load properties dataset
PROPERTIES_PATH = os.path.join("data", "properties.csv")
VISITS_PATH = os.path.join("data", "visits.csv")

df = pd.read_csv(PROPERTIES_PATH)

# Hardcoded FAQs
FAQS = {
    "where is your office": "Our office is located in Dubai, Palm Street 123.",
    "what are your working hours": "We are open Monday to Friday, 9 AM to 6 PM (IST).",
    "contact email": "You can reach us at support@zorever.com."
}


def handle_faq(query: str):
    query = query.lower()
    for key, answer in FAQS.items():
        if key in query:
            return answer
    return None


def handle_property_query(query: str):
    query_lower = query.lower()

    # Try by listing_id
    for _, row in df.iterrows():
        if row["listing_id"].lower() in query_lower:
            return format_property(row)

    # Try by property_name (substring)
    for _, row in df.iterrows():
        if row["property_name"].lower() in query_lower:
            return format_property(row)

    return None


def format_property(row):
    return (
        f"{row['property_name']} — {row['bedrooms']} BHK "
        f"({row['area_sqft']} sqft) in {row['city']}. "
        f"Price: {row['price']} {row['price_currency']}. "
        f"Status: {row['availability']}.\n"
        f"Short: {row['short_description']}. "
        f"Contact: {row['agent_email']}"
    )


def handle_booking(user_message: str):
    print("Bot: Please share your full name:")
    name = input("You: ").strip()

    print("Bot: Please share your phone number:")
    phone = input("You: ").strip()

    print("Bot: Which property would you like to visit? (listing_id or name, leave blank if not sure)")
    property_input = input("You: ").strip().lower()

    listing_id = ""
    property_name = ""

    if property_input:
        # Match property
        for _, row in df.iterrows():
            if row["listing_id"].lower() == property_input or property_input in row["property_name"].lower():
                listing_id = row["listing_id"]
                property_name = row["property_name"]
                break

    # Prepare visit row
    visit_data = {
        "timestamp": datetime.now().isoformat(),
        "listing_id": listing_id,
        "property_name": property_name,
        "name": name,
        "phone": phone,
        "user_message": user_message
    }

    # Ensure file exists with headers
    file_exists = os.path.isfile(VISITS_PATH)
    with open(VISITS_PATH, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=visit_data.keys())
        if not file_exists:
            writer.writeheader()
        writer.writerow(visit_data)

    print("Bot: ✅ Your visit has been booked! We’ll contact you soon.")


def polish_response(text: str) -> str:
    """
    Optional LLM polish using OpenRouter (if API key is set).
    Falls back to plain text if no API key.
    """
    api_key = os.getenv("LLM_API_KEY")
    model = os.getenv("LLM_MODEL", "google/gemini-1.5-flash")

    if not api_key:
        return text  # no polish if key not set

    try:
        resp = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": "Polish the following property description to be natural and user-friendly."},
                    {"role": "user", "content": text}
                ]
            }
        )
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception as e:
        return text + f" (Note: polishing failed: {e})"
