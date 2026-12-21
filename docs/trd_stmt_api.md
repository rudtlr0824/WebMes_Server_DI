# 거래명세서 목록 조회 API

## 구현

- 신규 Schema: `app/schemas/sal/trd_stmt_schema.py`
- 신규 Service: `app/services/sal/trd_stmt_service.py`
- 신규 Router: `app/routers/sal/trd_stmt_router.py`
- 메인 등록: `app/main.py` import 및 include_router 추가
- 자동 테스트: `tests/test_trd_stmt_api.py`

`GET /sal/trd/stmt/list`를 제공한다. 기존 판매관리 API의 `/sal/.../list`, `items` 응답 및 `SAL - ...` 태그를 따른다. 태그는 `SAL - 거래명세서 발행`, Summary는 `Get Trade Statement List`다. camelCase/Decimal 매핑과 SQLAlchemy 바인딩은 판매출고 이력 모듈을 참고했다.

## 입력과 인증

| Query | 필수 | 설명 |
|---|---|---|
| fmDt | Y | 출고 시작일자, YYYY-MM-DD |
| toDt | Y | 출고 종료일자, YYYY-MM-DD |
| coNo | N | 거래처코드, 최대 50자 |

`get_current_user`와 기존 `get_db`를 사용한다. 채널은 로그인 정보의 `chnlCd`에서만 가져온다. 채널/검색어를 API 입력 필드로 정의하지 않았다. 추가 Query의 chnlCd를 보내도 DB 파라미터에 반영되지 않는다.

거래처 미입력/공백 및 기존 규칙의 null/none/undefined 문자열은 None으로 정규화한다. 날짜 형식/필수값 오류는 FastAPI 422, 역전 기간과 종료일 9999-12-31은 400, 로그인 채널 누락은 401이다. DB 오류는 메인 앱의 기존 공통 예외 처리기를 사용한다.

다음 호출을 SQLAlchemy text의 이름 바인딩으로 수행한다. 날짜는 isoformat()으로 전달한다. 세션 종료는 get_db가 담당하고 서비스에서 commit/rollback/별도 연결을 추가하지 않는다.

```sql
EXEC dbo.SP_SAL_TRD_STMT_LIST
     @CHNL_CD = :chnl_cd,
     @FM_DT = :fm_dt,
     @TO_DT = :to_dt,
     @CO_NO = :co_no
```

## 응답 매핑

정상 응답은 `{"items": [...]}`, 빈 결과는 `{"items": []}`다. API에서 금액을 계산하지 않는다.

| DB | JSON | 타입 |
|---|---|---|
| RN | rn | int |
| INSRL_NO | insrlNo | str |
| INSRL_SEQ | insrlSeq | Decimal |
| SL_RLSE_NO | slRlseNo | str 또는 null |
| SL_RLSE_DT | slRlseDt | str 또는 null |
| INAUD_DT | inaudDt | str 또는 null |
| CO_NO | coNo | str 또는 null |
| CO_NM | coNm | str 또는 null |
| ITM_CD | itmCd | str 또는 null |
| ITM_NM | itmNm | str 또는 null |
| SL_ITM_QTY | slItmQty | Decimal 또는 null |
| INAUD_QTY | inaudQty | Decimal 또는 null |
| ITM_PRC | itmPrc | Decimal 또는 null |
| SUPPLY_AMT | supplyAmt | Decimal 또는 null |
| TAX_AMT | taxAmt | Decimal 또는 null |
| TOTAL_AMT | totalAmt | Decimal 또는 null |
| INAUD_RMK | inaudRmk | str 또는 null |

Decimal은 기존 판매출고 Schema처럼 Pydantic 기본 직렬화를 사용한다. 현재 Pydantic v2의 JSON에서는 문자열로 반환된다(예: `"123.456"`). int/float 변환, 소수점 절삭, NULL의 0원 대체를 하지 않는다. 날짜는 프로시저가 반환한 문자열을 유지한다.

## 검증 결과 — 2026-10-19

### 자동 테스트

실제 메인 FastAPI 앱에 DB/인증 의존성을 테스트용으로 대체한 HTTP 테스트 9건을 추가했고 모두 통과했다. 기존 테스트를 포함한 전체 26건도 통과했다.

- 전체 17필드 매핑, 소수 Decimal/0/NULL 보존
- 저장된 금액이 계산식과 다르더라도 그대로 전달함
- 거래처 없음/공백/실제 코드/SQL 문자열의 안전한 바인딩
- 빈 결과 정상 응답
- 잘못된 날짜, 필수 날짜 누락, 역전 기간, 최대 종료일, 거래처 길이 제한
- 같은 날짜 조회, 로그인 채널 사용 및 Query 채널 덮어쓰기 방지
- 로그인 채널 누락, 인증 없는 요청 차단
- 기존 DB 오류 처리기의 안전한 오류 응답
- 실제 앱에서 중복 없는 GET 라우트 등록, OpenAPI 태그/Summary/3개 Query/인증/17개 응답 필드 확인

환경: 시스템 Python에는 multipart가 없고 프로젝트 .venv에는 TestClient용 httpx가 없어 단독 실행은 실패했다. 설치/의존성 파일 변경 없이 .venv의 앱 패키지와 시스템에 설치된 httpx를 함께 사용해 실행했다. 재현 명령:

```powershell
python -c "import sys,unittest; from pathlib import Path; sys.path.insert(0,str(Path('.venv/Lib/site-packages').resolve())); result=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

프로젝트 .venv만으로도 app.main import와 OpenAPI 생성은 성공했다.

### 실제 KSTD 읽기 전용 검증

제한 환경의 첫 접속은 SQLSTATE 08001로 실패했으나, 승인된 제한 환경 밖의 읽기 전용 실행은 성공했다.

1. C250915-SY / 2021-01-01~2030-01-01 / 거래처 전체: 프로시저 직접 실행 결과 **9행**과 서비스의 **17개 필드 전체 일치**.
2. 같은 조건의 실제 DB 기반 HTTP 요청: **200 / 9행**, 서비스 직렬화 결과 전체 일치.
3. 위 결과에 존재하는 거래처 하나를 선택한 HTTP 요청: **200 / 2행**, 전체 결과에서 해당 거래처를 선택한 값과 모든 필드 일치. 거래처코드는 보고서에 노출하지 않았다.
4. 9998-01-01 하루 조회: **200 / 빈 items** 확인.

실제 DB 기반 HTTP 검증에서는 get_db를 실제 SessionLocal로 연결하고, 로그인 정보만 테스트 의존성으로 C250915-SY에 고정했다. 실제 Bearer 토큰 로그인/로그인 세션 연동을 검증한 것은 아니다. 두 번째 실제 채널 데이터의 분리 여부는 실데이터로 검증하지 않았고, 서버 채널 바인딩을 자동 테스트로 확인했다. 특정 거래처 검증은 데이터가 있는 전체 테스트 기간으로 수행했으며, 2026년 한정 거래처 시나리오는 별도로 실행하지 않았다.

브라우저 Swagger UI 수동 클릭 테스트 및 프론트엔드 연동은 하지 않았다. OpenAPI 문서와 실제 앱 TestClient 요청으로 확인했다. API 값의 전달 일치를 검증했으며 기존 프로시저의 금액 업무 규칙/내부 JOIN 정확성을 재검증한 작업은 아니다.

## 변경 범위

SQL 프로시저/테이블/기존 판매관리 API 코드는 변경하지 않았다. 실제 DB에서는 설치된 조회 프로시저만 호출했고 DB 데이터 또는 정의를 변경하지 않았다. 프로시저 생성 완료는 사용자 제공 상태를 기준으로 하며, 이번 작업에서 배포하지 않았다. 메인 앱에는 신규 라우터 등록만 추가했다. 발행이력/발행번호/인쇄 API는 구현하지 않았다.
