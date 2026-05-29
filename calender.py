"""캘린더에 데드라인 표기 + 클릭하면 조회가능 + 완료는 캘린더에서 제거해야함"""

import calendar
from datetime import datetime


def get_calendar_data(year: int, month: int, deadline: dict, completed: list) -> list:
    """
    해당 월의 캘린더 데이터를 반환.
    - 미완료 항목의 마감일만 캘린더에 표기 (완료 항목은 제거)
    - 각 날짜에 해당하는 태스크 목록 포함

    반환 형식:
        [
          [ {"day": None, "tasks": []}, {"day": 1, "tasks": ["태스크A"]}, ... ],  # 첫 번째 주
          ...
        ]
    """
    cal = calendar.monthcalendar(year, month)

    # 날짜(일) → 미완료 태스크 제목 목록 매핑
    date_tasks: dict[int, list[str]] = {}

    for title, dl in deadline.items():
        if title in completed:          # 완료는 캘린더에서 제거
            continue
        try:
            dl_date = datetime.strptime(dl, "%Y-%m-%d").date()
        except ValueError:
            continue

        if dl_date.year == year and dl_date.month == month:
            date_tasks.setdefault(dl_date.day, []).append(title)

    # 주(week) × 요일 구조로 변환
    calendar_data = []
    for week in cal:
        week_data = []
        for day in week:
            if day == 0:
                week_data.append({"day": None, "tasks": []})
            else:
                week_data.append({"day": day, "tasks": date_tasks.get(day, [])})
        calendar_data.append(week_data)

    return calendar_data


def get_tasks_on_date(day: int, year: int, month: int,
                      deadline: dict, completed: list, clearRate: dict) -> list:
    """
    특정 날짜 클릭 시 해당 날짜의 미완료 태스크 상세 조회.
    완료된 항목은 반환하지 않음.

    반환 형식:
        [{"title": str, "deadline": str, "progress": int}, ...]
    """
    target = f"{year}-{month:02d}-{day:02d}"
    tasks = []

    for title, dl in deadline.items():
        if title in completed:          # 완료 항목 제외
            continue
        if dl == target:
            tasks.append({
                "title": title,
                "deadline": dl,
                "progress": clearRate.get(title, 0),
            })

    return tasks
