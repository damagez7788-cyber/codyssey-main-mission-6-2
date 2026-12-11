# 서버가 화면을 만드는 학습 노트

강준권 · 코디세이 본과정 6-2 · 작성·실행 지원: 루미짱(Codex).

Python 3.10 이상. FastAPI·Uvicorn·SQLAlchemy·Jinja2·python-multipart만 직접 의존하며 이 패키지의 필수 전이 의존성은 requirements.lock.txt에 고정합니다. ORM은 SQLAlchemy 2.x이며 SQLite 파일을 사용합니다. 단일 Note 모델은 id,title,content,status,created_at,updated_at 6개 필드입니다. 인증·관계는 6-3에서 별도 구현합니다.

## 설치·실행

```sh
python3 -m venv .venv
# Ubuntu: source .venv/bin/activate
# Windows PowerShell: .venv/Scripts/Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

`venv`는 이 프로젝트용 분리 환경을 만들고, pip의 `-r`은 명시된 패키지를 설치합니다. uvicorn은 웹서버이고 `app.main:app`은 app/main.py의 FastAPI 객체를 가리킵니다. `--host 127.0.0.1`은 이 컴퓨터에서만 접속 허용, `--port 8000`은 접속 포트입니다. 브라우저에서 http://127.0.0.1:8000 을 엽니다. `Application startup complete`는 실행 준비 완료, HTTP `200`은 화면 조회 성공, `303 See Other`는 저장 후 다른 주소로 이동하라는 응답입니다. 종료는 Ctrl+C입니다.

검증에 사용한 실제 Python·패키지 버전은 evidence/environment.txt에 남깁니다. requirements.txt는 직접 사용하는 패키지 버전을, requirements.lock.txt는 전이 의존성까지 고정한 재현 목록입니다.

## 화면과 흐름

| 주소 | 기능 |
|---|---|
| GET / | 서비스 설명·목록/작성 링크 |
| GET /notes | 목록·제목 검색·자료 없음 안내 |
| GET /notes/new | 새 노트 폼 |
| POST /notes | 검증 후 DB 저장·303 상세로 이동 |
| GET /notes/{id} | 모든 6개 필드와 수정·삭제·목록 링크 |
| GET /notes/{id}/edit | 기존 값이 채워진 수정 폼 |
| POST /notes/{id} | 수정·303 상세로 이동 |
| POST /notes/{id}/delete | 삭제·303 목록으로 이동 |

폼은 HTML Form + FastAPI Form으로 받습니다. POST 처리 후 RedirectResponse(303)를 사용하므로 이동한 화면에서 새로고침해도 같은 POST가 다시 저장되지 않습니다. 제목·내용·상태를 서버에서 검증하며 오류는 입력을 유지한 422 화면입니다. 없는 id는 복구 링크가 있는 404 안내를 보여줍니다. 이중 제출 CSRF 쿠키·폼 값을 비교하고 Origin이 있으면 같은 사이트인지 확인합니다. Jinja 자동 이스케이프로 입력 HTML을 실행하지 않습니다. 삭제는 POST이며 실습용 데이터에서만 사용합니다.

## 구조와 DB

routers는 요청/응답, services는 검증·업무 규칙, repositories는 ORM 접근, models는 테이블, templates는 HTML입니다. Depends(get_db)로 요청마다 DB 세션을 열고 닫습니다. 파일 기본 위치는 프로젝트의 data.sqlite3이며 서버 재시작 후에도 남습니다. DATABASE_URL 환경변수로 별도 시험 파일을 지정할 수 있습니다. 모든 연결은 FK 검사를 켭니다.

```sh
python -c "import sqlite3; db=sqlite3.connect('data.sqlite3'); print(db.execute('SELECT id,title,status FROM notes').fetchall())"
```

위 명령은 DB 파일의 notes 테이블을 직접 조회해 화면만 바뀐 것이 아니라 저장됐는지 확인합니다. `(번호, 제목, 상태)` 목록이면 조회 성공입니다. 파일을 지우면 기록이 사라지므로 기존 자료를 초기화하지 마세요.

## 검증·학습

tests는 표준 urllib로 실제 임시 서버를 열어 생성·상세·수정·삭제·404·입력 오류·CSRF·HTML 이스케이프·서버 재시작 후 저장을 검사합니다. HTTPX 등 별도 테스트 패키지를 설치하지 않습니다. 결과는 evidence에 기록합니다.

질문: SSR과 브라우저에서 DOM을 만드는 방식은 어떻게 다른가? 303으로 이동하면 새로고침 중복 등록이 왜 줄어드는가? 라우터에서 SQL을 직접 실행하지 않고 나눈 이유는? Depends가 DB 세션에 어떤 도움을 주는가?

참고: https://fastapi.tiangolo.com/advanced/templates/ · https://docs.sqlalchemy.org/en/20/orm/quickstart.html
외부 배포·코디세이 공식 평가 요청은 별도 단계입니다.
