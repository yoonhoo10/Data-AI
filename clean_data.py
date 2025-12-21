# clean_data.py

def kakao_category_level2(category_name: str) -> str:
    if not category_name:
        return "기타"
    parts = [p.strip() for p in category_name.split(">") if p.strip()]
    if len(parts) >= 2:
        return parts[1]   # 2단계
    return "기타"

def clean_restaurant_data(raw_list):
    cleaned = []
    for item in raw_list:
        raw_cat = item.get("category")

        cleaned.append({
            "id": item.get("id"),
            "name": item.get("name"),
            "address": item.get("address"),
            "distance": item.get("distance"),
            "category": kakao_category_level2(raw_cat),   # UI 필터용
            "raw_category_name": raw_cat,                 # 참고/디버그용
            "phone": item.get("phone"),
            "x": item.get("x"),
            "y": item.get("y"),
            "url": item.get("url")
        })

    return cleaned