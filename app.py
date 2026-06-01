from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
import io
import os
from datetime import datetime

# ── 기존 모듈 임포트 ──────────────────────────────────────
from clearRate import visualize_task
from edit import update_todo_item
from calender import get_calendar_data, get_tasks_on_date

app = FastAPI(title="CheckMate Todo API")

# ── 인메모리 상태 ────────────────────────────────────────
# todo_list: [{"title": str, "deadline": str, "progress": int}]
todo_list: list[dict] = []

# clearRate / deadline / completed / incomplete 는 기존 함수와 호환을 위해 유지
incomplete: list[str] = []
completed:  list[str] = []
deadline:   dict[str, str] = {}
clearRate:  dict[str, int] = {}


# ── 요청 바디 스키마 ──────────────────────────────────────
class AddRequest(BaseModel):
    title: str
    deadline: str          # "YYYY-MM-DD"

class UpdateProgressRequest(BaseModel):
    title: str
    new_rate: int          # 0 ~ 100

class EditRequest(BaseModel):
    index: int
    new_title:    Optional[str] = None
    new_deadline: Optional[str] = None
    new_progress: Optional[int] = None


# ── 헬퍼 ─────────────────────────────────────────────────
def _sync_todo_list():
    """incomplete + completed → todo_list 동기화"""
    global todo_list
    todo_list = []
    for title in incomplete:
        todo_list.append({
            "title": title,
            "deadline": deadline.get(title, ""),
            "progress": clearRate.get(title, 0),
        })
    for title in completed:
        todo_list.append({
            "title": title,
            "deadline": deadline.get(title, ""),
            "progress": clearRate.get(title, 0),
        })


# ── 엔드포인트 ────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def serve_index():
    html_path = os.path.join(os.path.dirname(__file__), "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.post("/api/add")
async def add_todo(req: AddRequest):
    """할 일을 하나 추가"""
    if req.title in incomplete or req.title in completed:
        raise HTTPException(status_code=409, detail=f"'{req.title}'은(는) 이미 존재합니다.")

    incomplete.append(req.title)
    deadline[req.title]   = req.deadline
    clearRate[req.title]  = 0
    _sync_todo_list()

    return {"message": f"'{req.title}' 추가 완료", "todo": {"title": req.title, "deadline": req.deadline, "progress": 0}}


@app.post("/api/update_progress")
async def update_progress(req: UpdateProgressRequest):
    """달성률 갱신 — 범위 초과 시 ValueError → 400 반환"""
    if req.new_rate < 0 or req.new_rate > 100:
        raise HTTPException(status_code=400, detail="ValueError: 달성률은 0~100 사이여야 합니다.")

    if req.title not in incomplete and req.title not in completed:
        raise HTTPException(status_code=404, detail=f"'{req.title}' 항목을 찾을 수 없습니다.")

    clearRate[req.title] = req.new_rate

    # 미완료 ↔ 완료 이동
    if req.new_rate == 100:
        if req.title in incomplete:
            incomplete.remove(req.title)
        if req.title not in completed:
            completed.append(req.title)
    else:
        if req.title in completed:
            completed.remove(req.title)
        if req.title not in incomplete:
            incomplete.append(req.title)

    _sync_todo_list()

    status = "완료" if req.new_rate == 100 else "미완료"
    return {"message": f"'{req.title}' 달성률 {req.new_rate}% → {status}", "title": req.title, "progress": req.new_rate}


@app.post("/api/edit")
async def edit_todo(req: EditRequest):
    """인덱스로 항목 수정 (todo_list 기준)"""
    _sync_todo_list()
    result = update_todo_item(
        todo_list,
        req.index,
        new_title=req.new_title,
        new_deadline=req.new_deadline,
        new_progress=req.new_progress,
    )
    if result is False:
        raise HTTPException(status_code=404, detail=f"인덱스 {req.index} 항목이 존재하지 않습니다.")

    # 수정 사항을 상태에 반영
    old_title = list(deadline.keys())[req.index] if req.index < len(deadline) else None

    if req.new_title and old_title and old_title != req.new_title:
        # 제목 변경: 기존 키 → 새 키
        for store in [deadline, clearRate]:
            if old_title in store:
                store[req.new_title] = store.pop(old_title)
        for lst in [incomplete, completed]:
            if old_title in lst:
                idx = lst.index(old_title)
                lst[idx] = req.new_title
        title_key = req.new_title
    else:
        title_key = old_title or result.get("title", "")

    if req.new_deadline:
        deadline[title_key] = req.new_deadline
    if req.new_progress is not None:
        clearRate[title_key] = req.new_progress
        # 달성률 변경 시 완료 ↔ 미완료 이동
        if req.new_progress == 100:
            if title_key in incomplete:
                incomplete.remove(title_key)
            if title_key not in completed:
                completed.append(title_key)
        else:
            if title_key in completed:
                completed.remove(title_key)
            if title_key not in incomplete:
                incomplete.append(title_key)

    _sync_todo_list()
    return {"message": "수정 완료", "item": result}


@app.delete("/api/delete/{title}")
async def delete_todo(title: str):
    """제목으로 할 일 삭제"""
    if title not in incomplete and title not in completed:
        raise HTTPException(status_code=404, detail=f"'{title}' 항목을 찾을 수 없습니다.")

    for lst in [incomplete, completed]:
        if title in lst:
            lst.remove(title)
    deadline.pop(title, None)
    clearRate.pop(title, None)
    _sync_todo_list()

    return {"message": f"'{title}' 삭제 완료"}


@app.get("/api/todos")
async def get_todos():
    """전체 할 일 반환 (미완료 + 완료 분리)"""
    _sync_todo_list()
    return {
        "incomplete": [
            {"title": t, "deadline": deadline.get(t, ""), "progress": clearRate.get(t, 0)}
            for t in incomplete
        ],
        "completed": [
            {"title": t, "deadline": deadline.get(t, ""), "progress": clearRate.get(t, 0)}
            for t in completed
        ],
    }


@app.get("/api/search")
async def search_todos(keyword: str = Query(..., description="검색 키워드")):
    """키워드로 할 일 검색"""
    keyword_clean = keyword.strip().lower()
    if not keyword_clean:
        raise HTTPException(status_code=400, detail="검색어를 입력하세요.")

    all_titles = incomplete + completed
    results = []
    for title in all_titles:
        if keyword_clean in title.lower():
            results.append({
                "title": title,
                "deadline": deadline.get(title, ""),
                "progress": clearRate.get(title, 0),
                "status": "완료" if title in completed else "미완료",
            })

    return {"keyword": keyword, "count": len(results), "results": results}


@app.get("/api/chart")
async def get_chart():
    """달성률 바 차트를 PNG 이미지로 반환"""
    all_titles = incomplete + completed
    if not all_titles:
        raise HTTPException(status_code=404, detail="할 일이 없습니다.")

    rates = [clearRate.get(t, 0) for t in all_titles]
    img_bytes = visualize_task(all_titles, rates)

    return StreamingResponse(io.BytesIO(img_bytes), media_type="image/png")


@app.get("/api/calendar")
async def get_calendar(
    year:  int = Query(default=None),
    month: int = Query(default=None),
):
    """캘린더 데이터 반환 — 미완료 마감일만 표기"""
    now = datetime.now()
    y = year  if year  else now.year
    m = month if month else now.month

    data = get_calendar_data(y, m, deadline, completed)
    return {"year": y, "month": m, "weeks": data}


@app.get("/api/click_date")
async def click_date(
    day:   int = Query(...),
    year:  int = Query(default=None),
    month: int = Query(default=None),
):
    """날짜 클릭 시 해당 날짜의 미완료 태스크 반환"""
    now = datetime.now()
    y = year  if year  else now.year
    m = month if month else now.month

    tasks = get_tasks_on_date(day, y, m, deadline, completed, clearRate)
    return {"date": f"{y}-{m:02d}-{day:02d}", "tasks": tasks}
