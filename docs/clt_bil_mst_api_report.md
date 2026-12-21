# 수금관리 수주 목록 조회 API 구현 결과

작업일: 2026-10-19

## 구현 및 변경 파일

- 신규 Schema: `app/schemas/sal/clt_bil_mst_schema.py`
- 신규 Service: `app/services/sal/clt_bil_mst_service.py`
- 신규 Router: `app/routers/sal/clt_bil_mst_router.py`
- 수정: `app/main.py` — 라우터 import 및 include_router 등록
- 신규 테스트: `tests/test_clt_bil_mst_api.py`
- 신규 보고서: `docs/clt_bil_mst_api_report.md`

기존 거래명세서 API의 Schema / Service / Router 구조, DB Session, 인증, 공통 예외 처리 및 Pydantic Decimal 직렬화를 적용했다. 기존 SQL 프로시저와 테이블은 변경하지 않았다.

## API 계약

- 경로: `GET /sal/clt/bil/mst/list`
- Swagger Tag: `SAL - 수금관리`
- Summary: `Get Collection Sales Order List`
- 필수 Query: `fmDt`, `toDt` (YYYY-MM-DD)
- 선택 Query: `coNo` (최대 50자, 미입력 시 전체 거래처)
- `get_current_user`로 인증하고 `current_user["chnlCd"]`만 DB에 전달한다. `chnlCd`는 Query 및 OpenAPI 입력 항목에 없다.
- 잘못된 날짜 및 필수값 누락은 422, 역전 기간은 400, 로그인 채널 누락은 401을 반환한다. 기존 거래명세서 API와 동일하게 종료일 9999-12-31을 400으로 거절한다.
- 응답은 `{"items": [...]}`이며 결과가 없으면 HTTP 200과 빈 배열을 반환한다.
- 금액은 재계산하거나 반올림하지 않는다. Decimal은 기존 API와 동일하게 JSON 문자열로 직렬화하며 NULL은 null로 유지한다. 수금상태도 원문 그대로 반환한다.

SQLAlchemy `text()` 및 바인딩 파라미터로 아래 프로시저를 호출한다. 날짜는 입력받은 기간 그대로 ISO 문자열로 전달한다.

```sql
EXEC dbo.SP_SAL_CLT_BIL_MST_LIST
     @CHNL_CD = :chnl_cd,
     @FM_DT = :fm_dt,
     @TO_DT = :to_dt,
     @CO_NO = :co_no
```

| SQL 컬럼 | 응답 필드 |
|---|---|
| RN | rn |
| SL_RLSE_NO | slRlseNo |
| SL_RLSE_DT | slRlseDt |
| CO_NO | coNo |
| CO_NM | coNm |
| SUPPLY_AMT | supplyAmt |
| TAX_AMT | taxAmt |
| SL_AMT | slAmt |
| CLT_AMT | cltAmt |
| RMN_AMT | rmnAmt |
| CLT_ST | cltSt |

## 검증 결과 및 한계

전체 자동 테스트 35개 통과 (신규 9개, 기존 26개). 신규 테스트는 11개 필드 매핑, Decimal 정밀도 및 NULL, 다섯 가지 상태 전달, 거래처 바인딩과 정규화, 빈 결과, 날짜 오류, 인증과 로그인 채널 강제 사용, 공통 DB 예외 처리, OpenAPI 등록 및 중복 경로 부재를 확인한다. 상태별 테스트는 DB가 반환한 값을 그대로 전달하는지 검증하며 프로시저 내부 상태 계산의 정확성을 검증하지 않는다.

메인 앱의 OpenAPI에서 신규 경로, Tag, Summary, 세 Query, 인증 및 11개 응답 속성을 확인했다. 기존 거래명세서 테스트 9개와 인증/공지 파일 테스트 17개가 모두 통과했고 기존 수주현황 경로도 유지된다. 다른 판매관리 API의 실DB 동작은 미검증이다.

가상환경에 httpx가 없어 기본 unittest 실행은 import 오류가 발생했다. 패키지 설치는 배포본을 찾지 못해 실패했다. 이미 로컬 Anaconda에 설치된 httpx를 테스트 프로세스의 모듈 검색 경로에 추가하여 다음 명령으로 35개 테스트를 실행했다. 의존성 파일이나 영구 환경설정은 변경하지 않았다.

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

프로젝트 기존 DB 설정으로 timeout=5 연결을 시도했으나 ODBC Driver 18의 SQLSTATE 08001 / SSL Provider 오류(Encryption not supported on the client)로 연결에 실패했다. 따라서 실제 KSTD 프로시저 조회, SQL/API 결과 비교, 수주번호별 1행 여부, 실DB 거래처 필터 및 채널 격리, 실제 상태별 금액 검증은 수행하지 못했다. Mock 검증으로는 API의 바인딩과 결과 전달만 확인할 수 있다. 운영 DB 테스트 데이터 생성 및 DB 변경은 수행하지 않았다.
