# 자재청구 현황 조회 API 완료 보고서

## 구현 결과

`GET /comm/item/request/status`를 구현하고 `app/main.py`에 등록했다. Swagger 태그는 **COMM - 자재청구 현황**이다. 기존 경로와 충돌하지 않으며 신규 경로에는 GET만 제공한다.

KSTD의 실제 `dbo.SP_COMM_ITM_RQST_STATUS_LIST` 정의·파라미터·결과 메타데이터를 확인했다. 청구마스터/상세 기준 LEFT JOIN, 회차별 행, 전체 IBM 누계 잔량 계산이 요청서와 일치한다. API는 반환 행을 제거하거나 수량을 다시 계산하지 않는다. 기존 API·프로시저·테이블·트리거는 변경하지 않았고 DB 쓰기는 수행하지 않았다. 이전 출고이력 보완 제안 SQL의 적용 여부와 관계없이 이 별도 현황 프로시저를 사용한다.

## 파일 목록

신규:

- `app/schemas/inaud/comm_itm_rqst_status_schema.py`
- `app/services/inaud/comm_itm_rqst_status_service.py`
- `app/routers/inaud/comm_itm_rqst_status_router.py`
- `tests/test_comm_itm_rqst_status_api.py`
- `tests/inspect_comm_item_request_status_db.py`: 명시적 읽기 전용 구조 조사
- `tests/verify_comm_item_request_status_db.py`: 명시적 실제 DB/API 조회 검증
- `docs/comm_item_request_status_openapi.json`: 실제 앱에서 생성한 신규 API 명세
- `docs/comm_item_request_status_db.json`: 실제 프로시저 정의·입출력 메타데이터
- `docs/comm_item_request_status_integration.json`: 실DB 조회 검증 및 실제 테스트 청구서 응답 예시
- `docs/comm_item_request_status_tests.json`: 전체 자동 테스트 집계
- `docs/comm_item_request_status_api_report.md`: 이 문서

수정: `app/main.py`의 라우터 등록, `tests/test_comm_itm_rqst_api.py`의 기존 9개 작업 검사 범위를 기존 3개 경로로 한정. 기존 테스트가 `/comm/item/request`로 시작하는 모든 경로를 집계해 신규 status까지 기존 작업으로 세는 문제만 조정했다. 기존 의뢰등록/출고 API의 코드는 수정하지 않았다.

## Request 및 SQL 파라미터

```http
GET /comm/item/request/status?fmDt=2026-10-01&toDt=2026-10-31
Authorization: Bearer <accessToken>
```

| API 입력 | SQL 바인딩 | 규칙 |
|---|---|---|
| 인증 `chnlCd` | `@CHNL_CD VARCHAR(50)` | 필수. 공개 query/body로 지정 불가 |
| query `fmDt` | `@FM_DT VARCHAR(10)` | 선택 date, YYYY-MM-DD 문자열로 전달. 누락 시 NULL |
| query `toDt` | `@TO_DT VARCHAR(10)` | 선택 date, YYYY-MM-DD 문자열로 전달. 누락 시 NULL |

날짜를 모두 생략하거나 한쪽만 지정할 수 있다. 시작 > 종료는 DB 호출 전 HTTP 400이다. 기간 기준은 청구마스터 RQST_DT이고 양 끝 날짜를 포함한다. 불출일자가 조회기간 밖이어도 청구일자가 포함되면 SQL이 반환한 불출 회차를 그대로 표시한다. 별도 search나 청구번호 필터는 제공하지 않는다.

## Response 필드

`{rtnCd: "OK", rtnMsg: "조회 성공", data: [...]}` 형식이다. 조회 결과 없음은 HTTP 200 + `data: []`다.

| SQL | API | 타입/의미 |
|---|---|---|
| RN | rn | 정수, 표시 순번 |
| RQST_DT | rqstDt | ISO date/null |
| RQST_ITM_NO | rqstItmNo | 청구번호 문자열 |
| RQST_ITM_SEQ | rqstItmSeq | 청구순번 정수 |
| INSRL_NO | insrlNo | 불출번호 문자열/null |
| INSRL_SEQ | insrlSeq | 불출순번 정수/null |
| ITM_GRP_NM | itmGrpNm | 분류명 문자열/null |
| ITM_CD | itmCd | 품번 문자열/null |
| ITM_NM | itmNm | 품명 문자열/null |
| ITM_SZ_NM | itmSzNm | 규격 문자열/null |
| RQST_ITM_QTY | rqstItmQty | 청구수량, Decimal 문자열 |
| INAUD_QTY | inaudQty | 해당 회차 불출수량, Decimal 문자열 |
| RMN_QTY | rmnQty | 전체 IBM 누계 기준 현재 잔량, Decimal 문자열 |
| RQST_ITM_RSN | rqstItmRsn | 청구사유 문자열/null |
| RQST_DEPT_ID | rqstDeptId | 요청부서 ID 문자열/null |
| RQST_USR_ID | rqstUsrId | 요청자 ID 문자열/null |
| RQST_ITM_RMK | rqstItmRmk | 청구비고 문자열/null |

실제 조회 검증에서 `C250915-SY / DO261028-0001`의 상세 2건이 모두 불출이력 없이 반환됐다. 아래는 당시 첫 번째 행을 발췌한 실제 응답이다. 두 행 전체는 integration JSON의 `fixture_response_example`에 기록했다.

```json
{
  "rtnCd": "OK",
  "rtnMsg": "조회 성공",
  "data": [
    {
      "rn": 1,
      "rqstDt": "2026-10-29",
      "rqstItmNo": "DO261028-0001",
      "rqstItmSeq": 1,
      "insrlNo": null,
      "insrlSeq": null,
      "itmGrpNm": "제품",
      "itmCd": "PRD-PRS-001",
      "itmNm": "프론트 브라켓 LH",
      "itmSzNm": "1.6T × 120 × 180",
      "rqstItmQty": "15.0000000000000",
      "inaudQty": "0.00000",
      "rmnQty": "15.0000000000000",
      "rqstItmRsn": "생산 테스트용 자재 추가 요청",
      "rqstDeptId": "61230",
      "rqstUsrId": "SY",
      "rqstItmRmk": "상세 수정 테스트 완료"
    }
  ]
}
```

같은 상세를 여러 번 불출하면 동일 rqstItmNo/rqstItmSeq가 여러 행에 나온다. 서로 다른 회차 수량이더라도 현재 잔량은 동일하다. 화면에서 청구수량이나 잔량을 행 전체에 단순 합산하면 중복 집계될 수 있으므로 청구상세 단위를 구분해야 한다.

## 인증·오류·DB 처리

기존 `get_current_user`의 Bearer 및 로그인 세션 검증을 재사용한다. 인증 결과의 chnlCd가 비었거나 문자열이 아니거나 50자를 초과하면 401이다. URL에 다른 chnlCd를 추가해도 SQL에는 인증 채널만 바인딩한다. 실제 프로시저 응답에는 CHNL_CD 컬럼이 없으므로 임의 채널 필드를 응답에 추가하지 않았으며, SQL 채널 필터와 실DB 다른 채널 조회로 격리를 검증했다.

커서로 기존 프로시저 하나를 파라미터 바인딩해 호출한다. row-count 메시지를 건너뛰고 모든 결과를 읽어 지연 SQL 오류도 확인한다. 조회 Service는 commit이나 DML을 실행하지 않는다. 커서는 finally에서 닫고 Session은 기존 get_db 수명주기에 따라 정리한다.

오류 정책: 입력 형식 422, 역전 기간·SQL 업무 오류 400, 인증/채널 오류 401, DB/시스템 오류 500. Bearer 자체 누락은 기존 인증 의존성 정책을 유지한다. 기존 공통 예외 핸들러가 안전한 업무 메시지만 공개하며 접속정보·시스템 원문은 숨긴다.

## 검증 결과

- 신규 자동 테스트 **8개 통과**. 다수 subTest로 전체/한쪽 기간, 범위 역전·형식 오류, 인증, 채널 위조 무효화, 빈 목록, 단일/다회차/미불출 혼합, NULL·0·Decimal 정밀도 및 17개 필드 매핑, SQL 오류와 Swagger GET 단독 경로를 확인했다.
- 기존 포함 전체 자동 테스트 **293개 통과**, 실패/오류/skip 0건.
- 실DB 읽기 검증 **20개 체크 통과**. API 결과와 동일 파라미터로 직접 호출한 실제 프로시저 결과를 비교했다. 전체/기간/시작일만/종료일만/동일일/범위 밖 빈 결과, 미불출 2행, NULL 키·수량 0·잔량, 다른 채널, 역전 기간을 확인했다.
- 보존 대상 마스터·상세의 모든 컬럼이 검증 전후 동일했고, 프로시저 정의 해시도 동일했다. 업무 데이터 쓰기 0회다.
- Import 및 `/openapi.json` 정상, 신규 operationId/태그/Bearer 확인. 응답 예시가 실제 Schema와 일치한다. 서버 배포·기존 서버 재시작은 수행하지 않았다. reload/재시작 후 `/docs`의 새 태그를 사용할 수 있다.

실DB/API 검증에서는 테스트 사용자로 인증 의존성을 override했다. 실제 Token 로그인부터 시작하는 프론트 E2E는 수행하지 않았다. 실제 보존 청구서는 불출이력이 없으므로 단일/다회차 및 불출/미불출 혼합 시나리오는 Mock과 실제 SQL 정의 검토로 확인했다. 이 시나리오를 만들기 위한 DB 쓰기는 하지 않았다. 추가로 확인된 API 오류는 없다.

실행:

```powershell
./.venv/Scripts/python.exe -m unittest discover -s tests -p 'test_*.py'
./.venv/Scripts/python.exe tests/inspect_comm_item_request_status_db.py
./.venv/Scripts/python.exe tests/verify_comm_item_request_status_db.py
```
