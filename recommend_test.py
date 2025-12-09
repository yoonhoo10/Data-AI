from get_restaurants import get_restaurants
from clean_data import clean_restaurant_data
from filters import category_filter, exclude_menu_filter
from distance_utils import calculate_distance
from recommend import add_distance_to_restaurants, sort_by_distance


my_x = "127.0276368"
my_y = "37.4979502"

selected_categories = ["일식", "한식"]
exclude_keywords = []

# 1) raw
raw_list = get_restaurants(my_x, my_y)

# 2) clean
cleaned = clean_restaurant_data(raw_list)

# 3) filters
after_cat = category_filter(cleaned, selected_categories)
after_exclude = exclude_menu_filter(after_cat, exclude_keywords)

# 4) 거리 계산 + 정렬
with_dist = add_distance_to_restaurants(after_exclude, my_x, my_y)
sorted_list = sort_by_distance(with_dist)

# 5) 결과 출력
for r in sorted_list:
    print(r["name"], r["distance"], "m", r["category"])
