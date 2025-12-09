import streamlit as st
from streamlit_js_eval import streamlit_js_eval

from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance


# =======================================================
# 위치 자동 입력 (streamlit-js-eval 기반)
# =======================================================
def get_location_by_button():
    st.write("※ 위치 권한을 허용해야 자동으로 내 위치를 불러올 수 있습니다.")

    if st.button("📍 내 위치 불러오기"):
        # JS 실행 → 위치 정보 반환
        location = streamlit_js_eval(
            js_expressions="navigator.geolocation.getCurrentPosition((p)=>p.coords);",
            key="get_location"
        )
        return location

    return None


# =======================================================
# UI 시작
# =======================================================
st.title("🍽️ 내 주변 식당 추천 프로그램")


# -------------------------------------------------------
# 1) 위치 설정
# -------------------------------------------------------
st.subheader("내 위치 설정")

location_data = get_location_by_button()

if location_data:
    lat = location_data["latitude"]
    lon = location_data["longitude"]
    st.success(f"내 위치가 설정되었습니다!\n위도: {lat}, 경도: {lon}")
    my_y = lat
    my_x = lon
else:
    st.info("아직 위치가 설정되지 않았습니다. 아래 입력창을 사용하세요.")
    my_x = st.text_input("경도(lon, x)", "127.0276368")
    my_y = st.text_input("위도(lat, y)", "37.4979502")


# 숫자 검증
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
# 4) 추천 버튼
# -------------------------------------------------------
if st.button("식당 추천 받기"):
    st.write("검색 중입니다...")

    # Raw → Clean
    raw_list = get_restaurants(my_x, my_y)
    cleaned_list = clean_restaurant_data(raw_list)

    # 필터링
    filtered_1 = category_filter(cleaned_list, selected_categories)
    filtered_2 = exclude_menu_filter(filtered_1, exclude_keywords)

    # 거리 계산 및 정렬
    final_list = add_distance_to_restaurants(filtered_2, my_x, my_y)
    result = sort_by_distance(final_list)

    # 출력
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
