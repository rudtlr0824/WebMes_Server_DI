# 영업관리 > 반품(등록)입고 API

작성일: 2026-10-21. KSTD의 기존 저장 프로시저 정의 및 조회 반환 메타데이터를 직접 확인했다.

## 업무 및 인증

출고일자 기준 IGS 원출고 조회 → 상단 출고상세 선택 → 해당 원출고번호 + 순번의 하단 반품품목 조회 → 반품신청 등록(R) 또는 대기 중 수정·취소(C). 최초 조회 시 하단은 비우며 상단 행 선택 전에는 하단 API를 호출하지 않는다. 하단은 독립적인 전체 반품등록 목록이 아니다.
상세 상태는 R 승인대기, A 승인완료, C 신청취소이다. 마스터 집계 상태는 R 승인대기, Y 승인완료, P 부분승인/혼재, C 신청취소이며 **마스터 조회조건 A는 전체**이다.
승인관리·승인해제·반품현황 API는 범위 밖이다. 이 API는 RBS 수불·재고·채권·수금·세금계산서·회계를 변경하지 않는다.

모든 API는 기존 `get_current_user` 인증을 사용한다. 기존 로그인 토큰을 `Authorization: Bearer <access_token>`으로 전달한다. 채널은 `current_user["chnlCd"]`, 등록자·수정자는 `current_user["usrId"]`에서 추출하며 요청에 넣지 않는다.

기존 앱에는 전역 `/inaud` prefix나 root_path가 없으므로 이번 라우터 등록에만 `/inaud`를 한 번 적용했다. 아래 URL은 FastAPI의 실제 등록 경로이다. 프록시가 `/inaud`를 제거하도록 구성되어 있다면 배포 시 경로 보존 여부를 확인해야 한다.

## API 목록

| Method | 전체 URL | 기능 | 프로시저 | 인증 |
|---|---|---|---|---|
| GET | `/inaud/sal/return/igs/list` | 반품 대상 IGS 원출고 조회 | `dbo.SP_SAL_RTN_IGS_LIST` | 필수 |
| GET | `/inaud/sal/return/reg/list` | 반품등록 내역 조회 | `dbo.SP_SAL_RTN_REG_LIST` | 필수 |
| GET | `/inaud/sal/return/master/list` | 반품 마스터 조회 | `dbo.SP_SAL_RTN_MST_LIST` | 필수 |
| GET | `/inaud/sal/return/detail/{rtn_no}` | 반품 상세 조회 | `dbo.SP_SAL_RTN_DTL_LIST` | 필수 |
| POST | `/inaud/sal/return` | 반품신청 등록 | `dbo.SP_SAL_RTN_INSERT` | 필수 |
| PUT | `/inaud/sal/return/{rtn_no}/{rtn_seq}` | 반품신청 수정 | `dbo.SP_SAL_RTN_UPDATE` | 필수 |
| DELETE | `/inaud/sal/return/{rtn_no}/{rtn_seq}` | 반품신청 취소 | `dbo.SP_SAL_RTN_DELETE` | 필수 |

## 공통 응답 및 정밀도

조회 결과는 배열이며 0건이면 `[]`이다. POST도 등록된 상세 수만큼 결과 배열을 반환한다. PUT/DELETE는 처리결과 객체를 반환한다. 공통 envelope는 없다.
수량은 NUMERIC(18,5), 단가·금액은 NUMERIC(18,3)로 검증한다. Decimal을 float로 변환하지 않으며 JSON 응답의 Decimal은 문자열이다. NUMERIC으로 정의된 순번·집계값도 응답에서 문자열일 수 있다. 입력 상세는 객체 배열로 받고 서비스에서 Decimal을 문자열로 유지한 JSON으로 직렬화하여 OPENJSON에 전달한다.
업무상태 및 반품가능수량·금액 계산은 DB가 최종 검증한다. 아래 쓰기 응답 예시는 실제 프로시저 SELECT 구조로 작성한 예시이며 실제 DB 쓰기를 실행해 수집한 결과가 아니다. 조회 응답은 실제 확인된 표본이다.

## 반품 대상 IGS 원출고 조회

`GET /inaud/sal/return/igs/list` → `dbo.SP_SAL_RTN_IGS_LIST`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| query | fmDt | string | 예 | 조회 시작일 |
| query | toDt | string | 예 | 조회 종료일 |
| query | coNo | string(최대 50자) / null | 아니요 | 거래처코드 |
| query | areaCd | string(최대 20자) / null | 아니요 | 영업지역코드 |

요청 예: `GET /inaud/sal/return/igs/list?fmDt=2026-10-01&toDt=2026-10-21`


응답 예:

```json
[
  {
    "rn": 1,
    "insrlNo": "O261020-0001",
    "insrlSeq": "1",
    "inaudDt": "2026-10-20",
    "areaCd": "100",
    "coNo": "PRS-C001",
    "coNm": "세림오토모텍",
    "slRlseNo": "S261007-0002",
    "slRlseSeq": "1",
    "itmCd": "PRD-PRS-001",
    "itmNm": "프론트 브라켓 LH",
    "itmSzNm": "1.6T × 120 × 180",
    "outQty": "10.00000",
    "outPrc": "10000.00",
    "outAmt": "100000.00",
    "outLocCd": "300",
    "lotNo": "실제LOT번호",
    "rtnQty": "2.00000",
    "waitQty": "2.00000",
    "aprvQty": "0.00000",
    "rtnAvailQty": "8.00000"
  }
]
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rn | integer / null | 행 번호 |
| insrlNo | string / null | 출고 번호 |
| insrlSeq | string(decimal) / null | 출고 순번 |
| inaudDt | string / null | 수불 일시 |
| areaCd | string / null | 영업지역 코드 |
| coNo | string / null | 거래처 번호 |
| coNm | string / null | 거래처 명칭 |
| slRlseNo | string / null | 판매 수주 번호 |
| slRlseSeq | string(decimal) / null | 판매 수주 순번 |
| itmNm | string / null | 품명 (동일 채널 TB_CD_ITM) |
| itmSzNm | string / null | 품목 규격 (동일 채널 TB_CD_ITM) |
| itmCd | string / null | 품목 코드 |
| outQty | string(decimal) / null | 출고 수량 |
| outPrc | string(decimal) / null | 출고 단가 |
| outAmt | string(decimal) / null | 출고 금액 |
| outLocCd | string / null | 출고 창고 코드 |
| lotNo | string / null | LOT 번호 |
| rtnQty | string(decimal) / null | 반품 수량 |
| waitQty | string(decimal) / null | 승인대기 수량 |
| aprvQty | string(decimal) / null | 승인 수량 |
| rtnAvailQty | string(decimal) / null | 반품 가능 수량 |

`rtnAvailQty`는 DB 반환값 그대로 표시한다. 품명 `itmNm`과 규격 `itmSzNm`은 `TB_CD_ITM`을 채널코드와 품목코드로 LEFT JOIN한 결과다. 조회일자는 계속 출고일자 `INAUD_DT` 기준이며 수량 계산은 변경하지 않았다. 서버 통합검색 조건은 추가하지 않았다.

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품등록 내역 조회

`GET /inaud/sal/return/reg/list` → `dbo.SP_SAL_RTN_REG_LIST`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| query | orgInsrlNo | string (1~15자, 공백만 입력 불가) | 예 | 선택한 상단 원출고번호. orgInsrlSeq와 함께 필수 |
| query | orgInsrlSeq | integer (1~99999) | 예 | 선택한 상단 원출고순번. orgInsrlNo와 함께 필수 |
| query | fmDt | string(date) / null | 아니요 | 조회 시작일 |
| query | toDt | string(date) / null | 아니요 | 조회 종료일 |
| query | coNo | string(최대 50자) / null | 아니요 | 거래처코드 |
| query | areaCd | string(최대 20자) / null | 아니요 | 영업지역코드 |
| query | rtnSt | string(R, A, C) / null | 아니요 | 상세: R 승인대기, A 승인완료, C 신청취소. 생략 전체 |

요청 예: `GET /inaud/sal/return/reg/list?orgInsrlNo=O261020-0001&orgInsrlSeq=1`


응답 예:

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
    "updDt": "2026-10-21T17:59:31.567000"
  }
]
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rn | integer / null | 행 번호 |
| rtnNo | string / null | 반품 번호 |
| rtnSeq | integer / null | 반품 순번 |
| rtnDt | string / null | 반품 일시 |
| areaCd | string / null | 영업지역 코드 |
| coNo | string / null | 거래처 번호 |
| coNm | string / null | 거래처 명칭 |
| rtnUsrId | string / null | 반품 사용자 ID |
| mastRtnRmk | string / null | 마스터 반품 비고 |
| orgInsrlNo | string / null | 원본 출고 번호 |
| orgInsrlSeq | string(decimal) / null | 원본 출고 순번 |
| orgInaudDt | string / null | 원본 수불 일시 |
| orgOutQty | string(decimal) / null | 원본 출고 수량 |
| orgLocCd | string / null | 원본 창고 코드 |
| slRlseNo | string / null | 판매 수주 번호 |
| slRlseSeq | string(decimal) / null | 판매 수주 순번 |
| itmCd | string / null | 품목 코드 |
| itmNm | string / null | 품목 명칭 |
| itmSzNm | string / null | 품목 SZ 명칭 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnPrc | string(decimal) / null | 반품 단가 |
| rtnSupplyAmt | string(decimal) / null | 반품 공급가 금액 |
| rtnTaxAmt | string(decimal) / null | 반품 부가세 금액 |
| rtnAmt | string(decimal) / null | 반품 금액 |
| rtnRsnCd | string / null | 반품 사유 코드 |
| rtnRsn | string / null | 반품 사유 |
| rtnRmk | string / null | 반품 비고 |
| rtnSt | string / null | 반품 상태 |
| rtnStNm | string / null | 반품 상태 명칭 |
| rtnLocCd | string / null | 반품 창고 코드 |
| rtnInaudNo | string / null | 반품 수불 번호 |
| rtnInaudSeq | string(decimal) / null | 반품 수불 순번 |
| aprvUsrId | string / null | 승인 사용자 ID |
| aprvDt | string / null | 승인 일시 |
| creUsrId | string / null | 등록 사용자 ID |
| creDt | string(date-time) / null | 등록 일시 |
| updUsrId | string / null | 수정 사용자 ID |
| updDt | string(date-time) / null | 수정 일시 |

반품상세 1건당 1행이다. 선택한 원출고번호와 원출고순번을 모두 비교한다. 두 Query Parameter 중 하나라도 누락되면 라우터 검증에서 422를 반환한다. SQL 파라미터는 다른 용도와 호환되도록 선택값으로 유지했다. @SEARCH는 항상 NULL로 전달한다.

이 화면에서는 fmDt/toDt/coNo/areaCd/rtnSt를 하단 요청에 복사하지 않고 위 두 키만 전달한다. 따라서 반품일자와 관계없이 동일 출고상세의 서로 다른 QC 반품번호, R 승인대기·A 승인완료·C 신청취소를 모두 포함한다. 기존 날짜·거래처·지역·상태 파라미터도 유지하며 명시하면 추가 필터로 적용한다. 다른 출고번호 또는 순번의 반품은 제외되며 연결 내역이 없으면 `[]`이다.

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품 마스터 조회

`GET /inaud/sal/return/master/list` → `dbo.SP_SAL_RTN_MST_LIST`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| query | fmDt | string | 예 | 조회 시작일 |
| query | toDt | string | 예 | 조회 종료일 |
| query | coNo | string(최대 50자) / null | 아니요 | 거래처코드 |
| query | areaCd | string(최대 20자) / null | 아니요 | 영업지역코드 |
| query | rtnNo | string(최대 20자) / null | 아니요 | 반품번호 부분검색 |
| query | rtnSt | string | 아니요 | 마스터: A 전체, R 대기, P 혼재, Y 승인완료, C 취소 |

요청 예: `GET /inaud/sal/return/master/list?fmDt=2026-10-01&toDt=2026-10-21`


응답 예:

```json
[
  {
    "rn": 1,
    "rtnNo": "QC261021-0002",
    "rtnDt": "2026-10-21",
    "areaCd": "100",
    "coNo": "PRS-C001",
    "coNm": "세림오토모텍",
    "rtnUsrId": "SY",
    "rtnRmk": "반품취소 기능 테스트",
    "dtlCnt": 1,
    "waitCnt": 0,
    "aprvCnt": 0,
    "cancelCnt": 1,
    "rtnQty": "1.00000",
    "waitQty": "0.00000",
    "aprvQty": "0.00000",
    "rtnSupplyAmt": "10000.000",
    "rtnTaxAmt": "0.000",
    "rtnAmt": "10000.000",
    "rtnSt": "C",
    "rtnStNm": "신청취소",
    "creUsrId": "SY",
    "creDt": "2026-10-21T17:59:14.197000",
    "updUsrId": "SY",
    "updDt": "2026-10-21T17:59:14.197000"
  }
]
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rn | integer / null | 행 번호 |
| rtnNo | string / null | 반품 번호 |
| rtnDt | string / null | 반품 일시 |
| areaCd | string / null | 영업지역 코드 |
| coNo | string / null | 거래처 번호 |
| coNm | string / null | 거래처 명칭 |
| rtnUsrId | string / null | 반품 사용자 ID |
| rtnRmk | string / null | 반품 비고 |
| dtlCnt | integer / null | 상세 건수 |
| waitCnt | integer / null | 승인대기 건수 |
| aprvCnt | integer / null | 승인 건수 |
| cancelCnt | integer / null | 취소 건수 |
| rtnQty | string(decimal) / null | 반품 수량 |
| waitQty | string(decimal) / null | 승인대기 수량 |
| aprvQty | string(decimal) / null | 승인 수량 |
| rtnSupplyAmt | string(decimal) / null | 반품 공급가 금액 |
| rtnTaxAmt | string(decimal) / null | 반품 부가세 금액 |
| rtnAmt | string(decimal) / null | 반품 금액 |
| rtnSt | string / null | 반품 상태 |
| rtnStNm | string / null | 반품 상태 명칭 |
| creUsrId | string / null | 등록 사용자 ID |
| creDt | string(date-time) / null | 등록 일시 |
| updUsrId | string / null | 수정 사용자 ID |
| updDt | string(date-time) / null | 수정 일시 |

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품 상세 조회

`GET /inaud/sal/return/detail/{rtn_no}` → `dbo.SP_SAL_RTN_DTL_LIST`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| path | rtn_no | string | 예 | 반품번호 |

요청 예: `GET /inaud/sal/return/detail/QC261021-0001`


응답 예:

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
    "orgInsrlNo": "O261020-0001",
    "orgInsrlSeq": "1",
    "orgInaudDt": "2026-10-20",
    "orgOutQty": "10.00000",
    "orgOutPrc": "10000.00",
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
    "rtnSt": "R",
    "rtnStNm": "승인대기",
    "rtnLocCd": "100",
    "rtnInaudNo": null,
    "rtnInaudSeq": null,
    "aprvUsrId": null,
    "aprvDt": null,
    "creUsrId": "SY",
    "creDt": "2026-10-21T17:27:07.360000",
    "updUsrId": "SY",
    "updDt": "2026-10-21T17:56:41.460000"
  }
]
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rn | integer / null | 행 번호 |
| rtnNo | string / null | 반품 번호 |
| rtnSeq | integer / null | 반품 순번 |
| rtnDt | string / null | 반품 일시 |
| areaCd | string / null | 영업지역 코드 |
| coNo | string / null | 거래처 번호 |
| coNm | string / null | 거래처 명칭 |
| orgInsrlNo | string / null | 원본 출고 번호 |
| orgInsrlSeq | string(decimal) / null | 원본 출고 순번 |
| orgInaudDt | string / null | 원본 수불 일시 |
| orgOutQty | string(decimal) / null | 원본 출고 수량 |
| orgOutPrc | string(decimal) / null | 원본 출고 단가 |
| orgLocCd | string / null | 원본 창고 코드 |
| slRlseNo | string / null | 판매 수주 번호 |
| slRlseSeq | string(decimal) / null | 판매 수주 순번 |
| itmCd | string / null | 품목 코드 |
| itmNm | string / null | 품목 명칭 |
| itmSzNm | string / null | 품목 SZ 명칭 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnPrc | string(decimal) / null | 반품 단가 |
| rtnSupplyAmt | string(decimal) / null | 반품 공급가 금액 |
| rtnTaxAmt | string(decimal) / null | 반품 부가세 금액 |
| rtnAmt | string(decimal) / null | 반품 금액 |
| rtnRsnCd | string / null | 반품 사유 코드 |
| rtnRsn | string / null | 반품 사유 |
| rtnRmk | string / null | 반품 비고 |
| rtnSt | string / null | 반품 상태 |
| rtnStNm | string / null | 반품 상태 명칭 |
| rtnLocCd | string / null | 반품 창고 코드 |
| rtnInaudNo | string / null | 반품 수불 번호 |
| rtnInaudSeq | string(decimal) / null | 반품 수불 순번 |
| aprvUsrId | string / null | 승인 사용자 ID |
| aprvDt | string / null | 승인 일시 |
| creUsrId | string / null | 등록 사용자 ID |
| creDt | string(date-time) / null | 등록 일시 |
| updUsrId | string / null | 수정 사용자 ID |
| updDt | string(date-time) / null | 수정 일시 |

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품신청 등록

`POST /inaud/sal/return` → `dbo.SP_SAL_RTN_INSERT`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| Body | rtnDt | string | 예 | 반품일자 YYYY-MM-DD |
| Body | areaCd | string | 예 | 영업지역코드 |
| Body | coNo | string | 예 | 거래처코드 |
| Body | rtnUsrId | string(최대 20자) / null | 아니요 | 반품담당자 |
| Body | rtnRmk | string(최대 500자) / null | 아니요 | 마스터 비고 |
| Body | details | array | 예 | 반품 상세 목록 |

상세 배열 원소:

| 필드 | 타입 | 필수 | 설명 |
|---|---|---|---|
| orgInsrlNo | string | 예 | 원출고번호 |
| orgInsrlSeq | integer | 예 | 원출고순번 |
| rtnQty | number / string(decimal) | 예 | 반품수량 (양수, 소수 5자리) |
| rtnPrc | number / string(decimal) / null | 아니요 | 반품단가. null은 원출고단가 적용 |
| rtnTaxAmt | number / string(decimal) / null | 아니요 | 반품 부가세. null은 0 적용 |
| rtnRsnCd | string(최대 20자) / null | 아니요 | 반품사유코드 (선택) |
| rtnRsn | string(최대 500자) / null | 아니요 | 반품사유 (선택) |
| rtnLocCd | string(최대 20자) / null | 아니요 | 반품입고창고 (선택) |
| rtnRmk | string(최대 500자) / null | 아니요 | 상세비고 (선택) |

요청 JSON:

```json
{
  "rtnDt": "2026-10-21",
  "areaCd": "100",
  "coNo": "PRS-C001",
  "rtnUsrId": "SY",
  "rtnRmk": "반품등록",
  "details": [
    {
      "orgInsrlNo": "O261020-0001",
      "orgInsrlSeq": 1,
      "rtnQty": "1.00000",
      "rtnPrc": "10000.000",
      "rtnTaxAmt": "0.000",
      "rtnRsnCd": null,
      "rtnRsn": "제품 불량",
      "rtnLocCd": "100",
      "rtnRmk": null
    }
  ]
}
```

응답 예:

```json
[
  {
    "rtnCd": "OK",
    "rtnMsg": "반품등록 완료",
    "rtnNo": "QC261021-0001",
    "rtnDt": "2026-10-21",
    "rtnSeq": 1,
    "orgInsrlNo": "O261020-0001",
    "orgInsrlSeq": 1,
    "itmCd": "PRD-PRS-001",
    "rtnQty": "1.00000",
    "rtnSt": "R"
  }
]
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rtnCd | string | 반품 코드 |
| rtnMsg | string / null | 반품 메시지 |
| rtnNo | string | 반품 번호 |
| rtnDt | string / null | 반품 일시 |
| rtnSeq | integer | 반품 순번 |
| orgInsrlNo | string / null | 원본 출고 번호 |
| orgInsrlSeq | integer / null | 원본 출고 순번 |
| itmCd | string / null | 품목 코드 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnSt | string | 반품 상태 |

반품번호는 DB 자동채번. 단가 null은 원출고단가, 부가세 null은 0으로 처리한다. 응답을 모든 상세 행에 대해 처리해야 한다.

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품신청 수정

`PUT /inaud/sal/return/{rtn_no}/{rtn_seq}` → `dbo.SP_SAL_RTN_UPDATE`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| path | rtn_no | string | 예 | 반품번호 |
| path | rtn_seq | integer | 예 | 반품순번 |
| Body | rtnQty | number / string(decimal) | 예 | 반품수량 (양수, 소수 5자리) |
| Body | rtnPrc | number / string(decimal) / null | 아니요 | 반품단가. null은 기존값 유지 |
| Body | rtnTaxAmt | number / string(decimal) / null | 아니요 | 반품 부가세. null은 기존값 유지 |
| Body | rtnRsnCd | string(최대 20자) / null | 아니요 | 반품사유코드. null 유지, 빈 문자열 삭제 |
| Body | rtnRsn | string(최대 500자) / null | 아니요 | 반품사유. null 유지, 빈 문자열 삭제 |
| Body | rtnLocCd | string(최대 20자) / null | 아니요 | 반품입고창고. null 유지, 빈 문자열 삭제 |
| Body | rtnRmk | string(최대 500자) / null | 아니요 | 상세비고. null 유지, 빈 문자열 삭제 |

요청 JSON:

```json
{
  "rtnQty": "1.00000",
  "rtnRsn": "제품 불량",
  "rtnRmk": ""
}
```

응답 예:

```json
{
  "rtnCd": "OK",
  "rtnMsg": "반품수정 완료",
  "rtnNo": "QC261021-0001",
  "rtnSeq": 1,
  "orgInsrlNo": "O261020-0001",
  "orgInsrlSeq": 1,
  "itmCd": "PRD-PRS-001",
  "rtnQty": "1.00000",
  "rtnPrc": "10000.000",
  "rtnSupplyAmt": "10000.000",
  "rtnTaxAmt": "0.000",
  "rtnAmt": "10000.000",
  "rtnRsnCd": null,
  "rtnRsn": "제품 불량",
  "rtnLocCd": null,
  "rtnRmk": "",
  "rtnSt": "R"
}
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rtnCd | string | 반품 코드 |
| rtnMsg | string / null | 반품 메시지 |
| rtnNo | string | 반품 번호 |
| rtnSeq | integer | 반품 순번 |
| orgInsrlNo | string / null | 원본 출고 번호 |
| orgInsrlSeq | integer / null | 원본 출고 순번 |
| itmCd | string / null | 품목 코드 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnPrc | string(decimal) / null | 반품 단가 |
| rtnSupplyAmt | string(decimal) / null | 반품 공급가 금액 |
| rtnTaxAmt | string(decimal) / null | 반품 부가세 금액 |
| rtnAmt | string(decimal) / null | 반품 금액 |
| rtnRsnCd | string / null | 반품 사유 코드 |
| rtnRsn | string / null | 반품 사유 |
| rtnLocCd | string / null | 반품 창고 코드 |
| rtnRmk | string / null | 반품 비고 |
| rtnSt | string | 반품 상태 |

R 상태만 수정 가능하다. 선택값 생략/null은 기존값 유지, 빈 문자열은 텍스트 삭제, 단가·부가세 0은 실제 0으로 변경한다. 수량은 필수다.

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 반품신청 취소

`DELETE /inaud/sal/return/{rtn_no}/{rtn_seq}` → `dbo.SP_SAL_RTN_DELETE`

| 위치 | 이름 | 타입 | 필수 | 설명 |
|---|---|---|---|---|
| path | rtn_no | string | 예 | 반품번호 |
| path | rtn_seq | integer | 예 | 반품순번 |
| Body | cancelRsn | string(최대 500자) / null | 아니요 | 취소사유 (생략 가능) |

요청 JSON:

```json
{
  "cancelRsn": "고객 요청 취소"
}
```

응답 예:

```json
{
  "rtnCd": "OK",
  "rtnMsg": "반품신청 취소 완료",
  "rtnNo": "QC261021-0001",
  "rtnSeq": 1,
  "orgInsrlNo": "O261020-0001",
  "orgInsrlSeq": 1,
  "itmCd": "PRD-PRS-001",
  "rtnQty": "1.00000",
  "rtnSt": "C",
  "rtnStNm": "신청취소"
}
```

응답 필드:

| 필드 | 타입 | 설명 |
|---|---|---|
| rtnCd | string | 반품 코드 |
| rtnMsg | string / null | 반품 메시지 |
| rtnNo | string | 반품 번호 |
| rtnSeq | integer | 반품 순번 |
| orgInsrlNo | string / null | 원본 출고 번호 |
| orgInsrlSeq | integer / null | 원본 출고 순번 |
| itmCd | string / null | 품목 코드 |
| rtnQty | string(decimal) / null | 반품 수량 |
| rtnSt | string | 반품 상태 |
| rtnStNm | string / null | 반품 상태 명칭 |

기존 DELETE API와 동일한 Body 방식을 사용한다. Body 전체 생략도 가능하다. 물리삭제가 아닌 R → C 변경이며 CANCEL 이력을 남긴다. A/C는 취소할 수 없다.

오류: 입력 검증 실패는 422, 인증 누락은 401/403, DB 업무 오류는 400, 시스템 오류는 500이다. 아래 공통 오류 예시를 적용한다.

## 오류 예시

- 400: `{"detail":"Return quantity exceeds available shipment quantity."}`
- 400: `{"detail":"Only pending return details can be updated."}`
- 400: `{"detail":"Only pending return details can be cancelled."}`
- 401: `{"detail":"로그인 채널코드와 사용자 ID를 확인할 수 없습니다."}`
- 422 날짜 범위: `{"detail":"조회 일자 범위를 확인하세요."}`
- 422 Pydantic 검증: `{"detail":[{"type":"missing","loc":["body","rtnDt"],"msg":"Field required","input":{}}]}`
- 500: `{"detail":"요청 처리 중 오류가 발생했습니다."}`

DB THROW 업무 오류 문구는 기존 공통 예외 처리기로 전달한다. 쓰기 실패 시 rollback하며 자동 재시도하지 않는다. 프로시저 내부 트랜잭션은 기존 서비스처럼 바깥 세션 commit/rollback과 함께 사용한다. 결과셋 뒤 지연 오류까지 확인하고 세션을 commit한다.

## 화면 연동 및 프론트엔드 안내

1. 최초 조회: 출고일자·거래처 조건으로 IGS_LIST를 호출하고 상단만 표시한다. 하단과 기존 선택 키를 비운다. 상단 행을 선택하기 전에는 REG_LIST를 호출하지 않는다.
2. 상단 행 선택: `insrlNo`, `insrlSeq`를 저장한다. 이전 하단을 즉시 비우고 `orgInsrlNo`, `orgInsrlSeq`만 전달하여 REG_LIST를 호출한다. 품목코드만으로 연결하지 않는다.
3. 비동기 순서: 새 상단 행을 선택할 때 이전 요청을 AbortController로 취소하거나 요청 일련번호를 증가시킨다. 응답 처리 시 요청 키와 현재 선택 키가 모두 일치할 때만 하단에 반영하여 늦게 도착한 이전 출고의 응답을 무시한다.
4. 반품등록: 선택한 원출고상세로 수량·사유·창고를 입력하고 기존 POST를 호출한다. 성공 후 상단 목록을 다시 조회하고 선택했던 번호+순번으로 선택을 복원한 뒤 하단도 다시 조회한다. 해당 행이 새 상단 결과에 없으면 선택과 하단을 비운다.
5. 수정·취소: 하단 R 행만 PUT/DELETE 버튼을 활성화한다. A/C는 비활성화한다. 성공 후 상단 목록과 현재 선택한 출고의 하단을 갱신한다. 갱신 중 선택이 바뀌면 이전 선택의 응답은 반영하지 않는다.

상단에는 출고번호·수주번호·품목코드·품명·규격·출고수량·반품가능수량을 표시한다. 하단에는 선택 출고에 연결된 반품번호·품목·반품수량·금액·사유·상태를 표시한다.

통합검색은 출고번호·수주번호·품명 등의 개별 검색창을 하나로 합쳐 **현재 로딩된 상단 목록**을 프론트엔드에서 필터링한다. 서버 전체 데이터 검색이 아니며 백엔드 검색 파라미터/API는 추가하지 않는다.

- 저장 중 버튼을 비활성화하고 진행 상태를 표시한다. 응답이 불확실하면 목록을 다시 조회하며 POST를 무조건 재시도하지 않는다. 중복 등록 방지 키는 제공하지 않는다.
- 입력 수량은 반품가능수량 이내로 안내하며 DB가 최종 검증한다.
- 취소는 R → C 상태변경이며 취소 수량은 유효 신청수량에서 제외된다. RBS 수불은 추후 승인관리에서만 발생한다.

## 구현·검증 보고

참고한 기존 구현: `app/services/sal/clt_bil_ins_service.py`, `app/services/sal/clt_bil_list_service.py`와 해당 schema/router. DELETE Body는 `app/routers/sal/clt_bil_del_router.py`를 참고했다.

기존 앱에는 전역 prefix가 없어서 `app/main.py`의 신규 include_router에만 `/inaud`를 추가했다. 다른 업무 라우터는 변경하지 않았다. 최초 구현에서는 KSTD 프로시저를 수정하지 않았고, 이번 조회 구조 수정에서는 아래 두 프로시저만 백업 후 ALTER했다.

실제 KSTD 읽기 검증: IGS 1행, 등록내역 2행, 마스터 2행, 지정 반품 상세 1행. 확인일 2026-10-21. 데이터 존재를 자동 테스트의 전제로 사용하지 않는다. 프로시저 정의는 `sal_return_procedure_snapshot.txt`, 조회 컬럼/자료형은 `sal_return_metadata.json`, 읽기 결과 표본은 `sal_return_read_verification.json`에 기록했다.

쓰기 API는 Mock으로 검증했다. 실제 등록·수정·취소·잠금 경합·DB 롤백·쓰기 반환값의 실데이터 검증은 실행하지 않았으며 별도 승인 후 진행한다. 최초 샌드박스 DB 연결은 ODBC 암호화 초기화 오류로 실패했고, 제한 밖의 읽기 전용 연결로 확인했다. 프로시저나 DB 설정 변경은 없었다.

테스트 명령 및 최종 결과는 아래에 기록한다. .venv에 httpx가 없어 로컬 Anaconda의 설치된 httpx를 보조 경로로 사용했다. 재현 환경은 기존 requirements 설치 후 개발용 `httpx==0.28.1`이 추가로 필요하다.


신규/수정 파일 전체 목록:

- `app/main.py`
- `app/schemas/sal/sal_rtn_igs_list_schema.py`
- `app/schemas/sal/sal_rtn_reg_list_schema.py`
- `app/schemas/sal/sal_rtn_mst_list_schema.py`
- `app/schemas/sal/sal_rtn_dtl_list_schema.py`
- `app/schemas/sal/sal_rtn_ins_schema.py`
- `app/schemas/sal/sal_rtn_upd_schema.py`
- `app/schemas/sal/sal_rtn_del_schema.py`
- `app/services/sal/sal_rtn_igs_list_service.py`
- `app/services/sal/sal_rtn_reg_list_service.py`
- `app/services/sal/sal_rtn_mst_list_service.py`
- `app/services/sal/sal_rtn_dtl_list_service.py`
- `app/services/sal/sal_rtn_ins_service.py`
- `app/services/sal/sal_rtn_upd_service.py`
- `app/services/sal/sal_rtn_del_service.py`
- `app/routers/sal/sal_rtn_igs_list_router.py`
- `app/routers/sal/sal_rtn_reg_list_router.py`
- `app/routers/sal/sal_rtn_mst_list_router.py`
- `app/routers/sal/sal_rtn_dtl_list_router.py`
- `app/routers/sal/sal_rtn_ins_router.py`
- `app/routers/sal/sal_rtn_upd_router.py`
- `app/routers/sal/sal_rtn_del_router.py`
- `tests/test_sal_return_registration_api.py`
- `docs/sal_return_registration_api.md`
- `docs/sal_return_procedure_snapshot.txt`
- `docs/sal_return_metadata.json`
- `docs/sal_return_read_verification.json`

최종 자동 테스트: **168개 성공 / 실패 0개** (반품 API 테스트 15개 + 기존 회귀 테스트 153개).

실행 명령 (PowerShell, 현재 환경):

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

추가 확인: 실제 반품 데이터 쓰기 검증은 별도 승인 후 진행한다. 배포 프록시의 `/inaud` 보존 여부를 확인한다. 이 저장소에는 해당 화면 프론트엔드가 없어 위 선택·비동기 갱신 동작은 프론트엔드에 적용해야 한다.


## 2026-10-21 조회 구조 수정 및 적용 결과

변경 전 정의를 `sql/return_registration_fix/SP_SAL_RTN_IGS_LIST.before.sql`, `SP_SAL_RTN_REG_LIST.before.sql`에 백업한 후 같은 폴더의 `.sql` ALTER 스크립트를 KSTD에 적용했다.

- IGS_LIST: 채널+품목코드로 TB_CD_ITM LEFT JOIN, 품명·규격 추가. 기존 반환 컬럼과 수량 계산식을 유지했다.
- REG_LIST: `@ORG_INSRL_NO VARCHAR(15)=NULL`, `@ORG_INSRL_SEQ NUMERIC(5,0)=NULL`과 상세 일치 필터 추가. 기존 필터와 반환 컬럼 유지.
- API: IGS schema/service에 itmNm/itmSzNm 추가. REG router/service에 orgInsrlNo/orgInsrlSeq 추가 및 함께 필수 검증. 기존 7개 URL 유지.
- 나머지 5개 프로시저 정의는 적용 전후 동일함을 확인했다. 반품 데이터 등록·수정·취소는 실행하지 않았다.

실제 KSTD, 채널 C250915-SY 조회 검증:

| 항목 | 결과 |
|---|---|
| 상단 건수 | 변경 전 1행 → 변경 후 1행 |
| 기존 상단 컬럼값 | 전체 동일 (수량 계산 포함) |
| 품목 | PRD-PRS-001 / 프론트 브라켓 LH / 1.6T × 120 × 180 |
| 출고수량 / 유효 반품수량 / 반품가능수량 | 10 / 2 / 8 |
| 선택 O261020-0001, 순번 1 | 2행, R·C 포함 |
| QC261021-0001 | R, 반품수량 2 |
| 다른 출고번호 또는 순번 | 빈 목록 |
| SQL 기존 선택조건 없는 REG 호출 | 변경 전후 결과 동일 |
| 품목 JOIN 중복 | 해당 채널의 중복 품목키 0건 |

A 상태와 서로 다른 반품일자의 실데이터 표본은 현재 선택 출고에서 확인되지 않았다. 날짜·상태를 생략한 파라미터 전달과 R/A/C 결과 매핑은 Mock으로 확인했고 SQL은 원출고 두 키로 제한한다. 상세 결과는 `sql/return_registration_fix/verification.json`에 기록했다.

이번 변경 파일: `app/schemas/sal/sal_rtn_igs_list_schema.py`, `app/services/sal/sal_rtn_igs_list_service.py`, `app/services/sal/sal_rtn_reg_list_service.py`, `app/routers/sal/sal_rtn_reg_list_router.py`, `tests/test_sal_return_registration_api.py`, 이 문서 및 조회 메타데이터/표본/프로시저 스냅샷, `sql/return_registration_fix/`의 백업·ALTER·검증 파일.

실제 FastAPI 읽기 검증도 완료했다(인증 사용자 의존성만 테스트 채널로 대체, 실제 KSTD 연결 사용). IGS 200 및 품명·규격/10·8 수량 확인, REG 200 및 선택 출고의 2행 확인, 무관 순번 200/[], 순번 누락 422를 확인했다. 결과는 `sql/return_registration_fix/api_verification.json`에 기록했다.
