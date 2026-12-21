# 출고불출내역 조회 응답 보완 — DB 적용 전 검토

대상: `GET /comm/item/out/history` / `dbo.SP_COMM_ITM_OUT_HIST_LIST`.

**DB 미적용 상태다.** 실제 SQL·품목뷰·분류마스터를 SELECT로 조사했고, 검토용 ALTER SQL과 API 변경을 준비했다. 기존 출고등록·출고이력 삭제의 파라미터/처리/응답은 변경하지 않았다. DB 쓰기 테스트도 수행하지 않았다.

## 기간 조회 계약 후속 변경 (2026-11-06)

- `GET /comm/item/out/history`에서 `rqstItmNo`를 제거하고 선택 query `fmDt`, `toDt`(ISO 날짜)를 받는다. 미입력 날짜는 전체기간이며 한쪽 날짜만 지정할 수 있다.
- 서비스는 기간 필터에 `@RQST_ITM_NO = NULL`을 전달한다. 실제 DB의 기존 프로시저 시그니처가 이 인자를 기본값 없이 요구하기 때문이다. SQL 본문의 해당 청구번호 필터는 주석 상태이며 결과의 `RQST_ITM_NO`를 요청값 하나와 대조하지 않아, 기간 내 여러 청구번호의 이력이 함께 반환된다.
- SQL 제안본도 `@FM_DT`, `@TO_DT` 기반으로 갱신하고 기존 호출과 호환되도록 `@RQST_ITM_NO`를 NULL 기본값의 미사용 인자로 유지했다. 제안 파일은 계속 REVIEW ONLY이며 실제 DB 프로시저 반영 여부는 이 작업에서 확인하지 않았다.
- 기간 조회/스키마 테스트는 통과했다. 전체 API 테스트는 18개 통과, 기존 Swagger 태그 기대값(`COMM`)과 현재 라우터 태그(`INAUD`) 불일치로 1개 실패했다.

## 제안 SQL

파일: `sql/proposed_alter_sp_comm_itm_out_hist_list.sql`.

- 입력 `@CHNL_CD VARCHAR(50)`, `@RQST_ITM_NO VARCHAR(50)`와 기존 필수값 검증을 유지한다.
- 기존 22개 반환 컬럼·정렬·행 단위를 유지하고 끝에 8개 컬럼을 추가한다.
- 청구마스터는 `(CHNL_CD, RQST_ITM_NO=D.ORD_NO)`, 청구상세는 여기에 `RQST_ITM_SEQ=D.ORD_SEQ`까지 포함해 LEFT JOIN한다. 원 청구자료 누락 때문에 기존 이력 행을 없애지 않는다. 청구상세 누락 시 청구수량/잔량은 NULL이다.
- `INAUD_QTY`는 여전히 해당 출고상세의 수량이다. 청구상세별 전체 IBM 누적 이력을 별도 OUT_SUM CTE로 먼저 집계한 뒤 `청구수량 - 누적출고수량`을 RMN_QTY로 반환한다. 여러 출고 행을 JOIN한 후 합산해 중복 계산하지 않는다.
- 누적 집계 필터는 기존 DTL_LIST와 같다: 채널·청구번호·청구순번, 상세 `INAUD_CD='IBM'`, 마스터 `ORD_TP_CD='IBM'`, `IO_CD='O'`. RQST_OUT_QTY를 잔량 계산에 사용하지 않는다. 마감 이력도 기존 상세 조회와 동일하게 누적에 포함한다.
- 계산식/Decimal 변환은 기존 DTL_LIST와 동일하다. 미래 회차가 추가되거나 삭제되면 과거 이력 행에 표시되는 잔량도 현재값으로 달라진다.
- 화면 비고는 `R.RQST_ITM_RMK`를 추가하며 기존 수불비고 `D.INAUD_RMK`도 보존한다.

## 실제 품목분류 구조와 선택 기준

KSTD `MV_TB_CD_ITM` 정의에서 `TB_CD_ITM.ITM_GRP_CLSS_CD`를 `TB_SYS_CLSS_CD`의 `CLSS_TP_CD='L-001'`, 동일 채널·CLSS_CD로 연결한 `CLSS_DESC`가 **분류명(원자재/완제품/반제품/부자재 등)**으로 확인됐다. 이번 `itmGrpNm`은 이 명칭이다.

`N1ST_ITM_GRP_CD`, `N2ND_ITM_GRP_CD`는 별도의 대·중그룹이다. `TB_CD_ITM_GRP`의 복합키는 그룹코드·부모그룹·분류코드·채널이며 단순 그룹코드 JOIN은 중복을 만들 수 있다. 이번 단일 ‘분류’ 컬럼에는 이 그룹명을 혼합하지 않는다.

제안 SQL은 현재 유효기간·DELT_FLG='N'인 L-001 코드를 조회하고, 유효기간이 겹쳐도 이력이 늘어나지 않도록 OUTER APPLY TOP(1)을 사용한다. 최근 시작일 → 최근 종료일 → 명칭 순으로 한 행을 고른다. 기존 `CD_SYS_CLSS_FNC`의 유효기간·삭제조건과 같은 방향이며, 함수의 채널 인자가 VARCHAR(20)인 제약을 피하도록 직접 채널 VARCHAR(50) 기준으로 연결했다.

품목명·분류명은 출고시점 스냅샷이 아닌 조회시점 마스터 값이다. 내부 검토에서 화면의 ‘분류’가 대그룹을 의미하는 것으로 결정되면 L-001 연결 대신 실제 대그룹 복합키 연결로 SQL을 변경해야 한다.

## 추가 응답 매핑

| API 필드 | SQL 컬럼/출처 | 타입 |
|---|---|---|
| `rqstDt` | 청구마스터 RQST_DT | date/null |
| `itmGrpNm` | 현재 품목분류 L-001 CLSS_DESC | string/null |
| `rqstItmQty` | 청구상세 RQST_ITM_QTY | Decimal 문자열/null |
| `rmnQty` | 청구수량 - 전체 IBM 누적 | Decimal 문자열/null |
| `rqstItmRsn` | 청구상세 RQST_ITM_RSN | string/null |
| `rqstDeptId` | 청구마스터 RQST_DEPT_ID | string/null |
| `rqstUsrId` | 청구마스터 RQST_USR_ID | string/null |
| `rqstItmRmk` | 청구상세 RQST_ITM_RMK | string/null |

기존 모든 응답 필드는 유지한다. `rqstUsrId`는 원 청구의 요청자이고, 기존 `rqstEmpeId`는 수불마스터 요청자이므로 서로 대체하지 않는다. 기존 `inaudRmk`도 화면 비고에 사용하지 않는다.

## 화면 순서와 연결

| 순서 | 화면 | 응답 필드 |
|---|---|---|
| 1 | 선택 | 프론트 선택 상태 |
| 2 | 불출일자 | inaudDt |
| 3 | 청구일자 | rqstDt |
| 4 | 출고번호 | insrlNo |
| 5 | 출고순번 | insrlSeq |
| 6 | 청구번호 | rqstItmNo |
| 7 | 청구순번 | rqstItmSeq |
| 8 | 분류 | itmGrpNm |
| 9 | 품번 | itmCd |
| 10 | 품명 | itmNm |
| 11 | 규격 | itmSzNm |
| 12 | 단위 | uomCd (명칭은 기존 품목/코드 조회로 표시 가능) |
| 13 | 청구수량 | rqstItmQty |
| 14 | 불출수량 | inaudQty — 해당 회차 수량 |
| 15 | 잔여수량 | rmnQty — 조회시점 현재 잔량 |
| 16 | 청구사유 | rqstItmRsn |
| 17 | 요청부서 | rqstDeptId |
| 18 | 요청자 | rqstUsrId |
| 19 | 비고 | rqstItmRmk |

JSON 객체의 키 순서에 의존하지 말고 화면의 컬럼 정의로 위 순서를 지정한다. 삭제키는 계속 인증 채널 + insrlNo + insrlSeq다.

## API 변경 및 적용 순서

- Schema: `CommItmOutHistoryRow`에 8개 nullable 필드와 설명 추가, 응답 예제 갱신.
- Service: history 분기에서 8개 SQL 결과를 명시 매핑. 계산은 SQL에 맡기며 기존 SQL에 컬럼이 없으면 null을 반환한다. 회차 수량으로 잔량을 임의 계산하거나 0으로 채우지 않는다.
- Router: history GET 설명만 보완. POST/DELETE 동작은 수정하지 않았다.
- Swagger: 실제 앱에서 `docs/comm_item_out_openapi.json`을 다시 생성했다.

API 변경은 기존 SQL과도 호환되지만 **SQL 적용 전에는 추가 필드가 null**이다. 내부 담당자가 분류 기준·JOIN·집계 SQL을 검토한 후 제안 ALTER를 별도로 적용해야 실제 값이 채워진다. 적용 후 서버 reload/재시작 및 실제 이력 조회로 최종 연동을 확인한다. 이번 작업에서는 ALTER 실행·테이블/트리거 변경·재고/누계 변경을 하지 않았다.

## 검증 결과와 한계

- 신규 응답 테스트: 동일 품목 2개 출고 회차의 수량 1/5와 공통 현재 잔량 9, Decimal 정밀도, 청구/수불 비고 분리, 청구/수불 요청자 구분, 기존 SQL의 컬럼 누락 및 NULL 호환 검증.
- 기존 출고 API 테스트 포함 신규 모듈 총 19개, 전체 회귀 285개 통과. 집계는 `docs/comm_item_out_history_tests.json`에 기록.
- 실제 KSTD에서 **제안 SQL의 SELECT 부분만** 실행해 컴파일·추가 컬럼·기존 이력 행 보존을 확인. 지정 청구서의 현재 이력은 0행이었다.
- 같은 SELECT를 DB에 저장하지 않는 CTE/파라미터 테스트 데이터에 실행해 두 회차 합계, 다른 채널 제외, 분류 유효기간 중복 시 행수 보존, 비고·요청자 분리를 검증했다.
- 실제 프로시저 정의의 변경 전후 해시 동일 확인. 결과: `docs/comm_item_out_history_preview.json`. 실행 스크립트는 ALTER 부분을 제외하고 SELECT만 추출하며 임시테이블도 만들지 않는다.
- 실제 이력 데이터가 있는 청구서에 대한 8개 필드의 최종 API/SQL 연동과 실행계획·성능 검증은 SQL 검토·적용 후 필요하다. 기존 삭제 SQL 6401 및 재전송 멱등성 문제는 이번 수정 범위 밖이며 그대로다.

변경 파일: 위 SQL, Schema, Service, Router(history 설명), `tests/test_comm_itm_out_api.py`, `tests/inspect_comm_item_out_history_db.py`, `tests/verify_comm_item_out_history_preview.py`, OpenAPI 및 이 보고서/검증 JSON. 실제 구조 조사 근거는 `docs/comm_item_out_history_db.json`에 저장했다.
