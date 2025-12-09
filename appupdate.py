import streamlit as st
import json
from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance
from streamlit_js_eval import streamlit_js_eval   # ★ 추가됨


# ================================================
# ★ 위치 자동 입력 (버튼 기반, Windows + Chrome 완전 호환)
# ================================================
def get_location_by_button():
    st.write("※ 버튼을 누르면 브라우저에서 '위치 권한 허용' 팝업이 뜹니다.")

    if st.button("📍 내 위치 불러오기"):
        location = streamlit_js_eval(
            js_expressions="navigator.geolocation.getCurrentPosition((p)=>p.coords);",
            key="get_location"
        )
        return location

    return None


# ================================================
# UI 시작
# ================================================
st.title("🍽️ 내 주변 식당 추천 프로그램")

st.subheader("내 위치 설정")

location_data = get_location_by_button()

# 자동 위치 성공 시
if location_data:
    lat = location_data["latitude"]
    lon = location_data["longitude"]
    st.success(f"내 위치를 불러왔습니다! 위도 {lat}, 경도 {lon}")
    my_y = lat
    my_x = lon
else:
    # 자동 실패 또는 아직 버튼 안 눌렀을 때
    st.info("내 위치를 불러오지 못했습니다. 아래에 직접 입력하세요.")
    my_x = st.text_input("경도(lon, x)", "127.0276368")
    my_y = st.text_input("위도(lat, y)", "37.4979502")


# 입력 검증
try:
    float(my_x)
    float(my_y)
except:
    st.error("경도/위도를 숫자로 입력해주세요.")
    st.stop()


# ================================================
# 카테고리 선택
# ================================================
st.subheader("카테고리 선택")
category_options = ["일식", "양식", "한식", "분식", "중식", "카페"]
selected_categories = st.multiselect("원하는 카테고리를 선택하세요", category_options)


# ================================================
# 제외 메뉴 선택
# ================================================
st.subheader("제외할 메뉴")
exclude_input = st.text_input("예: 라면, 떡볶이")
exclude_keywords = [x.strip() for x in exclude_input.split(",") if x.strip()]


# ================================================
# 추천 버튼
# ================================================
if st.button("식당 추천 받기"):
    st.write("검색 중...")

    # 1) Raw 데이터
    raw_list = get_restaurants(my_x, my_y)

    # 2) Clean
    cleaned_list = clean_restaurant_data(raw_list)

    # 3) Category Filter
    filtered_1 = category_filter(cleaned_list, selected_categories)

    # 4) Exclude Menu Filter
    filtered_2 = exclude_menu_filter(filtered_1, exclude_keywords)

    # 5) 거리 계산
    final_list = add_distance_to_restaurants(filtered_2, my_x, my_y)

    # 6) 가까운 순 정렬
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
