# get_restaurants.py
import requests
import streamlit as st

def _get_kakao_api_key() -> str:
    """
    Streamlit secrets에서 카카오 REST API 키를 읽는다.
    로컬: .streamlit/secrets.toml
    배포: Streamlit Cloud Secrets 설정
    """
    try:
        key = st.secrets["KAKAO_REST_API_KEY"]
    except Exception as e:
        raise RuntimeError(
            "KAKAO_REST_API_KEY가 설정되지 않았습니다. "
            "로컬은 .streamlit/secrets.toml, 배포는 Streamlit Cloud Secrets를 확인하세요."
        ) from e

    if not key or not str(key).strip():
        raise RuntimeError("KAKAO_REST_API_KEY 값이 비어있습니다.")
    return str(key).strip()


def get_restaurants(x, y, radius=500, size=15, max_pages=3):
    api_key = _get_kakao_api_key()

    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    headers = {"Authorization": f"KakaoAK {api_key}"}

    all_restaurants = []
    seen_ids = set()

    for page in range(1, max_pages + 1):
        params = {
            "query": "식당",
            "x": x,
            "y": y,
            "radius": radius,
            "size": size,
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
