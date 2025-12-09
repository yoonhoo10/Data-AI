from distance_utils import calculate_distance

def add_distance_to_restaurants(restaurants, my_x, my_y):
    # 문자열이면 float으로 변환
    my_x = float(my_x)
    my_y = float(my_y)

    for r in restaurants:
        distance = calculate_distance(my_y, my_x, r["y"], r["x"])
        r["distance"] = int(distance)  # 거리(m) 저장

    return restaurants


def sort_by_distance(restaurants):
    return sorted(restaurants, key=lambda r: r["distance"])
