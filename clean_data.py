def simplify_category(raw_category):
    if raw_category is None:
        return "기타"

    # 소문자로 통일 (검색을 편하게)
    rc = raw_category.lower()

# 일식
    japanese_keywords = [
        "일식", "일본", "스시", "초밥", "사케동", "돈가스", "돈까스", "가츠",
        "라멘", "라면", "우동", "가라아게", "텐동", "규동"
    ]
    if any(k in rc for k in japanese_keywords):
        return "일식"

    # 양식
    western_keywords = [
        "양식", "이탈리안", "파스타", "피자", "스테이크", "브런치", "햄버거"
    ]
    if any(k in rc for k in western_keywords):
        return "양식"

    # 한식
    korean_keywords = [
        "한식", "한국", "백반", "찌개", "국밥", "비빔밥", "삼겹", "고기", "한정식"
    ]
    if any(k in rc for k in korean_keywords):
        return "한식"

    # 분식
    bunsik_keywords = [
        "분식", "떡볶이", "김밥", "라볶이", "튀김", "핫도그"
    ]
    if any(k in rc for k in bunsik_keywords):
        return "분식"

    # 중식
    chinese_keywords = [
        "중식", "중국", "짜장", "짬뽕", "탕수육", "마라", "마라탕", "마라샹궈"
    ]
    if any(k in rc for k in chinese_keywords):
        return "중식"

    # 카페/디저트
    cafe_keywords = [
    "카페", "커피", "디저트", "베이커리", "케이크",
    "스타벅스", "이디야", "투썸", "메가커피", "컴포즈",
    "파스쿠찌", "엔제리너스", "폴바셋", "할리스", "더벤티"
    ]
    if any(k in rc for k in cafe_keywords):
        return "카페"


def clean_restaurant_data(raw_list):
    cleaned = []

    for item in raw_list:
        simplified_category = simplify_category(item["category"])

        clean_item = {
            "name": item["name"],
            "address": item["address"],
            "distance": item["distance"],
            "category": simplified_category,
            "phone": item["phone"],
            "x": item["x"],
            "y": item["y"],
            "url": item["url"]
        }

        cleaned.append(clean_item)

    return cleaned


# 테스트용
if __name__ == "__main__":
    sample = [{
        "name": "스시히로바",
        "address": "서울 강남구 ...",
        "distance": 230,
        "category": "음식점 > 일식 > 초밥",
        "phone": "02-123-4567",
        "x": 127.02,
        "y": 37.49,
        "url": "some_url"
    }]

    print(clean_restaurant_data(sample))
