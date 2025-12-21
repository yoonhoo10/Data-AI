import streamlit as st
from streamlit_js_eval import get_geolocation
from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance
from collections import Counter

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
st.title("🍽️ 점메추")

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
# 2) 주변 식당 불러오기 (새로 추가)
# -------------------------------------------------------
st.subheader("주변 식당 불러오기")

# session_state 초기화
if "restaurants" not in st.session_state:
    st.session_state.restaurants = []
if "category_options" not in st.session_state:
    st.session_state.category_options = []

# (선택) 나중에 범위 선택 기능 넣기 쉬운 형태로: 일단 500 고정
radius = 500
max_pages = 3  # 500m 안에서 더 많이 가져오고 싶으면 5로 올려도 됨

if st.button("주변 식당 로드"):
    raw_list = get_restaurants(my_x, my_y, radius=radius, max_pages=max_pages)
    cleaned_list = clean_restaurant_data(raw_list)

    st.session_state.restaurants = cleaned_list

    # 자동 카테고리 옵션 생성(가나다순)
    cats = sorted({r["category"] for r in cleaned_list if r.get("category")})
    st.session_state.category_options = cats

    st.success(f"로드 완료: {len(cleaned_list)}개 (radius={radius}m, pages<={max_pages})")

    # (디버그) 상위 카테고리 분포 표시
    counts = Counter([r["category"] for r in cleaned_list])
    st.write("카테고리 분포(Top 20):")
    st.write(counts.most_common(20))

# 3) 카테고리 선택 (자동 옵션)
# -------------------------------------------------------
st.subheader("카테고리 선택")

if not st.session_state.category_options:
    st.info("먼저 '주변 식당 로드'를 눌러 카테고리 옵션을 생성하세요.")
    selected_categories = []
else:
    selected_categories = st.multiselect(
        "원하는 카테고리를 선택하세요",
        options=st.session_state.category_options
    )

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
    if not st.session_state.restaurants:
        st.error("먼저 '주변 식당 로드'를 눌러 데이터를 불러오세요.")
        st.stop()

    cleaned_list = st.session_state.restaurants

    # 필터링
    filtered_1 = category_filter(cleaned_list, selected_categories)
    filtered_2 = exclude_menu_filter(filtered_1, exclude_keywords)

    # 거리 계산 및 정렬 (카카오 distance가 있어도, 현재 로직 유지)
    final_list = add_distance_to_restaurants(filtered_2, my_x, my_y)
    result = sort_by_distance(final_list)

    st.subheader("추천 식당 목록")
    if not result:
        st.write("조건에 맞는 식당이 없습니다.")
    else:
        for r in result:
            st.subheader(r['name'])
            st.write(f"거리: **{r['distance']}m**")
            st.write(f"카테고리(2단계): {r['category']}")
            # 원하면 원본도 표시 가능
            # st.caption(f"원본 카테고리: {r.get('raw_category_name')}")
            st.write(f"주소: {r['address']}")
            st.write(f"[가게 링크 바로가기]({r['url']})")
            st.divider()
