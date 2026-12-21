# 수금 내역 목록 조회 API 구현 결과

작업일: 2026-10-19

## 변경 파일

- 신규 Schema: `app/schemas/sal/clt_bil_list_schema.py`
- 신규 Service: `app/services/sal/clt_bil_list_service.py`
- 신규 Router: `app/routers/sal/clt_bil_list_router.py`
- 신규 테스트: `tests/test_clt_bil_list_api.py`
- 신규 보고서: `docs/clt_bil_list_api_report.md`
- 기존 파일 수정: `app/main.py` — 신규 Router import 및 include_router 추가

기존 수금 수주 목록 Schema/Service/Router를 확인하고 같은 SQLAlchemy Session, 인증, 바인딩, 응답 매핑 및 공통 예외 처리 패턴을 적용했다. 기존 등록·수정·수주 목록 API 파일과 SQL 프로시저·테이블은 변경하지 않았다.

## API 및 Query

`GET /sal/clt/bil/list`를 메인 앱 및 OpenAPI에 등록했다. Swagger Tag는 `SAL - 수금관리`, Summary는 `Get Collection List`이다. 설명에 수금일자 기준 검색 및 수금번호당 1행 반환을 명시했다. 기존 GET 수주 목록, POST 등록, PUT 수정 경로도 유지된다.

| Query | 필수 | 타입/제한 | DB 파라미터 |
|---|---|---|---|
| fmDt | Y | date, YYYY-MM-DD | @FM_DT |
| toDt | Y | date, YYYY-MM-DD | @TO_DT |
| coNo | N | str, 최대 20자 | @CO_NO |
| cltBilNo | N | str, 최대 20자, 부분 검색 | @CLT_BIL_NO |
| areaCd | N | str, 최대 20자 | @AREA_CD |

로그인 `get_current_user`의 `current_user["chnlCd"]`를 @CHNL_CD로 전달한다. chnlCd는 Query 및 OpenAPI 입력에 노출하지 않으며 같은 이름의 추가 Query를 전달해도 로그인 채널을 대체하지 않는다. 로그인 채널 누락은 401이다.

선택 조건 미입력 및 공백은 None으로 전달한다. 기존 수주 목록 정책과 동일하게 문자열 null/none/undefined도 None으로 정규화한다. 나머지 검색어는 trim 후 바인딩하며 LIKE 검색식이나 별도의 Python 필터를 추가하지 않는다. 모든 조건은 DB에서 처리한다.

날짜 형식/누락 오류 및 선택 조건 길이 초과는 422, 역전 기간은 400을 반환하며 DB를 조회하지 않는다. 기존 목록 Service와 동일하게 종료일 9999-12-31은 400으로 거부한다. 날짜 범위는 임의로 변경하지 않고 isoformat()으로 전달한다.

## 호출 및 응답 매핑

SQLAlchemy `text()`와 `db.execute()`로 아래 프로시저를 한 번 실행하고 `result.mappings().all()`을 매핑한다. 조회 전용이며 Service에서 commit, DML, 금액·건수 집계나 중복 제거를 하지 않는다.

```sql
EXEC dbo.SP_SAL_CLT_BIL_LIST
     @CHNL_CD = :chnl_cd,
     @FM_DT = :fm_dt,
     @TO_DT = :to_dt,
     @CO_NO = :co_no,
     @CLT_BIL_NO = :clt_bil_no,
     @AREA_CD = :area_cd
```

응답은 `{"items": [...]}`이며 빈 결과는 HTTP 200과 `{"items": []}`이다. DB가 반환한 수금번호별 한 행을 그대로 매핑한다. 각 필드에 한글 설명을 제공하고 목록 전체 Swagger Example을 등록했다.

| SQL 컬럼 | 응답 필드 | Python 타입 |
|---|---|---|
| RN | rn | int |
| CLT_BIL_NO | cltBilNo | str 또는 None |
| CLT_BIL_DT | cltBilDt | date 또는 None |
| AREA_CD | areaCd | str 또는 None |
| CO_NO | coNo | str 또는 None |
| CO_NM | coNm | str 또는 None |
| CLT_CD | cltCd | str 또는 None |
| BANK_ACCT_CD | bankAcctCd | str 또는 None |
| BANK_ACCT_NM | bankAcctNm | str 또는 None |
| CLT_USR_NM | cltUsrNm | str 또는 None |
| CLT_AMT | cltAmt | Decimal 또는 None |
| DTL_CNT | dtlCnt | int 또는 None |
| DTL_CLT_AMT | dtlCltAmt | Decimal 또는 None |
| BIL_RMK | bilRmk | str 또는 None |
| CRE_USR_ID | creUsrId | str 또는 None |
| CRE_DT | creDt | datetime 또는 None |
| UPD_USR_ID | updUsrId | str 또는 None |
| UPD_DT | updDt | datetime 또는 None |

Decimal은 기존 Pydantic 응답 정책처럼 정밀도를 보존한 JSON 문자열로 직렬화한다. 두 금액이 서로 달라도 보정하지 않는다. NULL은 JSON null이다. 수금일자는 YYYY-MM-DD, 등록·수정일시는 Pydantic 기본 ISO 8601(예: 2026-10-19T17:30:00)로 반환하며 시간대를 임의로 붙이거나 변환하지 않는다. DB의 date/datetime 객체와 날짜/일시 문자열 입력을 모두 테스트했다.

ValueError는 기존 Router처럼 400으로 변환하고 DB 예외는 공통 handler에 맡긴다. 시스템 DB 오류는 연결 정보를 숨긴 500을 반환한다.

## 검증 결과

전체 테스트 70개 통과: 신규 12개 + 기존 58개.

- 18개 컬럼 매핑, 마스터·디테일 금액 불일치 원본 유지, 최대 정밀도, NULL, 날짜/일시 직렬화
- 거래처·수금번호·영업지역 개별 및 동시 바인딩, 공백/미입력 처리, 검색어 문자열 바인딩과 Python LIKE 처리 부재
- 빈 목록, 필수 날짜 누락·형식 오류·역전 기간, 조건 길이 초과
- 인증 필요, 로그인 채널 사용과 Query에 의한 대체 방지, 공통 안전 오류 처리
- 신규 OpenAPI 필드·태그·Summary·인증·중복 경로 부재와 기존 수금 API 경로 유지

기존 수금등록·수금수정·수주 목록·거래명세서 및 인증/공지 파일 테스트도 모두 통과했다. 가상환경에 없는 httpx는 기존 로컬 Anaconda 설치를 테스트 프로세스에서만 참조했다. 실행 명령:

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

## 실제 DB 결과 및 미검증 사항

기존 DB 설정으로 timeout=5 연결 후 C250915-SY / 2026-01-01~2026-12-31 / 선택 조건 NULL로 직접 프로시저 조회를 시도했다. 연결 단계에서 SQLSTATE 08001이 발생해 프로시저는 실행되지 않았다. 따라서 SQL 실행 결과와 API 실데이터 비교는 미완료다. DB 데이터 수정은 하지 않았다.

실제 날짜/거래처/영업지역 필터, 수금번호 부분 검색, 채널 격리, 수금번호별 1행 및 DB 집계 정확성은 실DB 미검증이다. Mock은 해당 조건이 바인딩되는지와 DB 결과가 그대로 전달되는지를 확인하며 프로시저 내부 로직을 증명하지 않는다. 실제 반환 타입 및 NULL 가능성도 연결 후 확인이 필요하다. 기존 API 회귀 테스트는 Mock 기반이며 다른 판매관리 API의 실DB 동작은 미검증이다.
