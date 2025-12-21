from distance_utils import calculate_distance

def add_distance_to_restaurants(restaurants, my_x, my_y):
    # fallback 계산을 위해 변환 (필요한 경우에만 사용됨)
    try:
        my_x = float(my_x)
        my_y = float(my_y)
    except ValueError:
        pass # 좌표가 이상하면 패스

    for r in restaurants:
        # 1. API가 준 거리가 있는지 확인 (가장 효율적)
        if r.get("distance") is not None:
            # API는 보통 float이나 str로 주므로 int로 변환만 수행
            r["distance"] = int(float(r["distance"]))
        
        # 2. API 값이 없을 때만(None일 때만) 직접 계산 (Fallback)
        elif r.get("y") and r.get("x"):
            # 좌표값이 존재할 때만 계산
            calculated = calculate_distance(my_y, my_x, float(r["y"]), float(r["x"]))
            r["distance"] = int(calculated)
            
        else:
            # 좌표도 없고 거리 정보도 없으면 가장 뒤로 보냄
            r["distance"] = 99999

    return restaurants


def sort_by_distance(restaurants):
    # 거리순(오름차순) 정렬
    return sorted(restaurants, key=lambda r: r["distance"])