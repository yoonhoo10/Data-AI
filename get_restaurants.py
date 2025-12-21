import requests
import streamlit as st

def _get_kakao_api_key() -> str:
    # (기존 코드와 동일)
    try:
        key = st.secrets["KAKAO_REST_API_KEY"]
    except Exception as e:
        raise RuntimeError("KAKAO API Key 설정 오류") from e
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

        # [수정된 부분] 에러가 발생하면 이유를 출력하고 중단
        if resp.status_code != 200:
            st.error(f"❌ 카카오 API 호출 오류 (HTTP {resp.status_code}): {data}")
            break
        # 👇 [디버깅용 코드 추가] 화면에 현재 상황을 출력해봄
        st.write(f"페이지: {page}, 가져온 개수: {len(data.get('documents', []))}, 끝인가요?: {data.get('meta', {}).get('is_end')}")

        if "documents" not in data:
             break
        if "documents" not in data:
            st.warning(f"⚠️ 데이터 형식 오류: {data}")
            break

        if not data["documents"]:
            # 더 이상 데이터가 없으면 정상 종료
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