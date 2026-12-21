# 수금현황 Summary 월별 채권관리 전환 결과

작업일: 2026-10-21

## 변경 결과와 파일

기존 `GET /sal/clt/status/summary`와 `dbo.SP_SAL_CLT_STATUS_SUM` 이름을 유지하며 월별 채권관리 계약으로 변경했다. 작업 전 기존 Summary와 거래처 월간 Schema / Service / Router 패턴을 확인했다. 응답은 기존처럼 래퍼 없는 단일 객체이며 금액은 Decimal 기반 JSON 문자열이다.

수정한 운영 파일은 다음 3개다.

- `app/schemas/sal/clt_status_sum_schema.py`
- `app/services/sal/clt_status_sum_service.py`
- `app/routers/sal/clt_status_sum_router.py`

기존 테스트 `tests/test_clt_status_api.py`, `tests/test_clt_status_month_api.py`의 이전 Summary 계약 관련 fixture와 assertion을 갱신했다. 신규 `tests/test_clt_status_sum_month_api.py`에 Summary 전용 테스트 5개를 추가했다. 본 보고서를 추가했다.

신규 API나 라우터 등록을 추가하지 않았다. 함수명 `clt_status_sum`, 서비스 `CltStatusSumService.get_summary`, 모델 `CltStatusSumResponse`, Tag `SAL - 수금현황`과 Summary `Get Collection Status Summary`를 유지했다. 다른 운영 모듈은 작업 전후 해시 비교로 변경 없음을 확인했다. DB 프로시저 및 테이블 변경, DB 쓰기, 배포·재시작은 수행하지 않았다.

## 요청 변경

| 입력 | SQL 파라미터 | 필수/기본값 |
| --- | --- | --- |
| 로그인 사용자 chnlCd | `@CHNL_CD` | 인증에서 자동 추출 |
| `ym` | `@YM` | 필수, YYYY-MM |
| `coNo` | `@CO_NO` | 선택, NULL, 최대 20자 |
| `areaCd` | `@AREA_CD` | 선택, NULL, 최대 20자 |

`fmDt`, `toDt`, `cltSt`, `slUsrId`를 함수 인자·Swagger·서비스·SQL 바인딩에서 제거했다. 옛 날짜 범위만 전달하면 ym 누락으로 422다. 기존 FastAPI 정책상 알 수 없는 Query는 무시되므로 ym과 함께 옛 조건을 전달해도 프로시저에 전달되지 않는다.

월 형식은 다른 월간 API와 동일하게 ASCII YYYY-MM, 연도 0001~9999, 월 01~12를 허용한다. 누락, 빈 값, `202610`, `2026-10-21`, `2026-13`, 공백 포함, 0000년은 422다. 선택 문자열은 기존대로 trim 후 빈 값/null/none/undefined를 NULL로 정규화한다.

로그인 사용자 기반 get_current_user 및 get_db를 유지하며 프론트엔드에서 chnlCd를 선언하지 않는다. SQLAlchemy text와 named parameter 4개로 실행한다. 신원·채널은 외부 Query로 변경되지 않는다. 서비스 검증 400, 인증 채널 누락 401, 입력 오류 422, 기존 전역 DB 오류 응답 정책을 유지한다.

## 응답 매핑

| SQL 컬럼 | JSON 필드 | 의미 |
| --- | --- | --- |
| `TOTAL_PREV_RMN_AMT` | `totalPrevRmnAmt` | 전월말 채권잔액 합계 |
| `TOTAL_SALE_AMT` | `totalSaleAmt` | 당기 판매출고 매출액 합계, 부가세 포함 |
| `TOTAL_CLT_AMT` | `totalCltAmt` | 당기 실제 수금액 합계, 누적수금 아님 |
| `TOTAL_DC_AMT` | `totalDcAmt` | 당기 수금할인액 합계 |
| `TOTAL_RMN_AMT` | `totalRmnAmt` | 당월말 출고매출 기준 채권잔액 합계 |
| `CO_CNT` | `coCnt` | 조회 결과에 포함된 거래처 수 |

`totalSlAmt`와 `completeCnt`는 제거했다. `totalCltAmt`와 `totalRmnAmt`는 이름을 유지하지만 위와 같이 의미를 변경했다. 전월잔액 + 당기매출 − 당기수금 − 당기할인 계산은 DB에서 수행하며 Python은 보정·재계산하지 않는다. 음수 잔액과 Decimal 정밀도를 그대로 보존한다. NULL/누락은 기존 모델 정책에 따라 None이며 값을 추정하지 않는다.

조회 대상이 없어도 DB가 반환하는 금액 0, 거래처 수 0의 한 행을 매핑한다. 프로시저가 계약과 달리 행 자체를 반환하지 않으면 기존 RuntimeError/500 처리를 유지하며 가짜 KPI를 생성하지 않는다.

## Swagger 예시

Query별 한글 설명·필수 여부·예시 및 응답 필드별 의미를 반영했다. 200 응답에 특정 거래처와 전체 거래처를 선택 가능한 예시로 제공하고 기본 422 응답을 유지했다. 아래 값은 요청서 제공 예시이며 이번 실DB 실행 결과가 아니다.

특정 거래처 요청:

```http
GET /sal/clt/status/summary?ym=2026-10&coNo=PRS-C001&areaCd=100
```

```json
{
  "totalPrevRmnAmt": "0.000",
  "totalSaleAmt": "100000.000",
  "totalCltAmt": "7013000.000",
  "totalDcAmt": "1300.000",
  "totalRmnAmt": "-6914300.000",
  "coCnt": 1
}
```

전체 거래처 요청:

```http
GET /sal/clt/status/summary?ym=2026-10
```

```json
{
  "totalPrevRmnAmt": "2880.000",
  "totalSaleAmt": "100000.000",
  "totalCltAmt": "7013000.000",
  "totalDcAmt": "1300.000",
  "totalRmnAmt": "-6911420.000",
  "coCnt": 2
}
```

## 검증 결과

전체 자동 테스트 **153개 성공, 실패 0, 오류 0**. 기존 148개는 변경된 Summary 계약에 필요한 fixture/assertion을 갱신한 뒤 통과했고 전용 테스트 5개도 통과했다. 특정/전체 거래처 매핑·정확한 음수 값, 0 집계 행, 고정밀 Decimal, 계산하지 않는 DB 값 전달, 필수 월·형식·길이 검증, NULL 정규화, SQL 파라미터 4개 및 제거된 바인딩, 로그인 채널, Swagger 예시의 모델 검증, 응답 필드 6개와 단일 경로 등록을 확인했다. 기존 인증·DB 오류·빈 집계 행 실패와 월간 거래처/수주/이력·수금관리 조회/등록/수정/삭제 등 회귀 테스트도 통과했다.

```powershell
.venv/Scripts/python.exe -c "import sys,unittest,logging; logging.disable(logging.CRITICAL); sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); r=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not r.wasSuccessful())"
```

가상환경에 없는 httpx는 이전 검증과 같이 기존 로컬 Anaconda 패키지를 테스트 프로세스에서만 참조했다. 의존성 파일 및 서버 환경은 변경하지 않았다.

기존 DB 설정과 timeout=5로 연결하여 Summary 프로시저의 sys.parameters를 읽으려 했으나 연결 단계에서 `OperationalError`, SQLSTATE `08001`로 실패했다. 따라서 실제 프로시저를 실행하지 못했고, 사용자가 완료했다고 명시한 DB 적용·테스트 결과를 이번 환경에서 독립적으로 검증하지 못했다.

연결 가능한 환경에서 테스트 채널 `C250915-SY`, `ym=2026-10`, 선택 `coNo=PRS-C001`, `areaCd=100` 및 전체 거래처로 확인해야 한다. 실제 파라미터/반환 컬럼 정의, 0 집계 행, 실제 월말 집계와 거래처 수, 음수 잔액, DB 채널 격리 및 실제 DB 기존 기능 회귀는 미검증이다. Mock 결과는 API 계약 검증이며 DB 계산 검증을 대신하지 않는다.

이 변경으로 Summary도 월별 계약을 사용한다. 이전 `docs/clt_status_month_api_report.md`의 “Summary는 날짜 범위를 유지한다”는 설명은 당시 작업 결과이며 이번 변경 이후에는 본 보고서가 최신 계약이다.
