# 자재청구 출고 API 구현·검증 보고서

기준일: 2026-10-28 (Asia/Seoul). Swagger 태그: **COMM - 자재청구 출고**.

> 출고이력 응답 8개 필드 추가 변경은 `docs/comm_item_out_history_change_report.md` 참고. API/Swagger는 보완했으며 해당 조회 SQL은 검토용으로만 작성해 아직 DB에 적용하지 않았다. 아래 내용은 최초 출고 API 구현·검증 기록이다.

## 결과

기존 KSTD 프로시저 5개의 실제 정의·파라미터·반환값·트랜잭션 및 재고 트리거를 확인하고 API 5개를 구현했다. 실제 DB에서 별도 임시 청구서를 이용해 출고 → 재고 차감 → 누계 갱신 → 이력 조회 → 상세 삭제 → 재고·잔량 복구를 확인했다. 업무 변경은 모두 최종 롤백했다.

**남은 SQL 문제:** 삭제 대상이 없을 때 `SP_COMM_ITM_OUT_DELETE`가 아직 생성되지 않은 SAVEPOINT를 롤백하면서 SQL 6401을 발생시키며 API는 HTTP 500을 반환한다. 동일 요청 재전송은 잔량이 허용하면 별도 출고로 저장된다. 아래 SQL 확인사항을 내부 담당자가 검토해야 한다. SQL·테이블·트리거와 기존 자재청구 의뢰등록 API는 변경하지 않았다.

## 1. 생성·수정 파일

신규:

- `app/schemas/inaud/comm_itm_out_schema.py`
- `app/services/inaud/comm_itm_out_service.py`
- `app/routers/inaud/comm_itm_out_router.py`
- `tests/test_comm_itm_out_api.py`: Mock 기반 API·트랜잭션 테스트
- `tests/inspect_comm_item_out_db.py`: 명시적 읽기 전용 DB 정의 조사
- `tests/verify_comm_itm_out_db.py`: 별도 데이터·최종 롤백 방식의 실제 DB 흐름 검증
- `tests/verify_comm_itm_out_concurrency_db.py`: 두 연결의 잠금 대기·롤백 후 재검증
- `docs/comm_item_out_db.json`: 실제 프로시저 파라미터·정의 및 수불 트리거
- `docs/comm_item_out_integration.json`: 실제 DB 흐름 검증 결과
- `docs/comm_item_out_concurrency.json`: 동시 요청 검증 결과 및 SQL 발견사항
- `docs/comm_item_out_tests.json`: 최종 전체 자동 테스트 집계
- `docs/comm_item_out_openapi.json`: 실행 앱에서 생성한 OpenAPI 발췌
- `docs/comm_item_out_api_report.md`: 이 문서

수정: `app/main.py`에 출고 라우터 import/include_router를 추가했다. 기존 의뢰등록의 Schema/Service/Router는 수정하지 않았다. 기존 Session·인증·공통 오류처리를 재사용하고, 컬럼 camelCase 변환은 기존 의뢰등록 Service의 `camel` 함수를 사용한다.

## 2. API 및 실제 프로시저 매핑

| Method | URL | Swagger 명칭 | 실제 SQL |
|---|---|---|---|
| GET | `/comm/item/out` | 자재청구 출고 마스터 조회 | `dbo.SP_COMM_ITM_OUT_LIST` |
| GET | `/comm/item/out/detail` | 자재청구 출고 상세 품목 조회 | `dbo.SP_COMM_ITM_OUT_DTL_LIST` |
| POST | `/comm/item/out` | 자재청구 출고등록 | `dbo.SP_COMM_ITM_OUT_INSERT` |
| GET | `/comm/item/out/history` | 자재청구 출고불출내역 조회 | `dbo.SP_COMM_ITM_OUT_HIST_LIST` |
| DELETE | `/comm/item/out/history` | 자재청구 출고불출내역 삭제 | `dbo.SP_COMM_ITM_OUT_DELETE` |

경로 충돌 및 operationId 중복이 없다. Schema 클래스에 `CommItmOut` 접두어를 사용해 기존 모델과 이름을 구분했다. `/docs`와 `/openapi.json` TestClient 검증에 성공했다. 요청 예제, query 예제, 각 API의 정상 반환 예제를 Swagger에 추가하고 반환 예제가 해당 응답 Schema에 맞는지 검증했다. 예제의 번호/수량은 문서용이며 실제 응답은 DB 반환값을 사용한다.

현재 실행 중인 별도 서버를 재시작하거나 배포하지 않았다. 서버 reload/재시작 후 Swagger에 새 태그가 표시된다.

## 3. 인증·채널 및 공통 오류

기존 `get_current_user`의 Bearer Token 및 로그인 세션 검증을 사용한다. `CHNL_CD`는 인증 `chnlCd`, `LOGIN_USR_ID`는 인증 `usrId`에서만 가져온다. 채널 최대 50자·로그인 ID 최대 20자와 빈 값을 검사하며 잘못된 신원은 401이다. body에 채널·사용자·XML·정책값을 임의 주입하면 422다.

조회 SQL에는 로그인 채널을 바인딩하고 반환 행의 채널·청구번호 범위도 검사한다. 출고·삭제 대상의 채널은 프로시저가 다시 검증한다. query에 `allowNegativeStock=1` 또는 다른 채널을 붙여도 정책/채널은 바뀌지 않는다. 이 이름들은 공개 query 파라미터가 아니다.

오류는 기존 공통 핸들러를 사용한다. 정상 200, 안전한 SQL 업무 오류 400, 인증 오류 401, 입력 Schema 오류 422, 시스템 오류 500이다. Bearer 자체 누락은 기존 HTTPBearer 정책을 유지한다. 오류 응답은 `{detail: ...}`이며 SQL 시스템 메시지·접속정보는 공개하지 않는다. 성공 결과를 확인하기 전에 HTTP 200을 반환하지 않는다.

## 4. 요청 Query / Body

### 마스터 GET

선택 query: `fmDt`, `toDt`(ISO 날짜), `search`(최대 200자). 전체 기간·한쪽 날짜만 지정 가능. search 앞뒤 공백 제거, 빈 값은 SQL NULL. 청구일자 `RQST_DT` 기준 시작·종료 당일을 포함한다. 시작 > 종료와 종료일 9999-12-31은 400이다. 검색대상은 실제 SQL의 청구번호·부서ID·요청자ID 부분일치다.

### 상세 GET

필수 query: `rqstItmNo`(앞뒤 공백 제거, 1~50자). 조회 결과가 없거나 다른 채널의 번호이면 빈 목록을 반환한다.

### 이력 GET

선택 query: `fmDt`, `toDt`(ISO 날짜). 양쪽 미입력 시 전체기간이며, 한쪽 날짜만 지정할 수도 있다. 시작일이 종료일보다 늦거나 날짜 형식이 잘못되면 오류를 반환한다. 청구번호는 필터로 받지 않으며, 인증 채널의 기간 내 출고이력을 여러 청구번호에 걸쳐 조회한다.

### 출고 POST

```json
{
  "rqstItmNo": "DO261028-0001",
  "inaudDt": "2026-10-28",
  "locCd": "100",
  "items": [
    {"rqstItmSeq": 1, "outQty": 6},
    {"rqstItmSeq": 2, "outQty": 2}
  ]
}
```

- `rqstItmNo`: 필수, 1~50자.
- `inaudDt`: 필수 ISO 날짜. 저장 DATETIME 범위에 맞춰 1753-01-01 이상.
- `locCd`: 필수, 1~20자.
- `items`: 필수, 1~999행. 같은 rqstItmSeq 중복 금지.
- `items[].rqstItmSeq`: JSON 정수 1~999.
- `items[].outQty`: **이번 출고수량**, JSON 정수 1~2147483647. 소수·숫자문자열·bool은 허용하지 않는다.

허용되지 않은 body 필드는 `extra="forbid"`로 거부한다. 청구잔량·재고·누계 일치 여부는 저장 시점의 SQL 검증을 따른다. API가 별도 계산이나 사전 조회값으로 SQL 검증을 대체하지 않는다.

### 이력 DELETE

필수 query: `insrlNo`(1~15자), `insrlSeq`(정수 1~99999). 삭제키는 인증 채널 + 출고번호 + 출고상세 순번이다. rqstItmNo 또는 rn을 삭제키로 사용하지 않는다.

## 5. 응답 구조·전체 필드

3개 GET 공통:

```json
{"rtnCd": "OK", "rtnMsg": "조회 성공", "data": []}
```

| 조회 | data 행 필드 |
|---|---|
| 마스터 | `rn, chnlCd, rqstItmNo, rqstDt, rqstDeptId, rqstUsrId, itmCnt, outItmCnt, rqstQty, outQty, rmnQty, outSts, outStsNm` |
| 상세 | `rn, chnlCd, rqstItmNo, rqstItmSeq, rqstItmCd, itmNm, itmSzNm, uomCd, rqstItmQty, outQty, rmnQty, rqstItmRsn, rqstItmRmk, outSts, outStsNm, outPossFlg` |
| 이력 | `rn, chnlCd, insrlNo, insrlSeq, inaudDt, rqstItmNo, rqstItmSeq, itmCd, itmNm, itmSzNm, uomCd, inaudQty, locCd, inaudRmk, clzFlg, rqstEmpeId, areaCd, inaudClzDt, creUsrId, creDt, updUsrId, updDt` |

SQL 결과의 UPPER_SNAKE_CASE를 camelCase로 매핑한다. 수량 합계·상태는 SQL 반환값을 그대로 사용한다. Decimal 수량은 JSON 문자열, 번호·순번·건수는 각각 문자열/정수다. 날짜는 ISO date, 시각은 ISO datetime이며 DB에 없는 시간대를 임의로 붙이지 않는다. nullable 필드는 JSON null을 유지한다.

상태는 `N=미출고`, `P=부분출고`, `C=출고완료`. 품목 0건이면 N/청구품목없음이 올 수 있다. 마스터 수량합계에는 단위가 다른 품목이 포함될 수 있으므로 상세 잔량을 기준으로 판단한다.

상세의 `rqstItmQty`는 청구수량, `outQty`는 기존 누적출고, `rmnQty`는 잔량이다. 모두 읽기 전용이다. 화면 임시 `issueQty`를 별도로 입력받고 POST의 `items[].outQty`로 전달한다. `outPossFlg=Y`는 청구잔량 기준이며 실제 재고가 충분하다는 의미가 아니다.

출고 성공:

```json
{"rtnCd":"OK","rtnMsg":"자재청구 출고가 완료되었습니다.","insrlNo":"O261028-0002","rqstItmNo":"DO261028-0001","outItmCnt":2,"totalOutQty":"8.00000"}
```

삭제 성공:

```json
{"rtnCd":"OK","rtnMsg":"자재청구 출고이력이 삭제되었습니다.","insrlNo":"O261028-0001","insrlSeq":1,"rqstItmNo":"DO261028-0001","rqstItmSeq":1,"delOutQty":"1.00000","delMastCnt":1}
```

`delMastCnt=0`: 같은 출고번호의 다른 상세가 남아 수불마스터 유지. `1`: 마지막 상세여서 수불마스터도 삭제. 두 작업 성공 후 마스터·상세·이력을 모두 재조회한다. 마감 표시는 clzFlg와 inaudClzDt를 사용하되 삭제 가능 여부는 SQL 최종 검증을 따른다.

## 6. JSON → XML 및 SQL 파라미터

Service에서 Python 표준 `xml.etree.ElementTree`의 Element/SubElement/tostring으로 다음 구조를 생성한다. 문자열 연결로 사용자 입력을 XML에 붙이지 않는다. body의 품번·수량합계 등 임의 필드를 SQL로 전달하지 않는다.

```xml
<ITEMS><ITEM><RQST_ITM_SEQ>1</RQST_ITM_SEQ><OUT_QTY>6</OUT_QTY></ITEM><ITEM><RQST_ITM_SEQ>2</RQST_ITM_SEQ><OUT_QTY>2</OUT_QTY></ITEM></ITEMS>
```

| 실제 프로시저 | 실제 SQL 입력 및 자료형 |
|---|---|
| LIST | CHNL_CD VARCHAR(50), FM_DT/TO_DT VARCHAR(10)=NULL, SEARCH VARCHAR(200)=NULL |
| DTL_LIST / HIST_LIST | CHNL_CD VARCHAR(50), RQST_ITM_NO VARCHAR(50) |
| INSERT | CHNL_CD VARCHAR(50), RQST_ITM_NO VARCHAR(50), INAUD_DT DATE, LOC_CD VARCHAR(20), ITEMS_XML XML, LOGIN_USR_ID VARCHAR(20), ALLOW_NEGATIVE_STOCK BIT=0 |
| DELETE | CHNL_CD VARCHAR(50), INSRL_NO VARCHAR(15), INSRL_SEQ NUMERIC(5,0), LOGIN_USR_ID VARCHAR(20) |

확인한 파라미터·반환 컬럼은 요청서와 일치했다. API는 `ALLOW_NEGATIVE_STOCK=0`을 명시적으로 바인딩한다. 공개 body/query/Swagger에는 음수재고 전환 입력이 없다. 실제 DB 성공 경로 검증에서는 테스트 채널 전용 내부 테스트 코드에서만 1을 명시적으로 사용했다.

## 7. 트랜잭션·재고 반영 및 복구

Service는 기존 Session의 DBAPI 커서를 사용하고 호출 전에 `IF @@TRANCOUNT = 0 BEGIN TRANSACTION`으로 외부 트랜잭션을 확보한다. 실제 INSERT/DELETE는 외부 트랜잭션이 있으면 SAVEPOINT를 사용하므로 프로시저가 API의 검증 전에 전체 변경을 확정하지 않는다.

커서에서 결과를 직접 읽고 row-count 메시지를 건너뛰며 nextset 전체를 소비한다. 성공 1행, RTN_CD=OK, 필수 응답 필드·대상키를 검증한다. 출고 결과 건수·총수량도 요청과 대조한다. 이상/지연 SQL 오류/commit 실패는 rollback 경로로 처리한다. 성공 검증 후 Session commit 1회다. `INSERT ... EXEC`와 업무 테이블 직접 DML은 Service에 없다.

실제 SQL이 청구번호별 applock, 잔량·누계/이력 대조·재고 확인, 출고번호 `OYYMMDD-####` 채번, 수불마스터·상세 저장과 청구누계를 처리한다. 기존 INSERT 트리거가 AREA_CD='001'의 현재고를 차감한다. API는 재고 테이블을 갱신하지 않는다.

삭제도 실제 SQL이 이력·청구 잠금, 마감·누계 검증, 청구누계 차감, 수불상세 삭제 및 마지막 수불마스터 삭제를 수행한다. 기존 DELETE 트리거가 재고를 복구한다. API에서 보정 UPDATE를 추가하지 않았다.

## 8. 자동 테스트 및 실제 DB 결과

| 구분 | 결과 |
|---|---|
| 신규 Mock 자동 테스트 | 17개 통과 |
| 기존 + 신규 전체 테스트 | 283개 통과 |
| Import / Swagger / OpenAPI | 성공, 신규 5개 작업, Bearer 및 예제 확인 |
| 실제 DB 흐름 | 31개 체크 통과(임시 fixture 확인 반복 포함, 고유 체크명 27개); 삭제 대상 없음 SQL 문제 별도 재현 |
| 두 연결 경합 | 8개 체크 수행, 출고/삭제 잠금 대기·롤백 후 거부 확인. 삭제 경합 종료에서 SQL 6401 재현 |

Mock은 단일/다품목 XML·파라미터·정책0, 입력 범위/중복·인증/신원 주입, 목록 빈값·Decimal/null 매핑, 업무/시스템 오류, 지연 SQL 오류, 잘못된 결과와 commit 실패의 rollback, Swagger 계약을 검증했다.

실DB는 별도 2099-12-30 청구서로 다음을 확인했다.

- 마스터·기간·청구번호 검색, 상세 및 이력 조회.
- 공개 API의 재고 부족 차단(해당 테스트 품목 재고가 부족하여 HTTP 400 확인).
- 내부 롤백 테스트 전용 음수재고 옵션으로 단일/다품목 출고의 실제 프로시저 성공 경로 검증. 공개 API의 옵션은 계속 0이다.
- 하나의 출고번호에 여러 상세, 회차별 이력, 13자리 잔량 Decimal, 실제 재고 차감 및 청구누계 증가.
- 특정 상세 삭제 시 다른 상세 유지, 마지막 상세 삭제 시 수불마스터 삭제, 트리거의 재고 복구와 청구잔량 원복.
- 잔량 초과/없는 청구순번/다른 채널 출고의 업무 오류와 전체 rollback.
- 별도 임시 이력에만 CLZ_FLG='Y'를 설정해 마감 상세 삭제 차단을 확인하고 전체 rollback. 기존 마감이력은 수정하지 않음.
- `C250915-SY / DO261028-0001` 마스터·상세의 모든 컬럼이 전후 동일함을 확인. 테스트 전후 대상 품목 재고 행/수량도 동일.

두 연결 테스트는 2099-12-29 임시 청구서에 대해 소유 연결의 출고 트랜잭션을 유지한 상태에서 다른 연결의 출고·삭제를 실행했다. 1초 이상 대기한 뒤 소유 트랜잭션을 rollback하면 대기 요청이 재검증 후 거부되는 것을 확인했다. 별도 성공 commit이 경쟁하는 부하/재고 소진 시험은 아니다. 동일 요청 2회가 각각 다른 출고번호로 생성되는 것도 확인했다.

모든 실DB 검증은 인증을 테스트 사용자로 대체했고, 별도 RollbackOnly 어댑터로 Service commit 경계만 확인한 뒤 최종 물리 rollback했다. **업무 데이터 영구 commit은 0회**다. 실제 Token 로그인부터 시작하는 프론트 E2E, 영구 commit 후 재접속, 운영 동시 부하, 수불마스터 마감시각 설정 시나리오는 수행하지 않았다. 마감시각 차단 조건은 실제 SQL 정의에서 확인했다.

## 9. 추가 SQL 확인사항 및 제한

1. **삭제 대상 없음 → SQL 6401 / HTTP 500:** DELETE는 실제 대상 조회 후 SAVEPOINT를 생성한다. 조회에서 THROW 54201이 발생하면 CATCH가 존재하지 않는 COMM_OUT_DEL SAVEPOINT를 rollback해 원래 업무 오류를 덮는다. 별도 없는 번호와 소유 연결 rollback 후 삭제 경합에서 재현했다. 내부 SQL에서 SAVEPOINT 생성 여부 또는 검증 순서를 검토해야 한다. 요청대로 SQL을 수정하지 않았으며 임의로 6401을 HTTP 400으로 재분류하지 않았다.
2. **멱등성 없음:** SQL의 잠금은 수량 무결성을 보호하지만 같은 HTTP 요청의 재전송을 식별하지 않는다. 잔량이 있으면 중복 요청이 별도 정상 출고가 된다. 타임아웃 후 무조건 재시도하지 말고 이력을 먼저 확인해야 한다. 강한 중복 방지가 필요하면 내부에서 요청 식별자와 SQL 계약을 별도 설계해야 한다.
3. **동시성 검증 범위:** 실제 두 연결 잠금 대기를 확인했으나 서로 commit하는 경쟁 요청의 최종 결과와 여러 청구서 간 재고 소진 부하는 검증하지 않았다. 프로시저·트리거 변경 없이 승인된 격리 환경에서 추가 검증 가능하다.
4. INSERT는 XACT_ABORT ON이고 DELETE는 OFF다. 각 오류 경로에서 외부 rollback하도록 구현했으며, API에 없는 XML을 직접 SQL에 보내는 경우의 초기 파싱 오류/SAVEPOINT 경로도 내부 점검을 권장한다.
5. 실제 재고 기준은 위치별 재고가 아니라 SQL/트리거의 채널·AREA_CD='001'·품목이다. locCd는 수불상세에 저장된다. LOT 번호를 받지 않으며 이번 출고에서 LOT 재고 분배는 구현하지 않는다.
6. 현재 번호 생성은 해당 일자의 테이블 MAX 기반이다. 삭제 후 마지막 번호 재사용 가능성과 일일 9999 초과 정책은 기존 SQL을 그대로 따른다. API가 별도 채번하지 않는다.
7. 기존 의뢰등록 API·기존 SQL/트리거는 그대로 유지했다. 의뢰등록의 불출수량 제한은 이번 SQL이 갱신하는 동일 누계 필드를 기준으로 계속 동작한다.

## 10. 재검증 명령

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_*.py'
./.venv/Scripts/python.exe tests/inspect_comm_item_out_db.py
./.venv/Scripts/python.exe tests/verify_comm_itm_out_db.py
./.venv/Scripts/python.exe tests/verify_comm_itm_out_concurrency_db.py
```

마지막 두 명령은 일반 자동 테스트 discovery에 포함되지 않는 명시적 실DB 쓰기/롤백 검증이다. 내부 테스트 전용 음수재고 허용 코드가 포함되어 있으므로 운영 API의 정책과 구분한다. 성공 응답·필드별 타입·예제 전체는 `docs/comm_item_out_openapi.json`을 참고한다.
