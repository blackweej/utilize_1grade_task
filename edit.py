def update_todo_item(todo_list, index, new_title=None, new_deadline=None, new_progress=None):
    
    # 1. 예외 처리: 입력된 인덱스가 리스트 범위를 벗어나는지 확인
    if index < 0 or index >= len(todo_list):
        print(f" 오류: {index}번 항목은 존재하지 않습니다. (현재 총 {len(todo_list)}개 항목 존재)")
        return False
    
    # 2. 선택한 인덱스의 딕셔너리 가져오기
    todo_item = todo_list[index]
    
    # 3. 새로운 값이 전달된 key(항목)만 찾아서 수정
    if new_title is not None:
        todo_item["title"] = new_title
        print(f"-> [{index}번 항목] 'title'(할 일)이 '{new_title}'로 수정되었습니다.")
        
    if new_deadline is not None:
        todo_item["deadline"] = new_deadline
        print(f"[{index}번 항목] 'deadline'(마감기한)이 '{new_deadline}'으로 수정되었습니다.")
        
    if new_progress is not None:
        todo_item["progress"] = new_progress
        print(f"[{index}번 항목] 'progress'(진척도)가 {new_progress}%로 수정되었습니다.")

    return todo_item #복사 해서 변경 시켜야겠네. 실행마다