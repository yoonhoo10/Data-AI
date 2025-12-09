import streamlit as st
from streamlit_geolocation import geolocation

from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance


# =======================================================
# 1) 위치 자동 입력 (streamlit-geolocation 기반)
# =======================================================
def get_location():
    st.write("※ 브라우저에서 위치 권한 허용이 필요합니다.")
    loc = geolocation("📍 내 위치 불러오기", key="geo")

    # streamlit-geolocation은 아래 형태로 값을 반환함:
    # {'lat': 위도값, 'lng': 경도값}
    if loc and isinstance(loc, dict) and "lat" in loc and "lng" in loc:
        return loc["lat"], loc["lng"]

    return None, None


# =======================================================
# UI 시작
# =======================================================
st.title("🍽️ 내 주변 식당 추천 프로그램")


# -------------------------------------------------------
# 1) 위치 설정
# -------------------------------------------------------
st.subheader("내 위치 설정")

lat, lon = get_location()

if lat and lon:
    st.success(f"내 위치가 설정되었습니다!\n위도: {lat}, 경도: {lon}")
    my_y = lat
    my_x = lon
else:
    st.info("아직 위치가 설정되지 않았습니다. 아래 입력창을 사용하세요.")
    my_x = st.text_input("경도(lon, x)", "127.0276368")
    my_y = st.text_input("위도(lat, y)", "37.4979502")

# 숫자 아닌 값 방지
try:
    float(my_x)
    float(my_y)
except:
    st.error("경도/위도를 숫자로 입력해주세요.")
    st.stop()


# -------------------------------------------------------
# 2) 카테고리 선택
# -------------------------------------------------------
st.subheader("카테고리 선택")
category_options = ["일식", "양식", "한식", "분식", "중식", "카페"]
selected_categories = st.multiselect("원하는 카테고리를 선택하세요", category_options)


# -------------------------------------------------------
# 3) 제외 메뉴 입력
# -------------------------------------------------------
st.subheader("제외할 메뉴")
exclude_input = st.text_input("예: 라면, 떡볶이")
exclude_keywords = [x.strip() for x in exclude_input.split(",") if x.strip()]


# -------------------------------------------------------
# 4) 추천 결과 버튼
# -------------------------------------------------------
if st.button("식당 추천 받기"):
    st.write("검색 중입니다...")

    # 1) Raw 데이터
    raw_list = get_restaurants(my_x, my_y)

    # 2) 정리
    cleaned_list = clean_restaurant_data(raw_list)

    # 3) 카테고리 필터
    filtered_1 = category_filter(cleaned_list, selected_categories)

    # 4) 제외 메뉴 필터
    filtered_2 = exclude_menu_filter(filtered_1, exclude_keywords)

    # 5) 거리 계산
    final_list = add_distance_to_restaurants(filtered_2, my_x, my_y)

    # 6) 정렬
    result = sort_by_distance(final_list)

    # 7) 출력
    st.subheader("추천 식당 목록")
    if not result:
        st.write("조건에 맞는 식당이 없습니다.")
    else:
        for r in result:
            st.subheader(r['name'])
            st.write(f"거리: **{r['distance']}m**")
            st.write(f"카테고리: {r['category']}")
            st.write(f"주소: {r['address']}")
            st.write(f"[가게 링크 바로가기]({r['url']})")
            st.divider()
