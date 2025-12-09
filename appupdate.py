import streamlit as st
from streamlit_js_eval import get_geolocation
from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance


# =======================================================
# (기존 import 유지: get_restaurants, clean_data 등...)
# from get_restaurants import get_restaurants 
# ...

# =======================================================
# 위치 자동 입력 (수정됨)
# =======================================================
def get_location_widget():
    st.write("※ 브라우저 상단의 '위치 권한 허용'을 눌러주세요.")
    
    # st.button 대신 get_geolocation 함수를 직접 호출합니다.
    # 이 함수가 실행되면 브라우저에서 위치를 요청하고, 결과를 받아옵니다.
    loc = get_geolocation()

    return loc

# =======================================================
# UI 시작
# =======================================================
st.title("🍽️ 내 주변 식당 추천 프로그램")

# -------------------------------------------------------
# 1) 위치 설정
# -------------------------------------------------------
st.subheader("내 위치 설정")

# 위치 정보 받아오기
location_data = get_location_widget()

# 변수 초기화 (기본값)
my_lat = None
my_lon = None

# 위치 정보가 들어왔는지 확인 ('coords' 키가 있는지 확인)
if location_data and 'coords' in location_data:
    my_lat = location_data['coords']['latitude']
    my_lon = location_data['coords']['longitude']
    
    st.success(f"📍 위치 확인 완료! (위도: {my_lat}, 경도: {my_lon})")
    
    # 텍스트 입력창에 자동으로 채워넣기 위해 변수 설정
    default_lat = str(my_lat)
    default_lon = str(my_lon)
else:
    st.info("위치 정보를 가져오는 중이거나 권한이 필요합니다. (수동 입력 가능)")
    default_lat = "37.4979502"
    default_lon = "127.0276368"

# 입력창 (자동으로 값이 채워지거나, 수동으로 수정 가능)
col1, col2 = st.columns(2)
with col1:
    my_x = st.text_input("경도(lon, x)", value=default_lon)
with col2:
    my_y = st.text_input("위도(lat, y)", value=default_lat)

# 숫자 검증 및 변수 할당
try:
    final_x = float(my_x)
    final_y = float(my_y)
except ValueError:
    st.error("경도와 위도는 숫자로 입력해야 합니다.")
    st.stop()

# -------------------------------------------------------
# 이후 로직은 기존과 동일 (final_x, final_y 사용)
# -------------------------------------------------------
# ... (나머지 코드)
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
