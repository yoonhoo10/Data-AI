from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter

# 1. 사용자 현재 위치
my_x = "127.0276368"  # 예시
my_y = "37.4979502"

# 2. 사용자 선택 (UI 연결 전이므로 직접 입력)
selected_categories = ["일식", "분식", "한식", "카페"]    # 원하는 카테고리
exclude_keywords = ["불고기", "돈까스"]    # 제외할 메뉴

# 3. 카카오에서 raw 데이터 가져오기
raw_list = get_restaurants(my_x, my_y)

# 4. raw 데이터를 clean 형태로 변환
cleaned_list = clean_restaurant_data(raw_list)

# 5. 카테고리 필터 적용
after_category = category_filter(cleaned_list, selected_categories)

# 6. 제외 메뉴 필터 적용
final_list = exclude_menu_filter(after_category, exclude_keywords)

# 7. 출력
for r in final_list:
    print(r["name"], r["category"], r["distance"])

# 문제해결
print("raw:", len(raw_list))
print("clean:", len(cleaned_list))
print("category after filter:", len(after_category))
print("final:", len(final_list))
