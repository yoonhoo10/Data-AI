import folium
from streamlit_folium import st_folium
import altair as alt
import random
import pandas as pd
import pydeck as pdk
import math
import streamlit as st
from streamlit_js_eval import get_geolocation
from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance
from collections import Counter

def make_circle_polygon(lat, lon, radius_m=500, num_points=60):
    """
    중심(lat, lon) 기준으로 radius_m 반경의 '원'을 폴리곤 좌표로 근사 생성.
    반환 형식: [[lon, lat], [lon, lat], ...]  (pydeck PolygonLayer가 이 형식을 선호)
    """
    # 위도 1도당 미터(대략)
    meters_per_deg_lat = 111_320.0
    # 경도 1도당 미터는 위도에 따라 변함
    meters_per_deg_lon = 111_320.0 * math.cos(math.radians(lat))

    coords = []
    for i in range(num_points):
        angle = 2 * math.pi * i / num_points
        dx = radius_m * math.cos(angle)  # 동서 방향(m)
        dy = radius_m * math.sin(angle)  # 남북 방향(m)

        dlon = dx / meters_per_deg_lon
        dlat = dy / meters_per_deg_lat

        coords.append([lon + dlon, lat + dlat])

    # 폴리곤은 시작점=끝점으로 닫아주는 게 안전
    coords.append(coords[0])
    return coords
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
    loc = get_geolocation(component_key="get_loc")

    return loc

# =======================================================
# UI 시작
# =======================================================
st.title("🍽️ 점메추")

# ... (상단 생략) ...

# -------------------------------------------------------
# 1) 위치 설정 (내 위치 자동 이동 기능 추가)
# -------------------------------------------------------
st.subheader("내 위치 설정")
st.caption("지도를 클릭하면 해당 위치로 이동합니다.")

# 1. 웹 브라우저에서 위치 정보 요청
location_data = get_location_widget()

# 2. 세션 상태 초기화 (처음엔 일단 강남역으로 설정해둠)
# 강남역 좌표: 37.4979502, 127.0276368
if "my_lat" not in st.session_state:
    st.session_state.my_lat = 37.4979502
    st.session_state.my_lon = 127.0276368

# 3. [핵심!] 위치 권한이 허용되어 진짜 좌표가 들어왔을 때, '한 번만' 내 위치로 점프
if location_data and 'coords' in location_data:
    # "아직 내 위치로 자동 이동한 적이 없다면?"
    if "location_initialized" not in st.session_state:
        st.session_state.my_lat = location_data['coords']['latitude']
        st.session_state.my_lon = location_data['coords']['longitude']
        st.session_state.location_initialized = True  # "이동 완료!" 도장 꽝
        st.rerun()  # 화면을 새로고침해서 지도 위치 바꿈

# 4. 지도 생성 (folium)
m = folium.Map(
    location=[st.session_state.my_lat, st.session_state.my_lon], 
    zoom_start=15
)

# 지도에 마커 찍기
# [수정 후] 빨간색 동그라미 점 (CircleMarker)으로 교체!
folium.CircleMarker(
    location=[st.session_state.my_lat, st.session_state.my_lon],
    radius=10,           # 점의 크기 (픽셀 단위. 숫자를 키우면 더 커집니다)
    color="crimson",     # 테두리 색상 (진한 빨강)
    fill=True,           # 원 내부를 채울지 여부
    fill_color="red",    # 내부 채움 색상 (밝은 빨강)
    fill_opacity=0.8,    # 투명도 (0.0 ~ 1.0, 1에 가까울수록 불투명)
    popup="설정된 위치",
    tooltip="현재 위치 (클릭해서 이동)"
).add_to(m)

# 5. Streamlit에 지도 출력 및 클릭 이벤트 감지
map_data = st_folium(m, width=725, height=400)

# 6. 클릭 시 위치 업데이트 로직
if map_data and map_data['last_clicked']:
    clicked_lat = map_data['last_clicked']['lat']
    clicked_lng = map_data['last_clicked']['lng']
    
    if clicked_lat != st.session_state.my_lat or clicked_lng != st.session_state.my_lon:
        st.session_state.my_lat = clicked_lat
        st.session_state.my_lon = clicked_lng
        st.rerun()

# 최종적으로 사용할 좌표 확정 및 변수 연결
final_x = st.session_state.my_lon
final_y = st.session_state.my_lat

st.info(f"📍 설정된 위치: {final_y:.5f}, {final_x:.5f}")

# 아래쪽 코드와 연결
my_x = final_x
my_y = final_y
# -------------------------------------------------------
# 이후 코드는 그대로 유지 (final_x, final_y를 사용하므로 호환됨)
# -------------------------------------------------------

# -------------------------------------------------------
# 지도에 내 위치 + 반경 원 표시 (pydeck)
# -------------------------------------------------------
st.markdown("### 지도에서 내 위치 확인 (반경 표시)")

radius_m = 500  # 지금은 고정. 나중에 slider로 바꾸기 쉬움.

# 점 데이터
point_df = pd.DataFrame([{"lat": final_y, "lon": final_x, "label": "내 위치"}])

# 원(폴리곤) 데이터
circle = make_circle_polygon(final_y, final_x, radius_m=radius_m, num_points=80)
circle_df = pd.DataFrame([{"polygon": circle}])

# 레이어 구성: 원 -> 점 순서로 올리면 점이 위에 잘 보임
circle_layer = pdk.Layer(
    "PolygonLayer",
    circle_df,
    get_polygon="polygon",
    get_fill_color=[0, 160, 255, 60],     # 반투명 파랑
    get_line_color=[0, 160, 255, 180],
    line_width_min_pixels=2,
    pickable=False,
)

point_layer = pdk.Layer(
    "ScatterplotLayer",
    point_df,
    get_position="[lon, lat]",
    get_radius=25,                        # meters 단위 (대략적인 표시 크기)
    get_fill_color=[255, 0, 0, 200],
    pickable=True,
)

view_state = pdk.ViewState(
    latitude=final_y,
    longitude=final_x,
    zoom=15.8,
    pitch=0,
)

deck = pdk.Deck(
    layers=[circle_layer, point_layer],
    initial_view_state=view_state,
    tooltip={"text": "{label}"},
)

st.pydeck_chart(deck, use_container_width=True)
st.caption(f"현재 설정된 위치: 위도 {final_y:.6f}, 경도 {final_x:.6f} / 반경 {radius_m}m")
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
size = 15
max_pages = 6  # 500m 안에서 더 많이 가져오고 싶으면 5로 올려도 됨


if st.button("주변 식당 로드"):
    # 로딩 애니메이션 (사용자가 멈춘 줄 알지 않게)
    with st.spinner("주변 맛집을 샅샅이 뒤지는 중입니다... 🏃‍♂️"):
        
        # size 파라미터를 명시적으로 넘겨줍니다.
        raw_list = get_restaurants(
            my_x, my_y, 
            radius=radius, 
            size=size, 
            max_pages=max_pages
        )
        
        cleaned_list = clean_restaurant_data(raw_list)
        st.session_state.restaurants = cleaned_list


    # 카테고리 옵션 갱신
    cats = sorted({r["category"] for r in cleaned_list if r.get("category")})
    st.session_state.category_options = cats

    # 로드 완료 메시지 (깔끔하게)
    st.success(f"탐색 완료! 총 {len(cleaned_list)}개의 식당을 찾았습니다. (반경 {radius}m)")

    # [수정 포인트 2] 텍스트 리스트 대신 막대 그래프 그리기
    if cleaned_list:
        # 1. 데이터 집계 및 DataFrame 만들기
        counts = Counter([r["category"] for r in cleaned_list if r.get("category")])
        
        df_counts = pd.DataFrame.from_dict(counts, orient='index').reset_index()
        df_counts.columns = ['category', 'count'] # 컬럼명 지정
        
        # 상위 10개만 추출
        df_counts = df_counts.sort_values(by='count', ascending=False).head(10)

        st.caption("📊 주변 카테고리 분포 (Top 10)")

        # 2. Altair 차트 생성 (가로 막대)
        # x축: 식당 수, y축: 카테고리 이름
        chart = alt.Chart(df_counts).mark_bar().encode(
            x=alt.X('count', title='식당 수'),  
            y=alt.Y('category', title='카테고리', sort='-x'), # 개수 많은 순 정렬
            color=alt.value("#29b5e8"), # 막대 색상 (원하는 색으로 변경 가능)
            tooltip=['category', 'count'] # 마우스 올리면 숫자 보임
        ).properties(
            height=300 # 그래프 높이 조절
        )

        st.altair_chart(chart, use_container_width=True)

        # (선택) 자세한 데이터 보기
        with st.expander("자세한 데이터 보기"):
             st.write(counts)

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
# appupdate.py의 가장 아랫부분

# -------------------------------------------------------
# 4) 추천 및 랜덤 뽑기
# -------------------------------------------------------
st.subheader("식당 추천")

# 버튼을 가로로 2개 배치 (왼쪽: 전체 리스트, 오른쪽: 랜덤 뽑기)
col1, col2 = st.columns(2)

# 공통 필터링 로직 함수 (중복 제거를 위해 내부 함수로 정의)
def get_filtered_list():
    if not st.session_state.restaurants:
        st.error("먼저 상단의 '주변 식당 로드'를 눌러 데이터를 불러오세요.")
        return []
    
    cleaned = st.session_state.restaurants
    # 1. 카테고리 필터
    filtered_1 = category_filter(cleaned, selected_categories)
    # 2. 제외 메뉴 필터
    filtered_2 = exclude_menu_filter(filtered_1, exclude_keywords)
    # 3. 거리 계산 및 정렬 (수정한 add_distance_to_restaurants 사용 권장)
    with_dist = add_distance_to_restaurants(filtered_2, my_x, my_y)
    return sort_by_distance(with_dist)


# [버튼 1] 전체 목록 보기
if col1.button("📋 전체 목록 보기"):
    final_list = get_filtered_list()
    
    if final_list:
        st.write(f"총 **{len(final_list)}**개의 식당을 찾았습니다!")
        for r in final_list:
            st.divider()
            st.write(f"**{r['name']}** ({r['category']})")
            st.caption(f"거리: {r['distance']}m | {r['address']}")
            st.write(f"[🔗 가게 정보 보러가기]({r['url']})")
    else:
        st.warning("조건에 맞는 식당이 없습니다.")


# [버튼 2] 랜덤 뽑기 (하이라이트!)
if col2.button("🎲 운명에 맡기기 (랜덤)"):
    final_list = get_filtered_list()

    if final_list:
        # 랜덤 선택
        pick = random.choice(final_list)
        
        # 효과 주기 (풍선 날리기 🎈)
        st.balloons() 
        
        # 결과 팝업처럼 크게 보여주기
        st.markdown("### 🎉 오늘의 추천 식당은?")
        st.markdown(f"## 🍱 **{pick['name']}**")
        
        st.info(f"📍 거리: {pick['distance']}m  \n📂 분류: {pick['category']}")
        st.write(f"주소: {pick['address']}")
        
        # 버튼처럼 생긴 링크 (Streamlit 최신 버전 기능)
        st.link_button("가게 정보 보러가기", pick['url'])
        
    else:
        st.warning("추천할 식당이 없어요. 필터 조건을 확인해보세요!")
