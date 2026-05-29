def add_todo(incomplete, deadline, clearRate):
    input_title = input("제목: ")
    input_deadline = input("마감기한: ")
    # 미완료 리스트에 제목 추가
    incomplete.append(input_title)
    deadline[input_title] = input_deadline

    # 진행률은 처음에 0으로 저장
    clearRate[input_title] = 0
    return incomplete, deadline, clearRate

def update_progress(completed, incomplete, clearRate):
    title_name = input("제목을 입력하세요 : ")
    new_rate = int(input("달성율을 입력하세요 : "))
    if new_rate < 0 or new_rate > 100:
        raise ValueError
    
    clearRate[title_name] = new_rate
    
    # 미완료 → 완료
    if new_rate == 100:
        if title_name in incomplete:
            incomplete.remove(title_name)

        if title_name not in completed:
            completed.append(title_name)
    # 완료 → 미완료
    else:
        if title_name in completed:
            completed.remove(title_name)

        if title_name not in incomplete:
            incomplete.append(title_name)
            
    return completed, incomplete, clearRate