def search_todo_by_keyword(titles, deadline, progress): 
    # 공백 제거 및 소문자 변환 (검색의 정확도를 높이기 위함)
    
    clean_keyword = input("키워드를 입력하세요.").strip().lower()
    if not clean_keyword:
        print("검색어를 입력하지 않으셨습니다.")
        return
    
    print(f"\n '{clean_keyword}' 검색 결과:")
    print("-" * 40)
    
    found_count = 0  # 검색된 항목 개수를 세기 위한 변수
    
    for title in titles: #좀더 깔끔하게 짜죠
        if clean_keyword in title:
            print(f"[{found_count + 1}] 할일: {title}")
            print(f"마감일: {deadline[title]} | 진척도: {progress[title]}%")
            print("-" * 40)
            found_count += 1
            checked_titles = []
            checked_titles.append(title)
            return checked_titles
    
    if found_count == 0:
        print(f"'{clean_keyword}'가 포함된 할 일이 없습니다.")
        print("-" * 40)