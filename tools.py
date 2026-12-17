
import json

def search_rooms(max_price=None, guests=None, view=None, guests_match="exact"):
    with open("data/data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    results = []

    for room in data["rooms"]:
        if room["available_rooms"] == 0:
            continue

        if max_price and room["price_per_night_dh"] > max_price:
            continue

        # Nombre de personnes : par défaut capacité EXACTE (2 personnes = chambres de 2).
        # "at_least" = au moins N personnes ; "at_most" = au plus N personnes.
        if guests:
            capacity = room["max_guests"]
            if guests_match == "at_least":
                if capacity < guests:
                    continue
            elif guests_match == "at_most":
                if capacity > guests:
                    continue
            elif capacity != guests:
                continue

        if view and view.lower() not in room["view"].lower():
            continue

        results.append(room)

    return results


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_rooms",
            "description": "Search for available hotel rooms based on price, number of guests and view.",
            "parameters": {
                "type": "object",
                "properties": {
                    "max_price": {
                        "type": "integer",
                        "description": "Maximum price per night in DH (optional)"
                    },
                    "guests": {
                        "type": "integer",
                        "description": "Number of guests (optional). By default only rooms whose capacity is exactly this number are returned."
                    },
                    "guests_match": {
                        "type": "string",
                        "enum": ["exact", "at_least", "at_most"],
                        "description": "How to compare room capacity with 'guests'. 'exact' (default): capacity equals the number. 'at_least': capacity is the number or more (customer says 'at least N' / 'N or more'). 'at_most': capacity is the number or less (customer says 'at most N' / 'up to N')."
                    },
                    "view": {
                        "type": "string",
                        "description": "Desired view, in French as in the data: mer, piscine or jardin (optional)"
                    }
                },
                "required": []
            }
        }
    }
]



def run_tool(name, args):

    if name == "search_rooms":
        result = search_rooms(**args)
        return json.dumps(result, ensure_ascii=False)

    return json.dumps({"error": "Outil inconnu"})
