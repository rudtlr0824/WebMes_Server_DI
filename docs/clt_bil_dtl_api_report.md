# 수금 상세 조회 API 구현 결과

작업일: 2026-10-19

## 변경 파일 및 API

- 신규 `app/schemas/sal/clt_bil_dtl_schema.py`
- 신규 `app/services/sal/clt_bil_dtl_service.py`
- 신규 `app/routers/sal/clt_bil_dtl_router.py`
- 신규 `tests/test_clt_bil_dtl_api.py`
- 신규 `docs/clt_bil_dtl_api_report.md`
- 수정 `app/main.py`: Router import 및 include_router 등록

`GET /sal/clt/bil/detail/{cltBilNo}`를 등록했다. Swagger Tag는 `SAL - 수금관리`, Summary는 `Get Collection Detail`이다. 요청 파라미터 설명·호출 예시와 마스터 및 두 디테일을 포함한 응답 Example을 제공한다. 기존 목록·수정 API를 확인하고 같은 Session, 인증, Decimal/날짜 직렬화 및 공통 오류 처리 패턴을 사용했다.

## 입력과 프로시저 호출

| 입력 | 필수/제한 | 프로시저 파라미터 |
|---|---|---|
| 로그인 chnlCd | 인증 정보에서 추출 | @CHNL_CD |
| Query areaCd | 필수, 최대 20자, 공백 불가 | @AREA_CD |
| Path cltBilNo | 필수, 최대 20자, 공백 불가 | @CLT_BIL_NO |

기존 `get_current_user`의 `current_user["chnlCd"]`를 사용한다. 채널 Query/Path 입력은 제공하지 않으며 추가 chnlCd Query로 로그인 채널을 대체할 수 없다. 로그인 채널 누락은 401이다. 빈 입력/길이 오류/areaCd 누락은 422, 공백만 있는 입력은 400이며 DB를 호출하지 않는다. 입력은 trim 후 바인딩한다.

SQLAlchemy `text()`와 `db.execute(...).mappings().all()`로 다음 조회만 수행한다.

```sql
EXEC dbo.SP_SAL_CLT_BIL_DTL_LIST
     @CHNL_CD = :chnl_cd,
     @AREA_CD = :area_cd,
     @CLT_BIL_NO = :clt_bil_no
```

## 응답 및 전체 컬럼 매핑

요청서는 26개라고 명시하지만 표에 나열된 컬럼은 실제로 **28개**이다. 표의 모든 컬럼을 마스터 15개·디테일 13개로 빠짐없이 매핑했다. 실제 DB 컬럼 수는 연결 오류로 확인하지 못했다.

첫 행의 마스터를 최상위에 한 번 반환하고 전체 조회 행을 DB 순서 그대로 details 배열에 매핑한다. 별도 정렬·집계·금액 보정은 하지 않는다. `cltBilSeq` 또는 `slRlseNo`가 NULL인 행은 제외한다. LEFT JOIN 결과에 마스터만 있으면 정상 마스터와 details=[]를 반환한다.

| SQL 컬럼 | 응답 위치/필드 | Python 타입 |
|---|---|---|
| CLT_BIL_NO | 최상위 cltBilNo | str |
| CLT_BIL_DT | 최상위 cltBilDt | date 또는 None |
| AREA_CD | 최상위 areaCd | str 또는 None |
| CO_NO | 최상위 coNo | str 또는 None |
| CO_NM | 최상위 coNm | str 또는 None |
| CLT_CD | 최상위 cltCd | str 또는 None |
| BANK_ACCT_CD | 최상위 bankAcctCd | str 또는 None |
| BANK_ACCT_NM | 최상위 bankAcctNm | str 또는 None |
| CLT_USR_NM | 최상위 cltUsrNm | str 또는 None |
| MST_CLT_AMT | 최상위 mstCltAmt | Decimal 또는 None |
| BIL_RMK | 최상위 bilRmk | str 또는 None |
| CRE_USR_ID | 최상위 creUsrId | str 또는 None |
| CRE_DT | 최상위 creDt | datetime 또는 None |
| UPD_USR_ID | 최상위 updUsrId | str 또는 None |
| UPD_DT | 최상위 updDt | datetime 또는 None |
| RN | details[].rn | int 또는 None |
| CLT_BIL_SEQ | details[].cltBilSeq | Decimal 또는 None |
| SL_RLSE_NO | details[].slRlseNo | str 또는 None |
| SL_RLSE_DT | details[].slRlseDt | date 또는 None |
| SUPPLY_AMT | details[].supplyAmt | Decimal 또는 None |
| TAX_AMT | details[].taxAmt | Decimal 또는 None |
| SL_AMT | details[].slAmt | Decimal 또는 None |
| CLT_AMT | details[].cltAmt | Decimal 또는 None |
| CLT_RMK | details[].cltRmk | str 또는 None |
| TOTAL_CLT_AMT | details[].totalCltAmt | Decimal 또는 None |
| OTHER_CLT_AMT | details[].otherCltAmt | Decimal 또는 None |
| RMN_AMT | details[].rmnAmt | Decimal 또는 None |
| MAX_EDIT_AMT | details[].maxEditAmt | Decimal 또는 None |

Decimal은 기존 API처럼 JSON 문자열로 직렬화하며 float 변환·재계산·반올림하지 않는다. cltBilSeq도 Decimal로 보존한다. NULL은 null이다. 날짜는 YYYY-MM-DD, 일시는 기존 목록과 같은 ISO 8601이다. 시간대 변환은 하지 않는다.

cltAmt는 현재 적용금액, rmnAmt는 현재 미수잔액, maxEditAmt는 수정 한도이며 각각 DB 값 그대로 제공한다. 조회 응답을 수정 API 요청으로 전송하지 않는다. 프론트엔드에서는 수정 입력 필드만 선택해 사용할 수 있다. details에서 기존 수주를 누락하면 수정 시 삭제될 수 있다는 설명을 Schema에 명시했다.

## 결과 없음 및 오류

프로시저의 `Collection master not found.` THROW는 공통 DB handler에 위임하여 기존 업무 오류 정책인 400을 반환한다. 잘못된 영업지역도 DB 오류를 그대로 같은 정책으로 전달한다. 예외 없이 빈 결과가 반환되는 방어적 상황은 404이며 빈 마스터 객체를 만들지 않는다. 시스템 DB 오류는 민감정보를 숨긴 500이다. 조회 전용으로 데이터 수정·커밋·자동채번은 수행하지 않는다.

## 테스트 및 실DB 한계

전체 자동 테스트 81개 통과: 신규 11개 + 기존 70개.

신규 테스트는 28개 필드 전체 매핑, 다건 디테일과 DB 순서, Decimal 최대 정밀도 및 계산하지 않은 금액 전달, 마스터·디테일 비고, NULL/날짜, 마스터만 존재 및 NULL 디테일 제외, 빈 결과 404, 잘못된 지역/없는 번호 Mock 업무 오류, 입력 검증, 바인딩과 로그인 채널 강제 사용, 인증, 안전한 시스템 오류, 수정 Request 필드 선택 호환성, OpenAPI 및 기존 4개 수금 경로 유지를 확인한다.

기존 수금등록·수금수정·목록·수주 목록·거래명세서 및 인증/공지 파일 테스트도 통과했다. 기존 수금 API 구현 파일은 변경하지 않았다. 실행 명령은 다음과 같다. 가상환경에 없는 httpx는 이미 설치된 로컬 Anaconda 패키지를 테스트 프로세스에서만 참조했다.

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

실제 DB 검증은 기존 설정으로 연결 후 파라미터 조회, 수금 목록에서 실제 존재 번호 선택, 동일 번호의 상세 조회 순서로 시도했다. 연결 단계에서 SQLSTATE 08001이 발생해 SQL은 실행되지 않았다. 따라서 실제 번호 존재 여부, 프로시저 컬럼 수/타입과 NULL 가능성, 상세 순서·집계·채널/지역 격리, LEFT JOIN 동작 및 SQL/API 실데이터 비교는 미검증이다. Mock은 API의 매핑과 입력 전달만 검증한다. 기존 API의 실DB 동작도 미검증이다. 운영 데이터 수정 및 프로시저/테이블 변경은 수행하지 않았다.
