import requests
import math

REST_API_KEY = "3a561ef3adc9aada289b562bfcd11e1d"

def get_restaurants(x, y, radius=500):
    url = "https://dapi.kakao.com/v2/local/search/keyword.json"
    params = {
        "query": "식당",
        "x": x,
        "y": y,
        "radius": radius,
        "size": 15     # 한 번에 15개까지 가져올 수 있음
    }

    headers = {
        "Authorization": f"KakaoAK {REST_API_KEY}"
    }

    response = requests.get(url, params=params, headers=headers)
    data = response.json()

    # API 오류 처리
    if "documents" not in data:
        return []

    restaurants = []

    for item in data["documents"]:
        restaurant = {
            "name": item.get("place_name"),
            "address": item.get("road_address_name"),
            "phone": item.get("phone"),
            "x": float(item.get("x")),
            "y": float(item.get("y")),
            "category": item.get("category_name"),
            "url": item.get("place_url"),
            "distance": float(item.get("distance"))  # 카카오가 미터 단위로 제공함
        }
        restaurants.append(restaurant)

    return restaurants

# 테스트용
if __name__ == "__main__":
    my_x = "127.07778"   # 먹골역 (예시)
    my_y = "37.61056"

    result = get_restaurants(my_x, my_y)

    for r in result:
        print(r["name"], r["distance"], "m")