# 수금현황 월별 채권관리 API 반영 결과

작업일: 2026-10-21

## 결과

거래처별 월간 채권현황 API 1개를 추가하고, 기존 수주별 수금현황과 이력 API 2개를 수정했다. 기존 수금현황·수금관리 조회 모듈의 Schema / Service / Router 구조와 함수명, `items` 응답, 로그인 인증, SQLAlchemy named EXEC 바인딩 및 전역 예외 처리 방식을 유지했다.

금액·상태·집계·행 제외·정렬은 프로시저가 담당한다. Python은 반환 컬럼만 매핑하며 금액 계산이나 JOIN을 추가하지 않는다. Decimal은 기존 방식으로 JSON 문자열을 반환하며 음수와 NULL을 보존한다. 날짜와 일시는 기존 수금현황의 문자열 형식을 유지한다.

## 파일 목록

신규 운영 파일 3개:

- `app/schemas/sal/clt_status_co_mon_list_schema.py`
- `app/services/sal/clt_status_co_mon_list_service.py`
- `app/routers/sal/clt_status_co_mon_list_router.py`

수정 운영 파일 7개:

- `app/schemas/sal/clt_status_list_schema.py`
- `app/services/sal/clt_status_list_service.py`
- `app/routers/sal/clt_status_list_router.py`
- `app/schemas/sal/clt_status_hist_schema.py`
- `app/services/sal/clt_status_hist_service.py`
- `app/routers/sal/clt_status_hist_router.py`
- `app/main.py`: 신규 Router import 및 include 각 1개

테스트: 기존 `tests/test_clt_status_api.py`를 새 목록 계약에 맞게 수정하고 `tests/test_clt_status_month_api.py`를 추가했다. 본 보고서도 신규 작성했다.

## API 요청 계약

| 구분 | Method / 최종 경로 | 프로시저 |
| --- | --- | --- |
| 신규 | GET `/sal/clt/status/co/month/list` | `dbo.SP_SAL_CLT_STATUS_CO_MON_LIST` |
| 수정 | GET `/sal/clt/status/list` | `dbo.SP_SAL_CLT_STATUS_LIST` |
| 수정 | GET `/sal/clt/status/history/{slRlseNo}` | `dbo.SP_SAL_CLT_STATUS_HIST` |

모든 API의 `@CHNL_CD`는 로그인 사용자 `chnlCd`에서 추출한다. 클라이언트 채널 파라미터를 선언하지 않으며 외부 Query가 채널 바인딩을 바꾸지 못한다. 수금번호가 아닌 수주번호로 이력을 조회한다.

| API | Query / Path → SQL 매핑 |
| --- | --- |
| 거래처 월간 | 필수 `ym` → `@YM`, 선택 `coNo` → `@CO_NO`, `areaCd` → `@AREA_CD` |
| 수주 목록 | 필수 `ym` → `@YM`, 선택 `coNo` → `@CO_NO`, `areaCd` → `@AREA_CD`, `cltSt` → `@CLT_ST` (기본 A), `slUsrId` → `@SL_USR_ID` |
| 수금이력 | 필수 Path `slRlseNo` → `@SL_RLSE_NO`, 선택 Query `ym` → `@YM` (생략 시 None) |

`ym`은 ASCII `YYYY-MM` 형식, 0001~9999년, 01~12월만 허용한다. `202610`, `2026-10-21`, 공백, 잘못된 월 및 0000년은 422다. 이력의 빈 `ym`은 생략으로 취급하지 않고 422를 반환한다. 이력에서 생략한 ym은 NULL로 전달해 전체 기간을 조회하며, 입력하면 월말까지의 기간 처리를 DB에 맡긴다.

선택 coNo/areaCd는 최대 20자, slUsrId는 최대 50자다. 기존 방식대로 공백을 제거하고 빈 문자열 및 null/none/undefined를 SQL NULL로 정규화한다. cltSt는 A/N/P/C/O/Z만 허용하며 프로시저 상태를 재판정하지 않는다. 수주번호는 최대 50자로 기존 제약을 유지한다. 인증 채널 누락은 401, 입력 형식 오류는 422, 서비스 검증 오류는 기존 400, DB 오류는 기존 전역 처리기를 이용한다.

수주 목록의 `fmDt`, `toDt` 선언과 SQL 바인딩을 제거했다. 두 날짜만 전달하면 필수 ym 누락으로 422다. 기존 FastAPI 정책상 알 수 없는 Query는 무시되므로, ym과 함께 전달된 옛 날짜 값은 사용되지 않는다.

```http
GET /sal/clt/status/co/month/list?ym=2026-10&coNo=PRS-C001&areaCd=100
GET /sal/clt/status/list?ym=2026-10&coNo=PRS-C001&areaCd=100
GET /sal/clt/status/history/S261007-0002?ym=2026-10
GET /sal/clt/status/history/S261007-0002
```

## 기존 기능 영향

수주 목록은 날짜 범위에서 단일 월로 변경되는 API 계약 변경이다. 프론트엔드는 월간 거래처 → 선택 거래처의 수주 → 선택 수주의 이력 순서로 호출해야 한다. 목록은 27개, 이력은 28개, 신규 월간 항목은 8개 필드를 반환한다. 결과가 없으면 세 API 모두 `{"items": []}`다.

`/sal/clt/status/summary` 및 해당 Schema / Service / Router는 변경하지 않았다. 기존 `fmDt`/`toDt`와 응답 계약을 유지하므로 새 월별 목록과 기존 summary를 동일한 집계 기준이라고 간주하면 안 된다. 수금관리 등록·수정·삭제 및 기타 수금관리 파일은 변경하지 않았다. DB DDL/DML, 배포, 서버 재시작은 수행하지 않았다.

## Swagger 및 자동 테스트

공통 Tag `SAL - 수금현황`, 기존 두 API의 경로·Summary·함수명을 유지했다. 신규 경로는 기존 URL과 충돌하지 않는다. 파라미터 한글 설명, 필수/선택, 월 형식, 정상 요청 예시와 `items` 응답 예시, 금액 의미 및 기본 422 응답을 등록했다. 원래 수주금액과 실제 출고매출, 실제 수금과 할인, 마스터 전체 금액과 선택 수주 적용금액을 구분했다.

전체 자동 테스트 **148개 성공, 실패 0, 오류 0**. 기존 수금등록·수정·삭제·조회, summary, 거래명세서, 출력 등의 회귀 테스트를 포함한다. 이번 월간 테스트는 DB 결과 매핑 8/27/28개, 음수와 Decimal, 선택 필터와 기본값, 상태 전달, ym 검증, 이력 ym 생략/입력, SQL 바인딩, 채널·오류 처리, OpenAPI 계약을 검증했다. 기존 테스트의 날짜 범위와 목록/KPI 동일 파라미터 가정은 변경된 계약에 맞게 수정했다.

실행 명령:

```powershell
.venv/Scripts/python.exe -c "import sys,unittest,logging; logging.disable(logging.CRITICAL); sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); r=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not r.wasSuccessful())"
```

가상환경에 없는 httpx는 기존 로컬 Anaconda 패키지를 해당 프로세스에서만 참조했다. 의존성 파일과 서버 환경은 변경하지 않았다.

## 실DB 검증 결과 및 남은 확인

기존 DB 설정과 timeout=5로 연결하여 3개 프로시저의 sys.parameters를 읽으려 했으나 연결 단계에서 `OperationalError`, SQLSTATE `08001`이 발생했다. 프로시저 실행이나 스키마 변경은 하지 않았다. 요청서에는 DB 프로시저 적용·테스트 완료라고 명시되어 있지만 이번 환경에서 독립적으로 확인하지 못했다.

실제 연결이 가능한 환경에서 테스트 채널 `C250915-SY`, 조회월 `2026-10`, 거래처 `PRS-C001`, 영업지역 `100`으로 확인해야 한다. 사용자가 제공한 거래처 월간 예시는 Swagger와 Mock에 반영했으며 이를 이번 실DB 조회 결과로 주장하지 않는다.

미검증: 실제 파라미터 정의 및 반환 컬럼/타입, 월말 기준 집계, 0원 거래처 제외, 수주번호 중복 여부, 할인 포함 잔액과 상태 정확성, 이력 월말 제한, DB 채널 격리와 실DB 기존 저장 기능 회귀. API가 이러한 업무 규칙을 재구현하지 않으므로 Mock 통과는 DB 집계의 정확성을 증명하지 않는다.

## 거래처 월간 응답 매핑 및 예시

| SQL 컬럼 | JSON 필드 | 설명 |
| --- | --- | --- |
| `RN` | `rn` | 순번 |
| `CO_NO` | `coNo` | 거래처코드 |
| `CO_NM` | `coNm` | 거래처명 |
| `PREV_RMN_AMT` | `prevRmnAmt` | 전월 말 기준 채권잔액 |
| `CUR_SALE_AMT` | `curSaleAmt` | 당월 부가세 포함 판매출고 매출액 |
| `CUR_CLT_AMT` | `curCltAmt` | 당기 실제 수금액 |
| `CUR_DC_AMT` | `curDcAmt` | 당기할인액 |
| `RMN_AMT` | `rmnAmt` | 당월 말 채권잔액. 누적 출고매출에서 실제 수금과 할인을 차감한 DB 결과. 음수 허용 |

예시(실제 응답 래퍼 적용):

```json
{
  "items": [
    {
      "rn": 1,
      "coNo": "PRS-C001",
      "coNm": "세림오토모텍",
      "prevRmnAmt": "0.000",
      "curSaleAmt": "100000.000",
      "curCltAmt": "7013000.000",
      "curDcAmt": "1300.000",
      "rmnAmt": "-6914300.000"
    }
  ]
}
```

## 수주별 월간 응답 매핑 및 예시

| SQL 컬럼 | JSON 필드 | 설명 |
| --- | --- | --- |
| `RN` | `rn` | 순번 |
| `SL_RLSE_NO` | `slRlseNo` | 수주번호 |
| `SL_RLSE_DT` | `slRlseDt` | 수주일자 |
| `AREA_CD` | `areaCd` | 영업지역 |
| `CO_NO` | `coNo` | 거래처코드 |
| `CO_NM` | `coNm` | 거래처명 |
| `SL_USR_ID` | `slUsrId` | 수주담당자 |
| `SUPPLY_AMT` | `supplyAmt` | 수주 공급가액 |
| `TAX_AMT` | `taxAmt` | 수주 부가세 |
| `SL_AMT` | `slAmt` | 원래 수주 전체 금액. 실제 출고매출과 구분 |
| `PREV_RMN_AMT` | `prevRmnAmt` | 전월 말 기준 채권잔액 |
| `PREV_SALE_AMT` | `prevSaleAmt` | 전월까지 누적 출고매출 |
| `CUR_SALE_AMT` | `curSaleAmt` | 당월 부가세 포함 판매출고 매출액 |
| `TOTAL_SALE_AMT` | `totalSaleAmt` | 조회월 말일까지 누적 실제 판매출고 매출액 (부가세 포함) |
| `PREV_CLT_AMT` | `prevCltAmt` | 전월까지 누적 실제 수금 |
| `PREV_DC_AMT` | `prevDcAmt` | 전월까지 누적 할인 |
| `CUR_CLT_AMT` | `curCltAmt` | 당기 실제 수금 |
| `CUR_DC_AMT` | `curDcAmt` | 당기 할인 |
| `CLT_AMT` | `cltAmt` | 조회월 말일까지 누적 실제 수금액 (할인 제외) |
| `CLT_DC_AMT` | `cltDcAmt` | 조회월 말일까지 누적 할인액 |
| `SETTLE_AMT` | `settleAmt` | 누적 채권 감소액 (실제 수금액 + 할인액), DB 계산 결과 |
| `RMN_AMT` | `rmnAmt` | 당월 말 채권잔액. 누적 출고매출에서 실제 수금과 할인을 차감한 DB 결과. 음수 허용 |
| `LAST_CLT_DT` | `lastCltDt` | 최근 수금일 |
| `CLT_CNT` | `cltCnt` | 수금 건수 |
| `CLT_ST` | `cltSt` | 수금상태 코드 |
| `CLT_ST_NM` | `cltStNm` | 수금상태명 |
| `SL_RMK` | `slRmk` | 수주 비고 |

예시(실제 응답 래퍼 적용):

```json
{
  "items": [
    {
      "rn": 1,
      "slRlseNo": "S261007-0002",
      "slRlseDt": "2026-10-07",
      "areaCd": "100",
      "coNo": "PRS-C001",
      "coNm": "세림오토모텍",
      "slUsrId": "SY",
      "supplyAmt": "28000000",
      "taxAmt": "3150000",
      "slAmt": "31150000",
      "cltAmt": "70000.000",
      "rmnAmt": "38700.000",
      "lastCltDt": "2026-10-19",
      "cltCnt": 1,
      "cltSt": "P",
      "cltStNm": "부분수금",
      "slRmk": null,
      "prevRmnAmt": "10000.000",
      "prevSaleAmt": "10000.000",
      "curSaleAmt": "100000.000",
      "totalSaleAmt": "110000.000",
      "prevCltAmt": "0.000",
      "prevDcAmt": "0.000",
      "curCltAmt": "70000.000",
      "curDcAmt": "1300.000",
      "cltDcAmt": "1300.000",
      "settleAmt": "71300.000"
    }
  ]
}
```

## 수금이력 응답 매핑 및 예시

| SQL 컬럼 | JSON 필드 | 설명 |
| --- | --- | --- |
| `RN` | `rn` | 순번 |
| `SL_RLSE_NO` | `slRlseNo` | 수주번호 |
| `SL_RLSE_DT` | `slRlseDt` | 수주일자 |
| `CLT_BIL_NO` | `cltBilNo` | 수금번호 |
| `AREA_CD` | `areaCd` | 영업지역 |
| `CLT_BIL_DT` | `cltBilDt` | 수금일자 |
| `CO_NO` | `coNo` | 거래처코드 |
| `CO_NM` | `coNm` | 거래처명 |
| `CLT_CD` | `cltCd` | 수금방법 |
| `CLT_BIL_CD` | `cltBilCd` | 입금정보 |
| `BANK_ACCT_CD` | `bankAcctCd` | 은행계좌 코드 |
| `BANK_ACCT_NM` | `bankAcctNm` | 계좌정보 |
| `CLT_USR_NM` | `cltUsrNm` | 수금담당자 |
| `MST_CLT_AMT` | `mstCltAmt` | 수금번호 전체 수금액 |
| `CLT_DC_RT` | `cltDcRt` | 할인율 |
| `MST_CLT_DC_AMT` | `mstCltDcAmt` | 수금번호 전체 할인액 |
| `MST_SETTLE_AMT` | `mstSettleAmt` | 수금번호 전체 채권 감소액 |
| `LOSS_FLG` | `lossFlg` | 차손처리 Y/N |
| `CLT_BIL_SEQ` | `cltBilSeq` | 수금 상세 순번 |
| `CLT_AMT` | `cltAmt` | 선택한 수주에 적용된 실제 수금액 (마스터 전체 금액 및 할인 제외) |
| `CLT_DC_AMT` | `cltDcAmt` | 선택한 수주에 적용된 할인액 |
| `SETTLE_AMT` | `settleAmt` | 선택한 수주 채권 감소액 (실제 수금 + 할인), DB 계산 결과 |
| `CLT_RMK` | `cltRmk` | 수금 상세 비고 |
| `BIL_RMK` | `bilRmk` | 수금 마스터 비고 |
| `CRE_USR_ID` | `creUsrId` | 등록자 |
| `CRE_DT` | `creDt` | 등록일시 |
| `UPD_USR_ID` | `updUsrId` | 수정자 |
| `UPD_DT` | `updDt` | 수정일시 |

예시(실제 응답 래퍼 적용):

```json
{
  "items": [
    {
      "rn": 1,
      "slRlseNo": "S261007-0002",
      "slRlseDt": "2026-10-07",
      "cltBilNo": "AP261019-0001",
      "areaCd": "100",
      "cltBilDt": "2026-10-19",
      "coNo": "PRS-C001",
      "coNm": "세림오토모텍",
      "cltCd": null,
      "bankAcctCd": null,
      "bankAcctNm": null,
      "cltUsrNm": "SY",
      "mstCltAmt": "3000000",
      "cltBilSeq": "1",
      "cltAmt": "1000000",
      "cltRmk": "1차 수금",
      "bilRmk": "10월 수금",
      "creUsrId": "SY",
      "creDt": "2026-10-19 17:30:00",
      "updUsrId": "SY",
      "updDt": "2026-10-19 17:30:00",
      "cltBilCd": "CASH",
      "cltDcRt": "10.000",
      "mstCltDcAmt": "300000.000",
      "mstSettleAmt": "3300000.000",
      "lossFlg": "N",
      "cltDcAmt": "100000.000",
      "settleAmt": "1100000.000"
    }
  ]
}
```
