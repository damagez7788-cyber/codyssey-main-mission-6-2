# 서버가 화면을 만드는 학습 노트

강준권 · 코디세이 본과정 6-2.

Python 3.10 이상. FastAPI·Uvicorn·SQLAlchemy·Jinja2·python-multipart만 직접 의존하며 이 패키지의 필수 전이 의존성은 requirements.lock.txt에 고정합니다. ORM은 SQLAlchemy 2.x이며 SQLite 파일을 사용합니다. 단일 Note 모델은 id,title,content,status,created_at,updated_at 6개 필드입니다. 인증·관계는 6-3에서 별도 구현합니다.

## 과제 목표와 확인 위치

**노트 한 건이 화면에 나타나기까지** · 인용문은 코디세이의 과제 목표 원문입니다.

학습 노트를 하나 작성하고 저장한 뒤 다시 열어 보는 과정을 따라가면 브라우저와 서버, 데이터베이스가 각각 맡은 일을 확인할 수 있습니다.

### 1. 노트 상세 화면이 만들어지는 과정

> 브라우저 요청이 들어왔을 때 FastAPI 서버에서 "라우터 → 서비스 → 저장소 → 템플릿(뷰)"로 흐르는 과정을 말로 설명할 수 있다.

**쉽게 이해하기**

FastAPI는 브라우저의 요청을 받아 처리하는 파이썬 도구입니다. 제목을 누르면 주소를 담당하는 코드가 노트를 요청하고, 데이터베이스에서 꺼낸 내용을 화면 양식의 빈자리에 채워 돌려줍니다.

**구현 원리**

노트 제목을 누르면 브라우저가 해당 번호의 노트를 요청합니다. FastAPI의 **라우터**는 주소에 맞는 함수를 찾고, **서비스**는 **저장소**에 노트 조회를 요청합니다. 저장소가 데이터베이스에서 찾은 노트를 돌려주면 서비스가 존재 여부를 확인합니다. 라우터는 노트 내용을 **템플릿**이라는 화면 틀에 넣어 HTML로 돌려줍니다.

**예시와 확인 방법**

상세 주소를 처리하는 `detail`에서 `service.require`, `notes.get_note` 순서로 따라갑니다. 노트가 있으면 `detail.html`에 내용을 채우고, 없는 번호이면 404 오류와 안내 문구를 돌려줍니다.

**관련 소스코드**

- [상세 화면 요청 · `app/routers/notes.py` 21~22줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/routers/notes.py#L21-L22)
- [노트 존재 확인 · `app/services/notes.py` 10~13줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/services/notes.py#L10-L13)
- [번호로 조회 · `app/repositories/notes.py` 9줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/repositories/notes.py#L9)

### 2. 화면을 여는 GET과 내용을 바꾸는 POST

> GET과 POST의 역할 차이를 구분하고, 왜 분리해서 써야 하는지 설명할 수 있다.

**쉽게 이해하기**

새 글 양식을 열어 보기만 했는데 빈 글이 저장되면 곤란합니다. 화면을 보여 달라는 요청과 입력한 내용을 저장해 달라는 요청을 서로 구분합니다.

**구현 원리**

새 노트 화면을 열 때는 빈 양식만 필요합니다. 이때는 정보를 읽는 **GET**을 사용합니다. 저장 버튼을 눌러 새 글을 만들 때는 입력값을 **POST**로 보냅니다. 두 요청을 구분해 주소를 열거나 목록을 새로고침하는 것만으로 글이 바뀌지 않게 했습니다.

**예시와 확인 방법**

`GET /notes/new`는 작성 양식을 보여주고 `POST /notes`는 글을 저장합니다. 수정도 양식을 여는 요청과 변경 내용을 보내는 요청을 나눴습니다. 삭제는 POST로만 처리합니다.

**관련 소스코드**

- [작성 화면과 저장 · `app/routers/notes.py` 13~20줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/routers/notes.py#L13-L20)
- [수정과 삭제 · `app/routers/notes.py` 23~34줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/routers/notes.py#L23-L34)
- [목록과 검색 양식 · `app/templates/list.html` 1줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/templates/list.html#L1)

### 3. 입력한 제목과 내용이 서버로 전달되는 방법

> 폼 입력값이 서버로 전달되고, Pydantic 모델 또는 Form 파라미터로 다뤄지는 과정을 설명할 수 있다.

**쉽게 이해하기**

폼은 제목과 본문처럼 사용자가 값을 적는 양식입니다. 서버는 각 칸의 이름으로 값을 구분합니다. 제목 칸의 이름과 서버가 받는 이름을 나란히 보면 연결을 알 수 있습니다.

**구현 원리**

작성 양식의 칸마다 이름을 붙였습니다. 저장을 누르면 브라우저가 각 이름과 입력값을 함께 보냅니다. 서버에서는 FastAPI의 `Form`으로 제목(`title`), 본문(`content`), 상태(`status`)를 받아 검사합니다.

**예시와 확인 방법**

제목에 공백만 입력하면 서버는 422 응답과 함께 입력한 내용과 오류 안내를 양식에 다시 표시합니다. 제목은 1~100자, 내용은 1~5,000자이며 상태는 학습 중, 실습 중, 정리 완료 중 하나여야 합니다.

**관련 소스코드**

- [양식의 입력 이름 · `app/templates/form.html` 1줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/templates/form.html#L1)
- [서버에서 받는 값 · `app/routers/notes.py` 15~19줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/routers/notes.py#L15-L19)
- [입력 검사 · `app/services/notes.py` 5~9줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/services/notes.py#L5-L9)
- [빈 제목 검사 · `tests/test_http.py` 54줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/tests/test_http.py#L54)

### 4. 저장 후 새로고침해도 글이 한 건만 남는 이유

> PRG(Post-Redirect-Get) 패턴을 적용해야 하는 이유를 설명할 수 있다.

**쉽게 이해하기**

저장한 직후 새로고침하면 마지막 요청이 반복됩니다. 마지막 요청을 ‘이 글을 보여 주세요’로 바꿔 두면 새로고침할 때 같은 글을 또 등록하지 않습니다.

**구현 원리**

저장이 성공하면 서버는 303 응답으로 새 노트의 상세 주소를 알려 줍니다. 브라우저는 그 주소를 GET으로 다시 엽니다. 이 순서를 **PRG(Post → Redirect → Get)**라고 합니다. 이제 새로고침하면 마지막 조회만 반복되므로 작성 요청을 다시 보내지 않습니다.

**예시와 확인 방법**

테스트에서는 저장 후 받은 주소를 여러 번 열고 데이터베이스에 노트가 한 건인지 확인합니다. 이 방식은 결과 화면을 새로고침할 때의 재전송을 막습니다. 저장 버튼을 연속으로 눌러 요청을 두 번 보내는 경우에는 별도 처리가 필요합니다.

**관련 소스코드**

- [저장 후 상세 주소로 이동 · `app/routers/notes.py` 18~22줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/routers/notes.py#L18-L22)
- [반복 조회 후 건수 확인 · `tests/test_http.py` 47~52줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/tests/test_http.py#L47-L52)
- [브라우저 확인 기록 · `evidence/browser-checks.md` 3~4줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/evidence/browser-checks.md?plain=1#L3-L4)

### 5. 노트 한 종류로 등록·조회·수정·삭제를 처리한 방법

> SQLAlchemy ORM으로 단일 모델 CRUD가 동작하는 원리를 "내 코드 구조"를 근거로 설명할 수 있다.

**쉽게 이해하기**

노트 한 건을 파이썬에서 다룰 때는 객체, 표에서 볼 때는 한 행이라고 부릅니다. SQLAlchemy가 둘을 연결해 주므로 같은 노트를 만들고 찾고 고치고 지울 수 있습니다.

**구현 원리**

SQLAlchemy의 **ORM**은 파이썬 객체와 데이터베이스 표의 행을 연결합니다. `Note` 객체 하나가 `notes` 표의 글 한 건입니다. 등록할 때는 새 객체를 만들고, 조회할 때는 번호로 찾습니다. 수정할 때는 찾은 객체의 값을 바꾸고, 삭제할 때는 그 객체를 삭제 대상으로 지정합니다.

**예시와 확인 방법**

저장소의 `commit`은 변경을 확정하고 `refresh`는 저장된 값을 다시 읽어 옵니다. 테스트에서 작성한 글을 수정한 뒤 같은 주소에서 바뀐 본문을 확인하고, 삭제 후에는 그 주소가 404를 반환하는지 확인합니다.

**관련 소스코드**

- [노트와 표의 연결 · `app/models.py` 7~14줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/models.py#L7-L14)
- [새 객체와 기존 객체 수정 · `app/services/notes.py` 14~18줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/services/notes.py#L14-L18)
- [조회·저장·삭제 · `app/repositories/notes.py` 5~11줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/app/repositories/notes.py#L5-L11)
- [수정과 삭제 확인 · `tests/test_http.py` 55~56줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/tests/test_http.py#L55-L56)
- [HTTP 자동 검사 기록 · `evidence/tests.txt` 1~9줄](https://github.com/damagez7788-cyber/codyssey-main-mission-6-2/blob/main/evidence/tests.txt#L1-L9)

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

## SSR 요청에서 DB까지 이어지는 과정

브라우저에서 /notes/new를 GET하면 200 응답으로 Jinja 양식을 받습니다. 양식에는 CSRF 토큰과 제목·내용·상태가 있습니다. POST의 URL 인코딩된 본문 → FastAPI Form()에서 각 이름·값 읽기 → web.csrf_check → 서비스 입력 검증 → 저장소 → 세션 커밋 → 303 Location → 브라우저의 새 GET 순으로 처리합니다. 303은 폼 저장을 다시 전송하지 않고 GET으로 결과를 조회하게 하는 선택입니다. 새로고침은 그 GET을 반복합니다. 토큰 없이 직접 POST하면 CSRF 검사가 실패합니다. 없는 노트 ID는 app/main.py의 오류 핸들러에서 error.html과 404로 표시합니다.

| 모델 필드 | 선택 이유 |
| --- | --- |
| id | 번호가 바뀌지 않아 상세 URL과 조회의 기본 키로 쓸 수 있음 |
| title와 content | 목록 검색용 제목은 100자, 상세 본문은 여러 줄을 담는 Text |
| status | 진행 흐름의 문자열 값. 허용 값은 서비스에서 검사 |
| created_at과 updated_at | UTC ISO 문자열로 생성·내용 수정 시점을 확인 |

app/repositories/notes.py에서 list_notes()는 select와 db.scalars로 결과를, get_note()는 db.get으로 선택한 1건을 읽습니다. save()의 add는 신규 객체를 세션에 붙이고, 이미 붙어 있는 기존 객체는 업데이트할 변경을 추적합니다. commit은 그 트랜잭션을 확정하고 refresh는 DB에서 저장된 값을 다시 읽습니다. delete()는 db.delete로 삭제 예정 표시 후 commit으로 반영합니다. 라우터는 HTTP와 화면 전환, services는 길이·허용 상태 같은 업무 규칙, repositories는 SQLAlchemy 접근을 맡습니다. 모두 라우터에 모으면 새 API에서도 검증을 다시 구현해 HTML과 API의 동작이 달라지거나, DB 없이 검증만 시험하기 어려워집니다.

| 이후 요구 | 바뀌는 부분과 유지되는 부분 |
| --- | --- |
| 다른 DB | DATABASE_URL과 드라이버, 스키마 이전을 조정. SQLite 연결용 옵션은 분리하고 저장소를 다시 시험 |
| 저자 관계 | User 테이블과 notes.user_id FK·인덱스 추가, 기존 노트 소유자 이관. 조회 저장소에 사용자 조건, 서비스에 소유 확인, 템플릿에 표시 추가 |
| SSR → REST | Form과 Jinja·303 대신 요청/응답 DTO와 JSON·201/204/4xx, 브라우저 화면은 API로 통신. 모델·저장소·검증은 재사용하고 인증 정책은 새 클라이언트에 맞춰 확인 |

서버 시작 후 Uvicorn의 startup complete와 listening 주소를 확인합니다. GET /가 200인지, CRUD는 tests/test_http.py에 있는 실제 HTTP 호출이 데이터 저장 뒤 재시작까지 통과하는지 확인합니다. 기본 SQLite 파일은 DATABASE_URL 미설정 시 app/database.py가 결정하며 파일 목록과 README의 경로를 대조합니다. POST 원시 요청을 시험할 때는 GET에서 쿠키와 토큰을 함께 받은 뒤 form 본문을 보냅니다.
