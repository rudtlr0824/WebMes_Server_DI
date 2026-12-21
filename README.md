# JY Backend (FastAPI)

공사 관리 모바일/웹용 백엔드 API  
JWT 인증 기반 FastAPI 프로젝트

---

## 1. 실행 환경
- Python 3.11 이상
- Windows 기준
- MSSQL
- FastAPI + SQLAlchemy + pyodbc

---

## 2. 프로젝트 구조
JY/
├─ app/
│ ├─ core/ # JWT, security, dependencies
│ ├─ routers/ # auth, mobile API
│ ├─ services/ # 비즈니스 로직
│ ├─ schemas/ # 요청/응답 스키마
│ ├─ db/ # DB 세션
│ └─ main.py
├─ .env.example
├─ requirements.txt
└─ README.md

---

## 3. 설치 방법
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt


## 4. 환경변수
.env.example → .env 복사 후 값 입력

## 5. 실행
uvicorn app.main:app --reload

## 6. Swagger
http://127.0.0.1:8000/docs

## 7. 인증 방식
- JWT Bearer
- 로그인: POST /auth/login
- Authorization: Bearer <access_token>

## 8. 주요 API
- 공사목록: GET /mobile/const
- 공사상세: GET /mobile/const/detail
- 진행상태: GET /mobile/const/progress
- 진행상태 변경: PUT /mobile/const/state/update
