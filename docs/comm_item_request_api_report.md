# 자재청구 의뢰등록 API 구현·검증 보고서

기준일: 2026-10-28 (Asia/Seoul). 현재 계약은 이 문서와 실행 앱의 Swagger를 기준으로 한다. 이전 `comm_item_request_api_contract.md`는 1차 조사 기록이다.

## 구현 결과

요청된 기존 프로시저 8개의 실제 정의·입력 파라미터·성공 결과·외부 트랜잭션/SAVEPOINT 코드를 KSTD에서 확인한 후 9개 API를 구현했다. 프로시저·테이블·트리거는 변경하지 않았다. 재고 및 불출 기능도 추가하지 않았다.

같은 업무의 Schema / Service / Router를 각각 한 파일에 모았다. 기존의 계층 분리, 인증 의존성, pyodbc 파라미터 바인딩, 공통 DB 오류 처리, commit/rollback 방식을 따른다. 구매발주 CRUD와 수금등록의 커서 결과 처리를 참고했다.

## 생성·수정 파일

신규:

- `app/schemas/inaud/comm_itm_rqst_schema.py`
- `app/services/inaud/comm_itm_rqst_service.py`
- `app/routers/inaud/comm_itm_rqst_router.py`
- `tests/test_comm_itm_rqst_api.py`: DB를 대체한 자동 테스트
- `tests/verify_comm_itm_rqst_db.py`: 명시적으로 실행하는 실제 DB 롤백 전용 통합 검증
- `requirements-test.txt`: 기존 requirements + TestClient용 httpx 0.28.1
- `docs/comm_item_request_api_report.md`: 이 문서
- `docs/comm_item_request_openapi.json`: 신규 9개 작업의 OpenAPI 계약 발췌
- `docs/comm_item_request_integration.json`: 실제 DB 검증 결과
- `docs/comm_item_request_lookup_verification.json`: 기존 조회 API 검증 결과

수정:

- `app/main.py`: 신규 라우터 등록
- `tests/inspect_comm_item_request_db.py`: 현재 프로시저 8개 이름으로 카탈로그 검사
- `docs/comm_item_request_db.json`: 실제 DB 정의·파라미터·컬럼·키·FK·트리거 조사 결과
- `docs/comm_item_request_api_contract.md`: 이전 조사 문서임을 표시

테스트 실행을 위해 프로젝트 `.venv`에 httpx 및 httpcore를 설치했다.

## API / Swagger / 실제 프로시저

Swagger 태그: **COMM - 자재청구 의뢰등록**. 실행 서버의 `/docs`, `/openapi.json`에서 확인할 수 있다. 서버 재시작 또는 reload 후 새 경로가 반영된다. 현재 실행 중인 서버 프로세스를 재시작하거나 배포하지는 않았다.

| Method | URL | Swagger 명칭 | 호출 프로시저 |
|---|---|---|---|
| GET | `/comm/item/request` | 자재청구 의뢰 목록 조회 | `dbo.SP_COMM_ITM_RQST_LIST` |
| GET | `/comm/item/request/detail` | 자재청구 상세 품목 조회 | `dbo.SP_COMM_ITM_RQST_DTL_LIST` |
| POST | `/comm/item/request` | 자재청구 마스터 등록 | `dbo.SP_COMM_ITM_RQST_INSERT` |
| POST | `/comm/item/request/detail` | 자재청구 상세 품목 등록 | `dbo.SP_COMM_ITM_RQST_DTL_INSERT` |
| PUT | `/comm/item/request` | 자재청구 마스터 수정 | `dbo.SP_COMM_ITM_RQST_UPDATE` |
| PUT | `/comm/item/request/detail` | 자재청구 상세 품목 수정 | `dbo.SP_COMM_ITM_RQST_DTL_UPDATE` |
| DELETE | `/comm/item/request/detail` | 자재청구 상세 품목 삭제 | `dbo.SP_COMM_ITM_RQST_DTL_DELETE` |
| DELETE | `/comm/item/request` | 자재청구 마스터·상세 전체 삭제 | `dbo.SP_COMM_ITM_RQST_DELETE` |
| POST | `/comm/item/request/batch` | 자재청구 마스터·상세 일괄 저장 | 위 기존 쓰기 프로시저 조합 |

기존 경로와 충돌하지 않는다. 신규 SQL 프로시저 또는 `INSERT ... EXEC`는 사용하지 않는다.

## 요청 필드

모든 API에 기존 Bearer 인증이 적용된다. 채널은 인증의 `chnlCd`, 감사 사용자는 인증의 `usrId`를 사용한다. body에는 이 값을 넣을 수 없다. `extra="forbid"`로 알 수 없는 필드와 불출수량·감사정보 주입을 거부한다. 요청부서·요청자는 로그인 사용자와 다르게 지정할 수 있다.

공통 입력:

- `rqstItmNo`: 문자열 1~50자, 앞뒤 공백 제거. 신규 마스터에는 입력하지 않음.
- `rqstDt`: ISO 날짜, 필수. 실제 저장 컬럼 DATETIME 범위에 맞춰 1753-01-01 이상.
- `rqstDeptId`, `rqstUsrId`: 문자열 1~50자, 필수, 앞뒤 공백 제거.
- `rqstItmCd`: 문자열 1~50자, 필수, 앞뒤 공백 제거.
- `rqstItmQty`: 0 초과 Decimal, 최대 25자리/소수 13자리, 정수부 최대 12자리. 정밀도를 보존하려면 JSON 문자열 사용. NaN/Infinity 금지.
- `rqstItmRsn`, `rqstItmRmk`: 선택 문자열/null, 최대 500자. 빈 문자열은 그대로 전달.
- `rqstItmSeq`: 정수 1~999. 신규 상세에서는 입력하지 않음.

| 작업 | 요청 위치와 필드 |
|---|---|
| 마스터 GET | query `fmDt?`, `toDt?`(ISO 날짜), `search?`(최대 200자). 전체 기간·한쪽 날짜만 허용. search 빈 공백은 NULL |
| 상세 GET | query `rqstItmNo` |
| 마스터 POST | body `rqstDt, rqstDeptId, rqstUsrId` |
| 상세 POST | body `rqstItmNo, rqstItmCd, rqstItmQty, rqstItmRsn?, rqstItmRmk?` |
| 마스터 PUT | body `rqstItmNo, rqstDt, rqstDeptId, rqstUsrId` |
| 상세 PUT | body `rqstItmNo, rqstItmSeq, rqstItmCd, rqstItmQty, rqstItmRsn?, rqstItmRmk?` |
| 상세 DELETE | query `rqstItmNo, rqstItmSeq` |
| 마스터 DELETE | query `rqstItmNo` |
| batch POST | body `rqstItmNo?`, 필수 마스터 3필드, `insertItems?`, `updateItems?`, `deleteItems?` |

목록의 실제 검색은 청구번호·부서 **ID**·요청자 **ID** 부분일치이며 `RQST_DT`를 기간 필터로 사용한다. 부서명/사용자명 검색은 현재 SQL에서 제공하지 않는다. 종료일은 당일 포함. 시작 > 종료와 종료일 9999-12-31은 API에서 400을 반환한다.

batch의 배열 기본값은 모두 `[]`다. 신규 번호 null이면 insertItems 최소 1건, 수정·삭제 배열은 비어 있어야 한다. 기존 번호이면 모두 빈 배열도 허용하며 마스터는 수정한다. updateItems 행은 상세 입력 + `rqstItmSeq`, deleteItems 행은 `{rqstItmSeq}`다. 수정/삭제 순번 중복 및 양 배열 간 중복은 422로 거부한다. 누락된 다른 상세는 변경하지 않는다.

## 응답 필드 및 JSON 형식

목록 공통: `{rtnCd: "OK", rtnMsg: "조회 성공", data: [...]}`. 결과가 없으면 200 + `data: []`다. 존재하지 않는 번호의 상세 GET도 빈 목록을 반환하며, 잘못된 대상의 쓰기 작업은 SQL 업무 오류로 400을 반환한다.

마스터 행:

`rn, chnlCd, rqstItmNo, rqstDt, rqstDeptId, rqstUsrId, creUsrId, creDt, updUsrId, updDt`

상세 행:

`rn, chnlCd, rqstItmNo, rqstItmSeq, rqstItmCd, itmNm, uomCd, itmSzNm, rqstItmQty, rqstItmRsn, rqstItmRmk, rqstOutQty, editableFlg, rqstDeptId, rqstUsrId, creUsrId, creDt, updUsrId, updDt`

- SQL의 UPPER_SNAKE_CASE 결과를 위 camelCase로 매핑한다.
- 날짜는 `YYYY-MM-DD`, 감사시각은 ISO datetime 문자열이다. DB에 시간대가 없으므로 임의 UTC 변환이나 시간대 접미사를 붙이지 않는다.
- Decimal은 JSON 문자열로 반환한다. 실제 DB 검증에서 13자리 소수 보존을 확인했다.
- nullable 컬럼은 JSON null을 유지한다. 불출수량은 실제 SQL이 NULL→0으로 변환하며 API에서는 정수로 읽기만 한다.
- `editableFlg`는 `Y/N`; 실제 SQL 기준 `RQST_OUT_QTY >= 1`이면 N이다. rn은 표시 순번이며 저장키는 rqstItmSeq다.

쓰기 공통: `{rtnCd: "OK", rtnMsg, rqstItmNo}`.

- 상세 쓰기는 `rqstItmSeq` 추가.
- 마스터 삭제는 `delDtlCnt` 추가.
- batch는 `insertedItems, updatedItems, deletedItems` 추가. 각 배열은 해당 입력 배열 순서의 상세 쓰기 응답이다. insertedItems의 실제 번호·순번으로 그리드 키를 갱신한다. 저장 후 목록·상세 GET 재조회 권장.

오류는 기존 공통 정책을 유지한다. 422는 Schema 검증, 400은 기간 역전·SQL 업무 오류(대상 없음/불출 제한 포함), 401은 인증 신원 오류, 500은 시스템/응답 계약 오류다. Bearer 누락 응답은 기존 HTTPBearer 정책을 따른다. SQL 업무 오류는 안전한 메시지만 `{detail: ...}`로 반환하며 시스템 오류 원문은 공개하지 않는다. 오류를 HTTP 200 성공으로 반환하지 않는다.

## 일괄 트랜잭션과 채번

Service는 SQLAlchemy Session에서 DBAPI 커서를 한 번 얻는다. 쓰기 전에 `IF @@TRANCOUNT = 0 BEGIN TRANSACTION`으로 외부 SQL 트랜잭션을 확보한다. 업무 테이블에 대한 직접 DML은 없다.

batch 순서: 마스터 INSERT 또는 UPDATE → 요청 상세 DELETE → 요청 상세 UPDATE → 요청 상세 INSERT. 모든 호출에 동일 연결·커서를 사용한다. 각 프로시저는 진입 시 외부 트랜잭션이 존재하므로 SAVEPOINT를 사용하고 자체 COMMIT하지 않는다. 중간 Service commit은 없다.

결과셋을 커서에서 직접 읽고 row-count 메시지를 건너뛴다. 성공코드 `OK`, 결과 1행, 필수 반환 필드와 대상 번호·순번 일치를 확인하며 모든 nextset을 소비해 지연 SQL 오류도 commit 전에 확인한다. 성공 시 Session commit 1회, 예외 시 전체 rollback이다. 실패 시 자동 재시도하지 않는다.

신규 청구번호는 실제 INSERT가 날짜·채널별 applock과 테이블 MAX를 사용해 `DOYYMMDD-####`로 생성한다. `SP_SYS_SEQ`를 호출하지 않는다. 최대 순번은 9999다. 상세는 실제 DTL_INSERT에서 청구번호별 applock과 MAX+1로 1~999 순번을 생성하며 초기 불출수량은 0이다. Python은 두 값을 만들어내지 않고 SQL 응답을 사용한다.

## 기존 조회 API 재사용

실제 읽기 검증에서 `/cd/item` HTTP 200 / 173행, `/sys/user` HTTP 200 / 31행을 확인했다. 필요한 필드도 확인했다. 원본 사용자·품목 데이터는 결과 보고서에 저장하지 않았다.

- 품목: `GET /cd/item?itmGrpClssCd=...`의 `itmCd, itmNm, itmSzNm, uomCd` 사용. 화면 단위명을 원하면 같은 응답의 `uomNm` 사용. `/cd/itm-call`은 단위가 없어 이 화면에는 `/cd/item` 권장.
- 사용자·부서: `GET /sys/user`의 트리 사용. 실제 SQL에서 그룹 행은 `usrId=null`, `isGroup='G'`다. 사용자 행은 `usrId`가 있고 `grpId`에도 사용자 ID가 들어가며 **소속 부서는 `prntGrpId`**다. 사용자 행의 `grpId`를 부서로 사용하면 안 된다.
- 기본 요청자: 로그인 `usrId`. 기본 부서: `/sys/user`에서 usrId가 로그인 사용자와 일치하는 행의 prntGrpId. 실제 SY 행에서 이 값 존재를 확인했다.
- 부서 선택: 그룹 행의 grpId/grpNm; 사용자 선택: 사용자 행의 usrId/표시명. SQL의 `usrN1stNm`은 코드+이름 조합의 표시 문자열이다. grpNm 및 그룹행 이름으로 표시명을 매핑한다.
- 현재 신규 목록 SQL은 부서명/요청자명/단위명을 반환하지 않는다. 프론트는 기존 조회 결과로 ID와 명칭을 연결한다. 임의 JOIN이나 명칭 생성 SQL로 대체하지 않았다.
- 신규 부서·사용자·품목 콤보 API는 만들지 않았다. 기존 로그인 응답에 부서가 안정적으로 포함되지 않는 문제는 위 조회 재사용으로 처리한다.

## 검증 결과

| 검증 | 결과 |
|---|---|
| FastAPI import / OpenAPI 생성 | 성공 |
| 경로·operationId·Bearer 선언 | 9개 작업, 중복 없음 |
| 신규 자동 테스트 | 16개 통과 |
| 전체 기존+신규 자동 테스트 | 266개 통과 |
| 실제 DB 카탈로그 | KSTD, VIEW DEFINITION 권한 1, 프로시저 8개 확인 |
| 실제 DB 통합 검증 | 19개 체크 통과, 업무 commit 0회 |
| 기존 품목·사용자 조회 | 각각 200, 필요한 필드 확인 |

실제 통합 검증은 앱의 인증을 테스트 사용자로 override하고 실제 Service/커서/프로시저를 사용했다. 신규 마스터·상세 CRUD, batch 신규/수정/추가/삭제, 정확한 수량과 순번, 요청하지 않은 행 보존, 다른 채널 조회 및 수정 거부, batch 중간 오류의 전체 rollback을 확인했다.

실제 쓰기에는 **rollback 전용 Session 어댑터**를 사용해 Service의 commit 경계에서는 열린 트랜잭션만 확인하고 물리 commit은 하지 않았다. 모든 시나리오를 최종 rollback했다. 실제 DB의 영구 commit/저장 후 재접속 검증은 수행하지 않았다. 일반 Session을 사용하는 운영 API의 commit 호출과 실패 rollback은 Mock으로 검증했다.

보존 대상 `C250915-SY / DO261028-0001`은 조회만 수행했고, 마스터·상세 모든 컬럼이 검증 전후 동일함을 확인했다. 별도 임시 청구서는 2099-12-30 날짜로 SQL이 발급한 번호를 사용했다. 기존 청구서 수정·삭제 및 불출수량 변경은 수행하지 않았다.

불출수량 >=1 차단은 실제 SQL 정의 검토 및 API 오류 전달 Mock 검증까지 수행했다. 해당 상태를 만들기 위한 실DB 불출수량 변경이나 실제 불출 처리는 하지 않았다. 로그인·실제 토큰 세션을 포함한 프론트 전체 흐름, 동시 부하/잠금 경쟁, 영구 commit은 이번 통합 검증 범위 밖이다.

실행 명령:

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements-test.txt
./.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_*.py'
./.venv/Scripts/python.exe tests/inspect_comm_item_request_db.py
./.venv/Scripts/python.exe tests/verify_comm_itm_rqst_db.py
```

마지막 명령은 별도 임시 데이터를 쓰고 최종 rollback하는 명시적 DB 검증이며 일반 자동 테스트 discovery에는 포함되지 않는다.

## 남은 주의사항

- 기존 `DEL_X_TB_COMM_ITM_RQST` 및 `DEL_X_TB_COMM_ITM_RQST_DTL` 트리거의 `TB_INAUD_DTL` 참조 검사에 CHNL_CD 조건이 없다. 다른 채널의 같은 번호/순번 수불이 삭제를 막을 가능성이 있다. 실제 삭제는 이 트리거의 추가 제한도 받는다. 내부 SQL 담당자가 검토해야 하며 이번 작업에서는 수정하지 않았다.
- 현재 채번은 테이블 MAX 기반이므로 마지막 번호/순번을 삭제하면 재사용될 수 있다. 이는 실제 SQL 동작이며 Python에서 보정하지 않았다.
- 현재 SQL은 요청부서·요청자·품목의 기초마스터 존재 여부를 모두 검증하지 않는다. API는 타입·필수값·범위를 검사하고 실제 업무 규칙은 제공된 SQL을 따른다. 선택 항목은 기존 마스터 조회값을 사용해야 한다.
- 문자열 입력의 50/500자 제한과 SQL VARCHAR의 바이트 길이는 다를 수 있다. 한국어 등 다중바이트 텍스트의 최대 저장 길이는 DB 코드페이지와 함께 내부 검토가 필요하다.
- 별도 버전 토큰이 없으므로 동시 편집은 마지막 저장이 우선한다. 청구번호 날짜 부분은 최초 발급일 기준으로 남고 이후 청구일자를 바꿔도 재발급하지 않는다.
- 채널 격리는 적용했으며, 본인/부서별 추가 업무 권한은 요청서에 없어 추가하지 않았다.
