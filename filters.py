# filters.py

def category_filter(restaurants, selected_categories):
    if not selected_categories:
        return restaurants  # 선택이 없으면 전체 허용

    filtered = []
    for r in restaurants:
        if r["category"] in selected_categories:
            filtered.append(r)
    return filtered


def exclude_menu_filter(restaurants, exclude_keywords):
    if not exclude_keywords:
        return restaurants  # 제외할 단어가 없으면 전체 허용

    filtered = []
    for r in restaurants:
        name = r["name"]
        category = r["category"]

        # 키워드 포함하면 제외
        exclude = False
        for key in exclude_keywords:
            if key in name or key in category:
                exclude = True
                break

        if not exclude:
            filtered.append(r)

    return filtered


# 테스트용
if __name__ == "__main__":
    sample = [
        {"name": "스시고", "category": "일식"},
        {"name": "신전떡볶이", "category": "분식"},
        {"name": "홍콩반점0410", "category": "중식"}
    ]

    print("카테고리=일식")
    print(category_filter(sample, ["일식"]))

    print("라면 제외")
    print(exclude_menu_filter(sample, ["라면", "떡볶이"]))
