# 영업관리 > 반품 승인관리 API

작성일: 2026-10-21. KSTD의 기존 프로시저 정의와 실제 조회 메타데이터를 확인했다.

## 업무 및 인증

반품일자 기준 승인관리 목록 조회 → 상세 선택 → R 입고승인 또는 A 승인해제 → 현재 조회조건으로 목록 재조회한다. 상세 1건은 반품번호+반품순번으로 식별한다.

기존 `get_current_user` 인증을 사용한다. `Authorization: Bearer <access_token>`을 전달한다. 채널은 `current_user["chnlCd"]`, 승인자·해제 처리자는 `current_user["usrId"]`에서 추출한다. 요청 파라미터로 받지 않는다.

라우터 prefix는 `/sal/return`, `app/main.py`의 신규 include_router에서 `/inaud`를 한 번 적용한다. 기존 7개 URL은 유지한다. 배포 프록시는 `/inaud` 경로를 보존해야 한다.

## API 목록

| Method | 전체 URL | 프로시저 |
|---|---|---|
| GET | `/inaud/sal/return/approval/list` | `dbo.SP_SAL_RTN_APRV_LIST` |
| POST | `/inaud/sal/return/approval/{rtn_no}/{rtn_seq}` | `dbo.SP_SAL_RTN_APRV` |
| POST | `/inaud/sal/return/approval/{rtn_no}/{rtn_seq}/cancel` | `dbo.SP_SAL_RTN_APRV_CANCEL` |

## 공통 응답 및 처리

조회는 배열이며 0건이면 `[]`, 쓰기는 결과 객체를 반환한다. 공통 envelope는 없다. Decimal은 float로 변환하지 않고 문자열로 직렬화한다. NUMERIC 순번도 문자열로 반환한다.

입고승인은 R → A로 변경하고 RBS 수불을 생성한다. 일반 현재고 및 LOT 재고는 기존 DB 트리거가 반영한다. 승인자·승인일시·수불 연결정보와 APRV 이력을 저장한다. 승인해제는 A → R로 변경하고 연결 RBS 상세·마스터를 삭제하여 재고를 원복한다. 승인정보를 초기화하고 UNDO 이력을 남긴다. 승인해제 사유 Body나 팝업은 없다. 채권·수금·세금계산서·회계는 변경하지 않는다.

API 서비스는 기존 프로시저만 호출한다. 별도 재고 UPDATE나 수불 INSERT는 없다. 결과 스키마 검증과 후속 결과셋의 지연 오류 확인 후 세션을 commit하며 실패 시 rollback한다. 자동 재시도는 없다. 응답이 불확실하면 목록을 다시 조회한다.

## 승인관리 목록 조회

`GET /inaud/sal/return/approval/list?fmDt=2026-10-01&toDt=2026-10-21`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| query | fmDt | string(date) | 예 | 반품 시작일 |
| query | toDt | string(date) | 예 | 반품 종료일. 시작일 이상, 9999-12-31 제외 |
| query | areaCd | string(최대 20자) | 아니요 | 영업지역 |
| query | coNo | string(최대 50자) | 아니요 | 거래처 |
| query | rtnSt | R/A/C/* | 아니요 | 생략은 R+A, R 대기, A 승인완료, C 신청취소, * 전체 |

HTTP query에는 JSON null 표현이 없으므로 기본 조회 시 rtnSt를 생략한다. 문자열 `null`은 유효한 상태가 아니다.

## 반품 입고승인

`POST /inaud/sal/return/approval/QC261021-0001/1`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| path | rtn_no | string(1~20자) | 예 | 공백만 입력 불가 |
| path | rtn_seq | integer(1~99999) | 예 | 반품순번 |
| Body | inaudDt | string(date)/null | 아니요 | 입고일자, 1753-01-01 이상. 생략/null은 DB 현재 일시 |

Body 전체 생략, `null`, `{}` 모두 가능하다. 예:

```json
{"inaudDt":"2026-10-21"}
```

## 반품 승인해제

`POST /inaud/sal/return/approval/QC261021-0001/1/cancel`

Path 조건은 입고승인과 동일하다. Request Body는 없다. 마감·사용수량·재고 안전성 등 처리 가능 여부는 DB가 최종 검증한다.

## 화면 연동

기존 디자인을 유지하고 다음 컬럼을 연결한다.

| 화면 | 목록 응답 필드 |
|---|---|
| 반품번호/순번 | rtnNo/rtnSeq |
| 원출고번호/순번 | orgInsrlNo/orgInsrlSeq |
| 거래처 | coNo/coNm |
| 입고창고 | rtnLocCd |
| 승인담당자/일시 | aprvUsrId/aprvDt |
| 품목/규격 | itmCd/itmNm/itmSzNm |
| 수량/금액/사유 | rtnQty/rtnAmt/rtnRsn |
| 연결 입고번호 | rtnInaudNo/rtnInaudSeq |

| 상태 | 입고승인 | 승인해제 |
|---|---|---|
| R 승인대기 | aprvPossFlg=Y일 때 활성화 | 비활성화 |
| A 승인완료 | 비활성화 | undoPossFlg=Y일 때 활성화 |
| C 신청취소 | 비활성화 | 비활성화 |

버튼 플래그는 보조 판단이며 마감·사용수량을 포함한 모든 제약을 보장하지 않는다. 처리 중 버튼을 비활성화하고 성공 후 현재 조건으로 목록을 갱신한다. 이 저장소에는 해당 프론트엔드가 없어 화면 변경은 수행하지 않았다.

## 오류 예시

- 400: `{"detail":"Only pending returns can be approved."}`
- 400: `{"detail":"Only approved returns can be cancelled."}`
- 400: `{"detail":"Used RBS receipt cannot be cancelled."}`
- 401/403: 인증 누락 또는 로그인 채널/처리자 누락
- 422: 필수 입력 누락, 잘못된 날짜·상태·순번, 허용되지 않은 승인 Body 필드
- 500: `{"detail":"요청 처리 중 오류가 발생했습니다."}`

기존 공통 예외 처리기가 DB THROW 업무 오류를 400으로 반환하고 시스템 상세는 숨긴다.

## 구현·검증 보고

기존 `sal_rtn_reg_list`와 `sal_rtn_upd` schema/service/router를 기준으로 구현했다. 기존 반품등록 구현, DB 프로시저와 재고 트리거는 수정하지 않았다. 기존 회귀 테스트의 경로 수 검증만 승인 경로를 제외한 원래 7개 범위로 조정했다.

실제 KSTD GET 검증은 인증 의존성만 테스트 사용자로 대체하고 실제 DB를 사용했다. 기본 R/A 1행(A), R 0행, A 1행, C 1행, * 2행, 거래처 조건 1행, 무관 거래처 0행, 2026-10-20 날짜 조건 0행으로 모두 HTTP 200이다. 승인 표본은 QC261021-0001/1, 연결 I261021-0002이다. 읽기 결과·42개 컬럼 메타데이터는 `sal_return_approval_read_verification.json`, 기존 프로시저 정의는 `sal_return_approval_db.json`에 기록했다.

실제 DB 쓰기 테스트는 실행하지 않았다. 중복승인·대상상태·업무오류·시스템오류·지연오류·rollback은 Mock으로 검증한다. 동시 잠금과 실제 트리거·재고 원복은 이번 API 테스트의 실DB 검증 범위에 포함하지 않았다.

현재 프로시저는 C250915-SY만 쓰기를 허용한다. 현재고 AREA_CD=001의 대상 품목 행이 정확히 1개여야 하며 LOT 수량은 소수 3자리까지 허용한다. 해당 DB 제약을 API에서 완화하지 않는다.

## List response fields and example

List example is a real read sample; write examples follow the procedure SELECT and were not executed.

```json
[
  {
    "rn": 1,
    "rtnNo": "QC261021-0001",
    "rtnSeq": 1,
    "rtnDt": "2026-10-21",
    "areaCd": "100",
    "coNo": "PRS-C001",
    "coNm": "세림오토모텍",
    "rtnUsrId": "SY",
    "mastRtnRmk": "판매출고 반품등록 테스트",
    "orgInsrlNo": "O261020-0001",
    "orgInsrlSeq": "1",
    "orgInaudDt": "2026-10-20",
    "orgOutQty": "10.00000",
    "orgLocCd": "300",
    "slRlseNo": "S261007-0002",
    "slRlseSeq": "1",
    "itmCd": "PRD-PRS-001",
    "itmNm": "프론트 브라켓 LH",
    "itmSzNm": "1.6T × 120 × 180",
    "rtnQty": "2.00000",
    "rtnPrc": "10000.000",
    "rtnSupplyAmt": "20000.000",
    "rtnTaxAmt": "0.000",
    "rtnAmt": "20000.000",
    "rtnRsnCd": null,
    "rtnRsn": "제품 불량 반품수량 2개로 변경",
    "rtnRmk": "반품수정 기능 테스트",
    "rtnSt": "A",
    "rtnStNm": "승인완료",
    "rtnLocCd": "100",
    "rtnInaudNo": "I261021-0002",
    "rtnInaudSeq": "1",
    "aprvUsrId": "SY",
    "aprvDt": "2026-10-21 18:54:32",
    "creUsrId": "SY",
    "creDt": "2026-10-21T17:27:07.360000",
    "updUsrId": "SY",
    "updDt": "2026-10-21T18:54:32.643000",
    "orgLotNo": "실제LOT번호",
    "aprvPossFlg": "N",
    "undoPossFlg": "Y",
    "rtnInaudDt": "2026-10-21"
  }
]
```

| Field | Type | Description |
|---|---|---|
| rn | int / null | 행 번호 |
| rtnNo | str / null | 반품 번호 |
| rtnSeq | int / null | 반품 순번 |
| rtnDt | str / null | 반품 일시 |
| areaCd | str / null | 영업지역 코드 |
| coNo | str / null | 거래처 번호 |
| coNm | str / null | 거래처 명칭 |
| rtnUsrId | str / null | 반품 사용자 ID |
| mastRtnRmk | str / null | 마스터 반품 비고 |
| orgInsrlNo | str / null | 원본 출고 번호 |
| orgInsrlSeq | string(decimal) / null | 원본 출고 순번 |
| orgInaudDt | str / null | 원본 수불 일시 |
| orgOutQty | string(decimal) / null | 원본 출고 수량 |
| orgLocCd | str / null | 원본 창고 코드 |
| slRlseNo | str / null | 판매 수주 번호 |
| slRlseSeq | string(decimal) / null | 판매 수주 순번 |
| itmCd | str / null | 품목 코드 |
| itmNm | str / null | 품목 명칭 |
| itmSzNm | str / null | 품목 SZ 명칭 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnPrc | string(decimal) / null | 반품 단가 |
| rtnSupplyAmt | string(decimal) / null | 반품 공급가 금액 |
| rtnTaxAmt | string(decimal) / null | 반품 부가세 금액 |
| rtnAmt | string(decimal) / null | 반품 금액 |
| rtnRsnCd | str / null | 반품 사유 코드 |
| rtnRsn | str / null | 반품 사유 |
| rtnRmk | str / null | 반품 비고 |
| rtnSt | str / null | 반품 상태 |
| rtnStNm | str / null | 반품 상태 명칭 |
| rtnLocCd | str / null | 반품 창고 코드 |
| rtnInaudNo | str / null | 반품 수불 번호 |
| rtnInaudSeq | string(decimal) / null | 반품 수불 순번 |
| aprvUsrId | str / null | 승인 사용자 ID |
| aprvDt | str / null | 승인 일시 |
| creUsrId | str / null | 등록 사용자 ID |
| creDt | string(date-time) / null | 등록 일시 |
| updUsrId | str / null | 수정 사용자 ID |
| updDt | string(date-time) / null | 수정 일시 |
| orgLotNo | str / null | Original shipment LOT number |
| aprvPossFlg | str / null | Approval eligibility Y/N |
| undoPossFlg | str / null | Undo eligibility Y/N |
| rtnInaudDt | str / null | RBS receipt date |

## Approval response fields and example

List example is a real read sample; write examples follow the procedure SELECT and were not executed.

```json
{
  "rtnCd": "OK",
  "rtnMsg": "Approved",
  "rtnNo": "QC261021-0001",
  "rtnSeq": "1",
  "itmCd": "PRD-PRS-001",
  "rtnQty": "2.00000",
  "rtnSt": "A",
  "insrlNo": "I261021-0002",
  "insrlSeq": "1",
  "locCd": "100",
  "lotNo": "LOT-EXAMPLE",
  "aprvUsrId": "SY",
  "aprvDt": "2026-10-21T18:00:00"
}
```

| Field | Type | Description |
|---|---|---|
| rtnCd | str | Result code |
| rtnMsg | str / null | Result message |
| rtnNo | str | 반품 번호 |
| rtnSeq | string(decimal) | 반품 순번 |
| itmCd | str / null | 품목 코드 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnSt | str | 반품 상태 |
| insrlNo | str / null | Created RBS receipt number |
| insrlSeq | string(decimal) / null | Created RBS receipt sequence |
| locCd | str / null | Receipt warehouse code |
| lotNo | str / null | LOT number |
| aprvUsrId | str / null | 승인 사용자 ID |
| aprvDt | string(date-time) / null | 승인 일시 |

## Undo response fields and example

List example is a real read sample; write examples follow the procedure SELECT and were not executed.

```json
{
  "rtnCd": "OK",
  "rtnMsg": "Approval undone",
  "rtnNo": "QC261021-0001",
  "rtnSeq": "1",
  "itmCd": "PRD-PRS-001",
  "rtnQty": "2.00000",
  "rtnSt": "R",
  "delInsrlNo": "I261021-0002",
  "delInsrlSeq": "1",
  "updUsrId": "SY",
  "updDt": "2026-10-21T18:01:00"
}
```

| Field | Type | Description |
|---|---|---|
| rtnCd | str | Result code |
| rtnMsg | str / null | Result message |
| rtnNo | str | 반품 번호 |
| rtnSeq | string(decimal) | 반품 순번 |
| itmCd | str / null | 품목 코드 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnSt | str | 반품 상태 |
| delInsrlNo | str / null | Deleted RBS receipt number |
| delInsrlSeq | string(decimal) / null | Deleted RBS receipt sequence |
| updUsrId | str / null | 수정 사용자 ID |
| updDt | string(date-time) / null | 수정 일시 |

## Test result and files

176 passed, 0 failed: approval 8 + existing registration 15 + other regression 153.

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

Existing requirements plus development dependency httpx==0.28.1 are needed. The current command uses installed Anaconda httpx.

New files:

- `app/schemas/sal/sal_rtn_aprv_list_schema.py`
- `app/schemas/sal/sal_rtn_aprv_schema.py`
- `app/schemas/sal/sal_rtn_aprv_cancel_schema.py`
- `app/services/sal/sal_rtn_aprv_list_service.py`
- `app/services/sal/sal_rtn_aprv_service.py`
- `app/services/sal/sal_rtn_aprv_cancel_service.py`
- `app/routers/sal/sal_rtn_aprv_list_router.py`
- `app/routers/sal/sal_rtn_aprv_router.py`
- `app/routers/sal/sal_rtn_aprv_cancel_router.py`
- `tests/test_sal_return_approval_api.py`
- `tests/verify_sal_return_approval_read.py`
- `docs/sal_return_approval_api.md`
- `docs/sal_return_approval_db.json`
- `docs/sal_return_approval_read_verification.json`

Modified: `app/main.py`, `tests/test_sal_return_registration_api.py` (original seven-route count scope only).
