# 영업관리 수금현황 조회 API 개발 보고

작성일: 2026-10-20

## 구현 범위 및 파일

기존 `clt_bil_mst`와 `clt_bil_dtl`의 Schema / Service / Router, 인증, DB 세션, 전역 예외 처리, Decimal 직렬화 패턴을 확인해 적용했다.

신규 운영 Python 파일 9개:

```text
app/schemas/sal/clt_status_list_schema.py
app/services/sal/clt_status_list_service.py
app/routers/sal/clt_status_list_router.py
app/schemas/sal/clt_status_sum_schema.py
app/services/sal/clt_status_sum_service.py
app/routers/sal/clt_status_sum_router.py
app/schemas/sal/clt_status_hist_schema.py
app/services/sal/clt_status_hist_service.py
app/routers/sal/clt_status_hist_router.py
```

기존 파일 수정: `app/main.py`에 신규 Router import 3개와 등록 3개를 추가했다. 기존 수금관리 모듈과 SQL, 테이블은 수정하지 않았다.

추가 산출물: `tests/test_clt_status_api.py`, 본 보고서.

## API 및 프로시저 매핑

| Method | 경로 | 프로시저 |
| --- | --- | --- |
| GET | `/sal/clt/status/list` | `dbo.SP_SAL_CLT_STATUS_LIST` |
| GET | `/sal/clt/status/summary` | `dbo.SP_SAL_CLT_STATUS_SUM` |
| GET | `/sal/clt/status/history/{slRlseNo}` | `dbo.SP_SAL_CLT_STATUS_HIST` |

목록과 KPI는 동일한 Query 조건을 사용한다.

| 입력 | SQL 파라미터 | 필수 / 기본값 |
| --- | --- | --- |
| 로그인 사용자 `chnlCd` | `@CHNL_CD` | 필수, 인증에서만 추출 |
| `fmDt` | `@FM_DT` | 필수, YYYY-MM-DD |
| `toDt` | `@TO_DT` | 필수, YYYY-MM-DD |
| `coNo` | `@CO_NO` | 선택, NULL, 최대 20자 |
| `areaCd` | `@AREA_CD` | 선택, NULL, 최대 20자 |
| `cltSt` | `@CLT_ST` | 선택, A |
| `slUsrId` | `@SL_USR_ID` | 선택, NULL, 최대 50자 |

이력은 로그인 채널 `@CHNL_CD`와 Path `slRlseNo` → `@SL_RLSE_NO`(필수, 최대 50자)만 전달한다. SQLAlchemy `text` 및 바인딩 파라미터를 사용하며 사용자 입력을 SQL에 연결하지 않는다.

선택 문자열은 공백을 제거하고 빈 문자열 및 `null` / `none` / `undefined`를 NULL로 정규화한다. 날짜를 검증하고 SQL에는 ISO 날짜 문자열을 전달한다. 시작일 > 종료일은 400, 누락·날짜 형식 오류·잘못된 상태·길이 초과는 422다. 기존 수주 조회와 같이 종료일 `9999-12-31`은 400으로 제한한다.

## 인증 및 업무 처리

`get_current_user`와 `app.db.session.get_db`를 그대로 사용한다. 채널은 로그인 정보에서 추출하며 외부 Query `chnlCd`는 SQL 파라미터에 영향을 주지 않는다. 로그인 채널 누락은 401이다. DB 오류는 기존 전역 예외 처리기로 전달되어 내부 연결정보가 노출되지 않는다.

`A/N/P/C/O/Z`를 검증하고 기본값 A를 적용한다. DB가 반환한 `CLT_ST`, `CLT_ST_NM`을 유지하며 C와 O를 합치지 않는다. 금액, 상태, 건수 및 정렬을 Python에서 재계산하지 않는다. 별도 JOIN, UPDATE, commit, rollback을 추가하지 않았다.

목록과 KPI는 수주일자 기준의 동일한 조건을 전달한다. 수금액의 전체 기간 누적 집계와 KPI 계산은 각 프로시저의 책임이다. 이력은 수주번호 기준이며 `cltAmt`가 해당 수주의 적용액, `mstCltAmt`가 수금번호 전체 금액이다.

## 응답 및 Swagger

금액은 `Decimal | None`을 사용한다. 기존 Pydantic v2 응답처럼 Decimal을 JSON 문자열로 직렬화해 정밀도를 보존한다. NULL은 null로 유지한다. 프로시저 명세의 날짜 문자열 `YYYY-MM-DD`, 일시 문자열 `YYYY-MM-DD HH:MM:SS`를 그대로 반환한다. `cltBilSeq`도 기존 수금상세와 같이 Decimal을 사용한다.

목록·이력이 없으면 HTTP 200과 `{"items": []}`를 반환한다. KPI의 조회 대상이 없으면 프로시저가 반환하는 0 집계 행을 매핑한다. 프로시저가 계약과 달리 행 자체를 반환하지 않으면 500으로 처리하며 가짜 집계값을 만들지 않는다.

Swagger 공통 Tag는 `SAL - 수금현황`이며 Summary는 각각 `Get Collection Status List`, `Get Collection Status Summary`, `Get Collection Status History`다. 응답 모델, 한글 필드 설명, Query/Path 예시, 전체 응답 예시와 인증 의존성이 등록되어 있다. `/sal` prefix가 중복되지 않음을 자동 테스트로 확인한다.

호출 예:

```http
GET /sal/clt/status/list?fmDt=2026-01-01&toDt=2026-12-31&areaCd=100&cltSt=A
GET /sal/clt/status/summary?fmDt=2026-01-01&toDt=2026-12-31&areaCd=100&cltSt=A
GET /sal/clt/status/history/S261007-0002
```

## 검증 결과 및 한계

KSTD 연결을 기존 설정과 pyodbc, 연결 제한시간 5초로 시도했으나 `OperationalError`, SQLSTATE `08001`로 실패했다. 비밀번호나 연결 문자열은 출력하지 않았다. 프로시저 존재 여부·실제 반환 타입·파라미터 정의·실제 데이터는 확인하지 못했으며 첨부 명세에 따라 구현했다.

신규 Mock API 테스트 12개는 성공 12, 실패 0이다. 상태 6종과 목록/KPI의 동일 바인딩, 필터·기본값·정규화·SQL 바인딩, Decimal 정밀도·NULL, 이력 금액 구분·날짜·비고·여러 행의 반환 순서 유지, 빈 결과, 입력 검증, 인증·로그인 채널 사용, 안전한 DB 오류 응답, OpenAPI와 기존 경로 등록을 확인했다. 반복 조건은 subTest 또는 루프로 실행하며 테스트 개수는 메서드 기준이다.

가상환경에 httpx가 없어 기본 실행은 관련 테스트 모듈 7개의 import에 실패했다. 패키지 설치도 배포본을 찾지 못했다. PC의 기존 Anaconda 설치에 있는 httpx를 테스트 프로세스의 검색 경로 끝에 추가하여 검증했다. 프로젝트 의존성 파일은 변경하지 않았다.

재현 명령(PowerShell, 본 PC 기준):

```powershell
.venv/Scripts/python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; r=unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.discover('tests')); sys.exit(not r.wasSuccessful())"
```

실제 DB 미검증 항목: 각 상태의 업무 판정, 실제 필터·경계일 동작, 목록 합계와 KPI의 수치 일치, 완납 건수에서 초과수금 제외, 전체 기간 누적 수금액, 여러 수금번호/수주 연결의 집계 정확성, 최신 수금일자 순 정렬 자체, DB 수준 채널 격리, 삭제 반영 및 기존 수금관리의 실DB 회귀. Mock은 API의 바인딩과 반환 동작을 검증하며 이러한 DB 업무 규칙의 정확성을 증명하지 않는다.

전체 자동 테스트 최종 결과: **103개 성공, 실패 0, 오류 0**. 신규 수금현황 12개와 기존 테스트 91개를 포함한다. 기존 수금관리 6개 모듈의 Mock 회귀 테스트도 모두 통과했다.

## 목록 반환 필드 및 응답 예시

| SQL 컬럼 | API 필드 | 설명 |
| --- | --- | --- |
| `RN` | `rn` | 순번 |
| `SL_RLSE_NO` | `slRlseNo` | 수주번호 |
| `SL_RLSE_DT` | `slRlseDt` | 수주일자 (YYYY-MM-DD) |
| `AREA_CD` | `areaCd` | 영업지역코드 |
| `CO_NO` | `coNo` | 거래처코드 |
| `CO_NM` | `coNm` | 거래처명 |
| `SL_USR_ID` | `slUsrId` | 수주 담당자 ID |
| `SUPPLY_AMT` | `supplyAmt` | 공급가 |
| `TAX_AMT` | `taxAmt` | 부가세 |
| `SL_AMT` | `slAmt` | 수주금액 |
| `CLT_AMT` | `cltAmt` | 수주에 적용된 수금액 |
| `RMN_AMT` | `rmnAmt` | 미수잔액 |
| `LAST_CLT_DT` | `lastCltDt` | 최근 수금일자 (YYYY-MM-DD) |
| `CLT_CNT` | `cltCnt` | 수금 디테일 적용 건수 |
| `CLT_ST` | `cltSt` | 수금상태 코드 |
| `CLT_ST_NM` | `cltStNm` | 수금상태명 |
| `SL_RMK` | `slRmk` | 수주 비고 |

예시는 구조 설명용이며 실제 DB 데이터가 아니다.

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
      "cltAmt": "1000000",
      "rmnAmt": "30150000",
      "lastCltDt": "2026-10-19",
      "cltCnt": 1,
      "cltSt": "P",
      "cltStNm": "부분수금",
      "slRmk": null
    }
  ]
}
```

## KPI 반환 필드 및 응답 예시

| SQL 컬럼 | API 필드 | 설명 |
| --- | --- | --- |
| `TOTAL_SL_AMT` | `totalSlAmt` | 총 수주금액 |
| `TOTAL_CLT_AMT` | `totalCltAmt` | 총 수금액 |
| `TOTAL_RMN_AMT` | `totalRmnAmt` | 총 미수잔액 |
| `COMPLETE_CNT` | `completeCnt` | 완납 건수 (C만 포함) |

예시는 구조 설명용이며 실제 DB 데이터가 아니다.

```json
{
  "totalSlAmt": "285600000",
  "totalCltAmt": "187200000",
  "totalRmnAmt": "98400000",
  "completeCnt": 7
}
```

## 이력 반환 필드 및 응답 예시

| SQL 컬럼 | API 필드 | 설명 |
| --- | --- | --- |
| `RN` | `rn` | 순번 |
| `SL_RLSE_NO` | `slRlseNo` | 수주번호 |
| `SL_RLSE_DT` | `slRlseDt` | 수주일자 (YYYY-MM-DD) |
| `CLT_BIL_NO` | `cltBilNo` | 수금번호 |
| `AREA_CD` | `areaCd` | 영업지역코드 |
| `CLT_BIL_DT` | `cltBilDt` | 수금일자 (YYYY-MM-DD) |
| `CO_NO` | `coNo` | 거래처코드 |
| `CO_NM` | `coNm` | 거래처명 |
| `CLT_CD` | `cltCd` | 수금방법코드 |
| `BANK_ACCT_CD` | `bankAcctCd` | 입금계좌코드 |
| `BANK_ACCT_NM` | `bankAcctNm` | 입금계좌명 |
| `CLT_USR_NM` | `cltUsrNm` | 수금 담당자명 |
| `MST_CLT_AMT` | `mstCltAmt` | 수금번호 전체 수금액 |
| `CLT_BIL_SEQ` | `cltBilSeq` | 수금 디테일 순번 |
| `CLT_AMT` | `cltAmt` | 수주에 적용된 수금액 |
| `CLT_RMK` | `cltRmk` | 수주별 수금 비고 |
| `BIL_RMK` | `bilRmk` | 수금 마스터 비고 |
| `CRE_USR_ID` | `creUsrId` | 등록자 |
| `CRE_DT` | `creDt` | 등록일시 (YYYY-MM-DD HH:MM:SS) |
| `UPD_USR_ID` | `updUsrId` | 수정자 |
| `UPD_DT` | `updDt` | 수정일시 (YYYY-MM-DD HH:MM:SS) |

예시는 구조 설명용이며 실제 DB 데이터가 아니다.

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
      "updDt": "2026-10-19 17:30:00"
    }
  ]
}
```
