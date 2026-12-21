# 영업관리 > 반품현황 API

작성일: 2026-10-21. KSTD의 기존 프로시저 정의와 실제 조회 메타데이터를 확인했다.

## 업무 및 인증

반품일자·거래처·영업지역·상태 조건으로 반품 상세를 조회하여 단일 그리드에 표시한다. 반품 상세 1건당 1행이며 반품번호+반품순번으로 식별한다. 취소 내역도 포함한다. 등록·수정·삭제·승인·승인해제 기능은 제공하지 않는다. 수불·재고·채권·수금·회계·세금계산서는 변경하지 않는다.

기존 `get_current_user` 인증을 사용한다. 기존 로그인 토큰을 `Authorization: Bearer <access_token>`으로 전달한다. 채널은 `current_user["chnlCd"]`에서 추출하며 요청 파라미터에 채널이나 사용자 ID를 정의하지 않는다. 알 수 없는 query는 기존 FastAPI 패턴처럼 무시되며 로그인 채널을 덮어쓰지 않는다.

라우터 prefix는 `/sal/return`이며 `app/main.py`의 신규 include_router에서 `/inaud`를 한 번 적용한다. 아래 URL은 실제 FastAPI 등록 경로이다. 배포 프록시가 `/inaud` 경로를 보존하는지 확인한다. 기존 반품등록 7개·승인관리 3개 API는 변경하지 않았다.

## API 목록

| Method | 전체 URL | 프로시저 | 인증 |
|---|---|---|---|
| GET | `/inaud/sal/return/status/list` | `dbo.SP_SAL_RTN_STATUS_LIST` | 필수 |

## Query Parameter

| 위치 | 이름 | 타입 | 필수 | SQL 파라미터 / 설명 |
|---|---|---|---|---|
| query | fmDt | string(date) | 예 | @FM_DT, 반품시작일 |
| query | toDt | string(date) | 예 | @TO_DT, 반품종료일 |
| query | areaCd | string(최대 20자)/null | 아니요 | @AREA_CD, 영업지역 |
| query | coNo | string(최대 50자)/null | 아니요 | @CO_NO, 거래처 |
| query | rtnSt | R/A/C/* 또는 생략 | 아니요 | @RTN_ST, 처리상태 |

상태 생략/SQL NULL 또는 `*`는 R/A/C 전체이며, R은 승인대기, A는 승인완료, C는 신청취소이다. HTTP query에는 JSON null 표현이 없으므로 기본 조회 시 rtnSt를 생략한다. 문자열 `null`은 422이다. 승인관리의 기본 조회(R/A)와 달리 현황은 C도 기본 포함한다.

일자는 `TB_SAL_RTN_MAST.RTN_DT` 기준이며 시작일과 종료일을 모두 포함한다. 시작일은 종료일 이하여야 하며 종료일 9999-12-31은 허용하지 않는다. 서버 통합검색 파라미터는 없다.

요청 예:

```http
GET /inaud/sal/return/status/list?fmDt=2026-10-01&toDt=2026-10-31
Authorization: Bearer <access_token>
```

## 공통 응답 및 정밀도

응답은 JSON 배열이며 별도 envelope는 없다. 0건이면 HTTP 200과 `[]`을 반환한다. 수량·단가·금액은 Decimal을 float로 변환하지 않고 문자열로 직렬화한다. NUMERIC 순번도 문자열이며, SQL int인 rtnSeq와 bigint인 rn은 정수이다. 응답은 기존 조회 스키마 패턴대로 nullable 필드를 허용한다.

## 실제 조회 JSON 예시

아래는 인증 의존성만 테스트 채널로 대체하고 실제 KSTD에 연결하여 조회한 응답이다. 쓰기는 실행하지 않았다.

```json
[
  {
    "rn": 1,
    "rtnNo": "QC261021-0002",
    "rtnSeq": 1,
    "rtnDt": "2026-10-21",
    "areaCd": "100",
    "coNo": "PRS-C001",
    "coNm": "세림오토모텍",
    "rtnUsrId": "SY",
    "mastRtnRmk": "반품취소 기능 테스트",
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
    "rtnQty": "1.00000",
    "rtnPrc": "10000.000",
    "rtnSupplyAmt": "10000.000",
    "rtnTaxAmt": "0.000",
    "rtnAmt": "10000.000",
    "rtnRsnCd": null,
    "rtnRsn": "취소 테스트용 반품신청",
    "rtnRmk": null,
    "rtnSt": "C",
    "rtnStNm": "신청취소",
    "rtnLocCd": "100",
    "rtnInaudNo": null,
    "rtnInaudSeq": null,
    "aprvUsrId": null,
    "aprvDt": null,
    "creUsrId": "SY",
    "creDt": "2026-10-21T17:59:14.197000",
    "updUsrId": "SY",
    "updDt": "2026-10-21T17:59:31.567000",
    "orgLotNo": "실제LOT번호",
    "rtnInaudDt": null
  },
  {
    "rn": 2,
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
    "rtnInaudDt": "2026-10-21"
  }
]
```

## 응답 전체 필드

프로시저의 반환 컬럼 40개와 스키마 필드 40개를 대조했다. 아래 SQL 자료형은 실제 반환 메타데이터이다.

| SQL | JSON | SQL type | JSON type | Description |
|---|---|---|---|---|
| RN | rn | bigint | integer / null | 행 번호 |
| RTN_NO | rtnNo | varchar(20) | string / null | 반품 번호 |
| RTN_SEQ | rtnSeq | int | integer / null | 반품 순번 |
| RTN_DT | rtnDt | varchar(10) | string / null | 반품 일시 |
| AREA_CD | areaCd | varchar(20) | string / null | 영업지역 코드 |
| CO_NO | coNo | varchar(50) | string / null | 거래처 번호 |
| CO_NM | coNm | varchar(200) | string / null | 거래처 명칭 |
| RTN_USR_ID | rtnUsrId | varchar(20) | string / null | 반품 사용자 ID |
| MAST_RTN_RMK | mastRtnRmk | varchar(500) | string / null | 마스터 반품 비고 |
| ORG_INSRL_NO | orgInsrlNo | varchar(15) | string / null | 원본 출고 번호 |
| ORG_INSRL_SEQ | orgInsrlSeq | numeric(5,0) | string(decimal) / null | 원본 출고 순번 |
| ORG_INAUD_DT | orgInaudDt | varchar(10) | string / null | 원본 수불 일시 |
| ORG_OUT_QTY | orgOutQty | numeric(18,5) | string(decimal) / null | 원본 출고 수량 |
| ORG_LOC_CD | orgLocCd | varchar(20) | string / null | 원본 창고 코드 |
| ORG_LOT_NO | orgLotNo | varchar(50) | string / null | 원출고 LOT 번호 |
| SL_RLSE_NO | slRlseNo | varchar(50) | string / null | 판매 수주 번호 |
| SL_RLSE_SEQ | slRlseSeq | numeric(5,0) | string(decimal) / null | 판매 수주 순번 |
| ITM_CD | itmCd | varchar(50) | string / null | 품목 코드 |
| ITM_NM | itmNm | nvarchar(500) | string / null | 품목 명칭 |
| ITM_SZ_NM | itmSzNm | nvarchar(500) | string / null | 품목 SZ 명칭 |
| RTN_QTY | rtnQty | numeric(18,5) | string(decimal) / null | 반품 수량 |
| RTN_PRC | rtnPrc | numeric(18,3) | string(decimal) / null | 반품 단가 |
| RTN_SUPPLY_AMT | rtnSupplyAmt | numeric(18,3) | string(decimal) / null | 반품 공급가 금액 |
| RTN_TAX_AMT | rtnTaxAmt | numeric(18,3) | string(decimal) / null | 반품 부가세 금액 |
| RTN_AMT | rtnAmt | numeric(18,3) | string(decimal) / null | 반품 금액 |
| RTN_ST | rtnSt | varchar(1) | string / null | 반품 상태 |
| RTN_ST_NM | rtnStNm | nvarchar(4) | string / null | 반품 상태 명칭 |
| RTN_RSN_CD | rtnRsnCd | varchar(20) | string / null | 반품 사유 코드 |
| RTN_RSN | rtnRsn | varchar(500) | string / null | 반품 사유 |
| RTN_RMK | rtnRmk | varchar(500) | string / null | 반품 비고 |
| RTN_LOC_CD | rtnLocCd | varchar(20) | string / null | 반품 창고 코드 |
| RTN_INAUD_NO | rtnInaudNo | varchar(15) | string / null | 반품 수불 번호 |
| RTN_INAUD_SEQ | rtnInaudSeq | numeric(5,0) | string(decimal) / null | 반품 수불 순번 |
| RTN_INAUD_DT | rtnInaudDt | varchar(10) | string / null | RBS 입고일자 |
| APRV_USR_ID | aprvUsrId | varchar(20) | string / null | 승인 사용자 ID |
| APRV_DT | aprvDt | varchar(19) | string / null | 승인 일시 |
| CRE_USR_ID | creUsrId | varchar(20) | string / null | 등록 사용자 ID |
| CRE_DT | creDt | datetime | string(date-time) / null | 등록 일시 |
| UPD_USR_ID | updUsrId | varchar(20) | string / null | 수정 사용자 ID |
| UPD_DT | updDt | datetime | string(date-time) / null | 수정 일시 |


## 상태 표시와 번호 구분

| 상태 | 화면 표시 | 수불 연결 표시 |
|---|---|---|
| R | 승인대기 | 보통 미연결. 승인해제 후에도 R로 표시 |
| A | 승인완료 | 연결된 RBS 번호·순번·입고일자와 승인담당자 표시 |
| C | 신청취소 | 취소 이력을 유지하여 표시 |

`rtnStNm`을 상태명으로 표시하고 코드는 필터·배지 판단에 사용한다. 이 화면에는 상태 변경 버튼을 두지 않는다.

- `rtnNo`는 QC 반품신청 번호이다. 같은 반품번호에 여러 상세 순번이 있을 수 있다.
- `orgInsrlNo`는 반품 대상이 된 기존 IGS 원출고 번호이다. 원출고순번과 함께 출고 상세를 식별한다.
- `rtnInaudNo`는 승인 시 생성되는 RBS 입고 번호이다. 반품신청 번호와 다르며 null이면 화면에 `-`로 표시한다. 승인해제 시 연결정보가 초기화된다.

## 프론트엔드 단일 그리드 연동

| 화면 컬럼 | JSON 필드 |
|---|---|
| 반품번호 / 순번 / 일자 | rtnNo / rtnSeq / rtnDt |
| 거래처 / 영업지역 | coNo, coNm / areaCd |
| 반품담당자 | rtnUsrId |
| 원출고번호 / 순번 / 일자 | orgInsrlNo / orgInsrlSeq / orgInaudDt |
| 원출고수량 / 창고 / LOT | orgOutQty / orgLocCd / orgLotNo |
| 수주번호 / 순번 | slRlseNo / slRlseSeq |
| 품번 / 품명 / 규격 | itmCd / itmNm / itmSzNm |
| 반품수량 / 단가 | rtnQty / rtnPrc |
| 공급가액 / 부가세 / 금액 | rtnSupplyAmt / rtnTaxAmt / rtnAmt |
| 반품상태 | rtnSt / rtnStNm |
| 사유코드 / 사유 | rtnRsnCd / rtnRsn |
| 마스터비고 / 상세비고 | mastRtnRmk / rtnRmk |
| 반품입고창고 | rtnLocCd |
| RBS 입고번호 / 순번 / 일자 | rtnInaudNo / rtnInaudSeq / rtnInaudDt |
| 승인담당자 / 승인일시 | aprvUsrId / aprvDt |
| 등록자 / 등록일시 | creUsrId / creDt |
| 수정자 / 수정일시 | updUsrId / updDt |

최초 조회 및 조건 변경 시 이 API 하나로 전체 단일 그리드를 갱신한다. 통합검색은 현재 로딩된 배열의 반품번호·원출고번호·수주번호·품번·품명·거래처명 등을 프론트엔드에서 필터링한다. 서버 전체 데이터 검색으로 안내하지 않는다. 새 조회 중 늦게 도착한 이전 응답을 반영하지 않도록 요청 취소 또는 일련번호를 적용한다.

숫자는 원본 Decimal 문자열을 유지하고 표시 시 천 단위 구분을 적용한다. 수량은 최대 소수 5자리, 단가·금액은 최대 소수 3자리까지 표시한다. 정밀한 합계·비교에는 십진수 연산을 사용하며 무조건 JavaScript Number로 변환하지 않는다. null과 0을 구분한다.

일자 필드는 YYYY-MM-DD로, aprvDt는 SQL의 `YYYY-MM-DD HH:mm:ss` 문자열로 반환한다. creDt/updDt는 ISO 날짜시간이며 DB 시간대 정보는 포함하지 않는다. 일자 문자열을 UTC로 자동 변환해 날짜가 바뀌지 않도록 처리한다. null 일시·수불번호·선택 텍스트는 `-` 등 빈 표시를 사용한다.

이 저장소에는 해당 화면 프론트엔드가 없어 화면 구현은 수행하지 않았다.

## 오류 및 빈 목록 처리

- 200 빈 목록: `[]`. 오류로 표시하지 않고 조회 결과 없음으로 안내한다.
- 400 DB 업무 오류 예: `{"detail":"Invalid return status."}`. 기존 공통 예외 처리기를 사용한다.
- 401/403: 토큰 누락·인증 실패. 로그인 채널 누락 시 `{"detail":"로그인 채널코드와 사용자 ID를 확인할 수 없습니다."}`.
- 422 날짜 범위 오류: `{"detail":"조회 일자 범위를 확인하세요."}`.
- 422 입력 검증 예: `{"detail":[{"type":"missing","loc":["query","fmDt"],"msg":"Field required","input":null}]}`.
- 500 시스템 오류: `{"detail":"요청 처리 중 오류가 발생했습니다."}`. DB 접속 정보나 SQL 상세를 노출하지 않는다.

잘못된 상태는 라우터에서 422로 차단한다. DB 업무 오류는 기존 공통 처리에 따라 400으로 전달한다. 조회 서비스는 SELECT 프로시저만 실행하고 commit이나 쓰기 처리를 추가하지 않는다.

## 구현·검증 보고

참고 모듈: `sal_rtn_aprv_list` 및 `sal_rtn_reg_list` schema/service/router. 기존 DB 연결과 공통 예외 처리, 명시적 SQL → JSON 필드 매핑을 유지했다.

실제 KSTD, 채널 C250915-SY에서 2026-10-01~2026-10-31 조회:

| 항목 | 결과 |
|---|---|
| 상태 생략 전체 / * 전체 | 각각 200, 2행 |
| R / A / C | 각각 200, 0행 / 1행 / 1행 |
| PRS-C001 거래처 / 지역 100 | 각각 200, 2행 |
| 무관 거래처 / 무관 지역 | 각각 200, [] |
| 2026-10-20 일자 | 200, [] |
| 잘못된 상태 Y / 역전 날짜 범위 | 각각 422 |
| 인증 누락 | 401 |
| 컬럼 매핑 | 실제 DB 40개와 스키마 40개 일치 |
| 프로시저 정의 | 조회 검증 전후 동일 |

QC261021-0001은 A, 반품수량 2, RBS I261021-0002이며 QC261021-0002는 C, 반품수량 1, RBS 연결 없음으로 확인했다. 결과 표본은 현재 데이터에 대한 관측이며 일반 자동 테스트에서 해당 건수를 요구하지 않는다.

최종 자동 테스트: **182개 성공 / 실패 0개** (신규 현황 6개 + 기존 반품등록 15개 + 승인관리 8개 + 기타 회귀 153개).

현재 환경의 실행 명령:

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

기존 requirements와 개발용 `httpx==0.28.1`이 필요하다. 현재 환경에서는 Anaconda의 설치된 httpx를 보조 경로로 사용했다. 실제 읽기 검증은 `tests/verify_sal_return_status_read.py`를 명시적으로 실행하며 자동 테스트 검색 대상에서 제외한다. 인증 의존성만 테스트 사용자로 대체하고 DB는 실제 연결한다. 별도로 인증 미적용 시 401도 확인했다.

생성 파일:

- `app/schemas/sal/sal_rtn_status_list_schema.py`
- `app/services/sal/sal_rtn_status_list_service.py`
- `app/routers/sal/sal_rtn_status_list_router.py`
- `tests/test_sal_return_status_api.py`
- `tests/verify_sal_return_status_read.py`
- `docs/sal_return_status_api.md`
- `docs/sal_return_status_db.json`
- `docs/sal_return_status_read_verification.json`

수정 파일: `app/main.py`(신규 라우터 등록), `tests/test_sal_return_registration_api.py`(기존 7개 API 경로 수 검증에서 신규 현황 경로 제외).

DB 프로시저·테이블·트리거와 기존 10개 API 구현은 수정하지 않았다. DB 쓰기 테스트는 실행하지 않았다. 남은 연동 사항은 프론트엔드 그리드·통합검색 적용과 배포 프록시의 `/inaud` 경로 보존 확인이다.
