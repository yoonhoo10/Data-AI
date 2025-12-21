import requests
import math

REST_API_KEY = "3a561ef3adc9aada289b562bfcd11e1d"

def get_restaurants(x, y, radius=500, size=15, max_pages=3):
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {REST_API_KEY}"}

    all_restaurants = []
    seen_ids = set()

    for page in range(1, max_pages + 1):
        params = {
            "query": "식당",
            "x": x,
            "y": y,
            "radius": radius,
            "size": size,        # max 15
            "page": page,
            "sort": "distance",
        }

        resp = requests.get(url, params=params, headers=headers, timeout=10)
        data = resp.json()

        if "documents" not in data:
            break

        for item in data["documents"]:
            place_id = item.get("id")
            if place_id and place_id in seen_ids:
                continue
            if place_id:
                seen_ids.add(place_id)

            all_restaurants.append({
                "id": place_id,
                "name": item.get("place_name"),
                "address": item.get("road_address_name") or item.get("address_name"),
                "phone": item.get("phone"),
                "x": float(item.get("x")) if item.get("x") else None,
                "y": float(item.get("y")) if item.get("y") else None,
                "category": item.get("category_name"),
                "url": item.get("place_url"),
                "distance": float(item.get("distance")) if item.get("distance") else None,
            })

        if data.get("meta", {}).get("is_end", True):
            break

    return all_restaurants