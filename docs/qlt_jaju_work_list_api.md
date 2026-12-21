# 품질관리 > 자주검사(1706) 조회 API 구현·검증 보고

작성일: 2026-10-23. KSTD, 테스트 채널 `C250915-SY`에서 실제 읽기 검증을 수행했다.

후속 변경 안내: 이 문서는 최초 조회 작업 당시의 정의와 관측을 보존한다. 이후 사용자가 `SP_QLT_JAJU_INSERT`를 검사항목 기준으로 변경하여 도면 없는 등록 제약을 해소했다. 현재 등록·수정 API의 실제 롤백 검증, 남은 제약 및 최신 테스트 결과는 [등록·수정 API 검증 보고](qlt_jaju_write_api.md)를 참고한다.

## 구현 결과와 실제 경로

| 구분 | Method / FastAPI 등록 URL | SQL 프로시저 | 결과 |
|---|---|---|---|
| 상단 생산실적·재공품 목록 | `GET /qlt/jaju/work/list` | `dbo.SP_QLT_JAJU_WORK_LIST` | 신규 구현 |
| 하단 검사항목·기존 측정결과 | `GET /qlt/jaju-dtl` | `dbo.SP_QLT_JAJU_DTL` | 기존 API 재사용, 응답 보완 |
| 기존 이력 | `GET /qlt/jaju-his` | `dbo.SP_QLT_JAJU_HIS` | 변경 없음 |

실제 `app.openapi()`에서 상단 GET 및 인증 요구, 필수 날짜 2개와 선택 필터 2개를 확인했다. 태그는 기존과 같은 `QLT - 자주검사`이다. 기존 자주검사 라우터와 동일하게 `app/main.py`에서 prefix 없이 등록했다. 따라서 **이 API의 FastAPI 등록 URL에는 `/inaud`가 없다.** 일부 영업 반품 API의 별도 `/inaud` 등록 방식은 적용하지 않았다. 배포 프록시에서 외부 경로를 추가하는 경우 실제 프록시 설정을 별도로 따른다.

상단·하단 모두 기존 `get_current_user` 인증을 사용한다. `Authorization: Bearer <access_token>`을 전달하고 `current_user["chnlCd"]`의 채널로 조회한다. 요청에 채널·사용자 ID를 정의하지 않으며 추가 query로 전달해도 로그인 채널을 덮어쓰지 않는다.

참고한 기존 모듈은 `qlt_jaju_his`, `qlt_jaju_dtl`, `qlt_out_insp_list`, `sal_rtn_status_list`의 Schema / Service / Router이다. 기존 명시적 SQL → JSON 매핑과 공통 예외 처리기를 사용했다. SQL 상태 계산·LIKE 검색을 API에서 다시 구현하지 않았다.

## 생성·수정 파일

신규 구현:

- `app/schemas/qlt/qlt_jaju_work_list_schema.py`
- `app/services/qlt/qlt_jaju_work_list_service.py`
- `app/routers/qlt/qlt_jaju_work_list_router.py`

기존 구현 수정:

- `app/main.py`: 신규 라우터 import와 include_router 각 1개 추가.
- `app/schemas/qlt/qlt_jaju_dtl_schema.py`: nullable `inspHisFlg` 추가.
- `app/services/qlt/qlt_jaju_dtl_service.py`: `INSP_HIS_FLG` 매핑 추가. SQL 반환 메타데이터에서 `varbinary(max)`로 확인된 `INSP_ITM_IMG`, `ITM_PLSTE_FILE`, `ITM_STD_FILE`은 바이너리일 때 Base64 문자열로 직렬화한다. 기존 품목 조회의 Base64 방식을 따르며 null과 이미 문자열인 값은 유지한다. 임의 바이너리를 UTF-8 문자열로 해석할 때 발생하는 검증 오류를 방지한다.

검증·보고 파일:

- `tests/test_qlt_jaju_api.py`: 실제 DB 대신 FakeDb를 사용하는 자동 테스트 13개.
- `tests/inspect_qlt_jaju_db.py`: 명시적 실행용 DB 정의·메타데이터 읽기.
- `tests/verify_qlt_jaju_read.py`: 명시적 실행용 실제 KSTD 조회 비교.
- `docs/qlt_jaju_db.json`: 프로시저 정의·파라미터·조회 반환 메타데이터와 실적 테이블 컬럼.
- `docs/qlt_jaju_read_verification.json`: 실제 요청, 응답, SQL/API 건수와 모든 컬럼 비교 결과.
- `docs/qlt_jaju_work_list_api.md`: 이 문서.

기존 등록·수정·삭제 및 이력 API 파일, SQL 프로시저·테이블·트리거는 수정하지 않았다. 실제 DB 쓰기 테스트는 수행하지 않았다.

## 상단 요청·응답 계약

| API query | 타입 | 필수 | SQL 파라미터 |
|---|---|---|---|
| `fmDt` | date, YYYY-MM-DD | 예 | `@FM_DT` |
| `toDt` | date, YYYY-MM-DD | 예 | `@TO_DT` |
| `barcdVal` | string, 최대 50자 | 아니요 | `@PROD_ORD_NO` |
| `routCd` | string, 최대 50자 | 아니요 | `@ROUT_CD` |
| 로그인 사용자 | 요청 파라미터 아님 | 자동 | `@CHNL_CD` |

작업시작일자 `MAKE_DT` 기준으로 시작일·종료일을 모두 포함한다. 날짜 누락·형식 오류·역전 범위·종료일 `9999-12-31`은 422이다. 선택 필터 생략은 SQL NULL로 전달한다. 공백 정리와 `LIKE '%' + @PROD_ORD_NO + '%'` 검색은 기존 프로시저가 수행한다. `%`, `_` 등 SQL LIKE 패턴도 프로시저의 기존 의미를 따른다.

```http
GET /qlt/jaju/work/list?fmDt=2025-01-01&toDt=2026-12-31&routCd=650
Authorization: Bearer <access_token>
```

응답은 기존 자주검사와 동일한 `{"rtnCd":"OK","rtnMsg":"조회되었습니다.","data":[...]}`이다. 결과가 없으면 200과 **`data: []`**를 반환한다. 응답 전체를 배열로 바꾸지 않았다.

반환 34개 컬럼을 모두 매핑했다. `rn`, `prodOrdSeq`, 단계별 건수는 JSON 정수, SQL numeric인 `routSeq`는 Decimal 문자열이다. `itmQty`는 프로시저가 이미 SQL FLOAT로 변환하므로 JSON number로 반환하며, API에서 정밀한 Decimal 원본을 복원했다고 주장하지 않는다. 작업일시는 SQL `YYYY-MM-DD HH:mm:ss` 문자열과 null을 유지한다.

## 하단 연동과 식별정보

```http
GET /qlt/jaju-dtl?itmCd=650-test1111&inspSelfClssCd=A&inspSelfDt=2026-05-28&inspTpCd=S
Authorization: Bearer <access_token>
```

| API query / 인증 | SQL 파라미터 | 의미 |
|---|---|---|
| 로그인 `chnlCd` | `@CHNL_CD` | 자동 적용 |
| `itmCd` | `@ITM_CD` | **상단 `routItmCd`** 전달 |
| `inspSelfClssCd` | `@INSP_SELF_CLSS_CD` | A 초물 / B 중물 / C 종물 / Z 완료 |
| `inspSelfDt` | `@INSP_SELF_DT` | 검사일자 YYYY-MM-DD |
| `inspTpCd` | `@INSP_TP_CD` | S 정성적 / N 정량적 |

기존 라우터와 5개 파라미터 전달은 수정하지 않았다. 하단의 요청 query 4개는 모두 필수이고 `inspSelfDt`는 date 검증을 받는다. 기존대로 검사구분·유형의 유효성은 SQL이 확인하며 잘못된 값은 공통 DB 업무 예외 처리에 따라 400으로 반환한다.

상단 `itmCd=test1111`와 `routItmCd=650-test1111`을 혼동하지 않는다. 하단은 `itmCd=650-test1111`로 요청한다. 하단 응답 38개 컬럼을 모두 매핑했다. 도면·실적이 없어도 검사항목이 출력되고 `inspSeq`, `custItmCd`는 검사항목 관리 기준이다.

`inspHisFlg=N`이면 실적이 없다는 뜻이며 `inspSelfVal="0.0000"`과 `cfmFlg="N"`은 SQL 기본값일 수 있다. `inspHisFlg=Y`는 실적 행 존재를 의미한다. 등록 프로시저가 만든 기본 실적도 Y일 수 있으므로 검사 완료·합격을 뜻하지 않는다. 정량 측정값·기준값·순번은 기존 Decimal 문자열 형식을 유지한다. `inspSelfDt`는 미실시 시 null이다.

저장 시 재공품코드는 상단 선택 행의 `routItmCd`를 사용하되 **고객품목코드와 검사항목순번은 각 하단 응답 행의 `custItmCd`, `inspSeq`를 그대로 사용**해야 한다. 공백 고객품목과 값이 있는 고객품목을 하나의 키로 합치면 안 된다. API는 두 종류를 구분하여 반환·전달한다. 하단 미실시 행의 null `inspSelfDt` 대신 사용자가 선택한 검사일자를 저장 요청에 사용해야 한다. 기존 등록 요청은 `gbn`, `inspDt`, 기존 수정 요청은 `gbn`, `inspDt`(수정 대상 날짜), `inspSelfDt`(변경 후 날짜)를 사용한다. 조회 파라미터명과 쓰기 파라미터명은 서로 다르다.

공통 오류는 토큰 없음 401/403, 입력 검증 422, SQL 업무 예외 400, 시스템 오류 500 `{"detail":"요청 처리 중 오류가 발생했습니다."}`이다. 신규 상단은 로그인 채널 누락도 401로 차단한다. 조회 서비스에는 commit이나 쓰기 처리를 추가하지 않았다.

## 실제 KSTD 읽기 검증

인증 의존성만 테스트 사용자로 대체하고 나머지는 실제 KSTD에 연결했다. 각 API 응답을 같은 파라미터의 SQL 직접 조회와 비교했으며 상단 34개·하단 38개 필드의 값이 모두 일치했다. 실제 인증을 적용하여 두 조회 API의 토큰 누락 401도 별도로 확인했다.

| 조건 | SQL / API 건수 | HTTP |
|---|---|---|
| 상단 2025-01-01~2026-12-31 전체 | 33 / 33 | 200 |
| 같은 기간 공정 650 | 9 / 9 | 200 |
| `barcdVal=test` | 0 / 0 | 200 |
| `barcdVal=261007-003000` 부분 문자열 | 1 / 1 | 200 |
| 없는 바코드 `__NO_JAJU_MATCH__` | 0 / 0 | 200 |
| 500-ITEM001, A/S, 2026-10-23 | 1 / 1 | 200 |
| 500-ITEM001, A/N, 2026-10-23 | 1 / 1 | 200 |
| 650-test1111, A/S, 2026-05-28 | 3 / 3 | 200 |
| 650-test1111, A/N, 2026-10-23 | 1 / 1 | 200 |
| 650-test1111, B·C·Z 각각 / S, 2026-05-28 | 각각 3 / 3 | 200 |
| 650-test1111, B·C·Z 각각 / N, 2026-05-28 | 각각 1 / 1 | 200 |
| 상단·하단 각각 인증 없음 | 해당 없음 | 각각 401 |

요청서의 전체 32건과 현재 관측 33건은 다르다. 이번 검증 시점의 SQL 직접 조회와 API는 모두 33건이며 과거 조회와의 데이터 변화 원인은 별도로 단정하지 않는다. 32건을 만족하도록 조회 결과를 가공하지 않았다. 공정 650은 요청서와 동일한 9건이다. 현재 작업지시번호에는 `test` 검색 결과가 없어, 실제 번호의 가운데 부분 문자열을 사용한 1건 검색도 검증했다.

`500-ITEM001`의 도면은 실제 0건이며, 정성·정량 항목이 각각 1건 출력됐다. `650-test1111`의 A/S 조회는 고객품목 `test1111`의 순번 2 실적에서 `inspHisFlg=Y`, `okFlg=Y`, `cfmFlg=N`을 반환했고 나머지 미실시 항목은 N이었다. B/N 조회에서는 기존 실적의 `inspSelfVal="0.0000"`, `inspHisFlg=Y`를 확인했다. 실제 첨부파일이 null인 표본 외에 비 UTF-8 바이너리 첨부파일은 모의 테스트로 Base64 반환을 검증했다.

검증 전후 `SP_QLT_JAJU_WORK_LIST`, `SP_QLT_JAJU_DTL`, `SP_QLT_JAJU_HIS`, `SP_QLT_JAJU_INSERT`, `SP_QLT_JAJU_UPDATE`, `SP_QLT_JAJU_INSP_DELETE` 정의가 동일했다.

## 기존 저장 기능 영향과 수정 필요사항

기존 쓰기 API 구현은 변경하지 않았다. Mock DB 회귀 테스트에서 등록·수정·검사항목 등록·수정·삭제 5개 경로 각각 공백 고객품목과 `test1111`을 별도로 전달하는 것을 확인했다. 측정값 Decimal, 검사항목순번, 검사구분, 검사일자, 로그인 채널 전달도 확인했다. 실제 DB에서 저장 성공·삭제 성공을 검증한 것은 아니다. 현재 자주검사 실적 자체의 DELETE 경로는 없으며 `/qlt/jaju-insp-del`은 **검사항목 관리 데이터 삭제**이다.

읽기 구조가 넓어진 항목을 저장하는 데에는 기존 SQL 제약이 남아 있다.

| 검토 항목 | 실제 정의·데이터에서 확인한 내용 | 필요한 후속 변경 검토 |
|---|---|---|
| 도면 없는 항목 등록 | `SP_QLT_JAJU_INSERT`는 도면 T1과 항목 T2의 필수 조인으로 INSERT한다. 500-ITEM001의 검사항목 2개는 도면 0개이므로 조회되더라도 현재 INSERT의 대상 SELECT에 포함되지 않는다. | 항목 관리 기준으로 등록하고 도면을 선택 연결하도록 등록 프로시저 수정 검토 |
| 공백 고객품목 등록 | API는 공백과 값을 구분한다. 650-test1111의 공백 고객품목 항목 1개는 일치 도면 0개, 고객품목 test1111의 항목 3개는 도면 1개다. 공백 항목은 현재 등록 SELECT에서 제외된다. | 하단 행의 고객품목 기준으로 도면 없이도 실적 생성할 수 있도록 검토 |
| 실적 없는 행의 수정 | `SP_QLT_JAJU_UPDATE`는 UPDATE만 수행하며 대상이 없으면 NG, ROW_COUNT=0이다. 새로 조회된 미실시 항목을 수정 API만 호출해서는 생성되지 않는다. | 등록 후 수정 흐름과 미실적 생성 정책 확인 |
| 고객품목 NULL과 공백 | 하단 조회는 ISNULL 비교로 NULL/공백을 동등 처리하지만 등록·수정은 `=` 비교를 사용한다. 현재 항목 메타데이터는 고객품목 NOT NULL이며 표본 공백은 빈 문자열이다. 기존 실적에 NULL이 존재하면 조회·저장 조건 차이가 생길 수 있다. | NULL 정규화 여부를 실제 데이터와 함께 별도 검토 |
| 재공품코드 길이 | 상단·하단 조회 파라미터는 50자, 기존 등록·수정 API와 SQL은 25자 제한이다. | 긴 코드 운영 시 기존 저장 계약 변경 검토 |

위 사항은 API 변경으로 새로 만든 문제가 아니라 기존 저장 경로와 넓어진 조회 범위 사이의 제약이다. 요청대로 저장 코드·SQL은 변경하지 않았다. 향후 저장 수정 시에는 담당자 검토와 별도 DB 쓰기 테스트 승인이 필요하다.

## 생산실적과 검사실적 연결키 분석

실제 `TB_FPRF_SELF_INSP` 컬럼에 `PROC_LOT_NO`, `PROD_ORD_NO`, `PROD_ORD_SEQ`가 없고 기존 등록·수정 API/프로시저에도 전달 파라미터가 없다. 현재 키 조합은 채널·재공품·고객품목·검사항목순번·검사구분·검사일자이다. 따라서 **동일 재공품·고객품목을 같은 날 여러 번 생산하면 검사실적을 개별 생산실적별로 분리할 수 없다.** 프론트에서 `procLotNo`로 행을 구분해도 DB 저장 식별키가 생기지 않는다.

상단은 채널·재공품·BOM에서 선택한 고객품목·작업시작일자로 이력을 집계한다. 같은 조합의 여러 생산실적에 같은 이력이 표시될 가능성이 있다. 실제 조회에도 500-ITEM001의 2026-09-14 실적 `26I14-B-0008`, `26I14-B-0007`처럼 같은 날 재공품이 같은 복수 생산실적이 있었다. 이는 이력 공유 가능 조합의 존재를 확인한 것이며 해당 두 건에 실제 공유된 검사이력이 있다고 단정하지 않는다.

추가로 상단 고객품목은 BOM에서 TOP 1을 선택한다. 표본 650-test1111의 상단 고객품목은 **`-650-test1111`**, 하단 항목의 고객품목은 **`test1111` 또는 공백**이다. 2026-05-28 상단은 미진행이고 같은 날짜 하단에는 기존 검사실적 Y가 있다. 서로 다른 고객품목 연결 조건이므로 API가 SQL을 그대로 매핑해도 상단 진행상태와 하단 실적 존재가 다르게 보일 수 있다. 상단의 고객품목을 모든 하단 행 저장 요청에 복사하면 안 된다.

또한 상단에서 BOM 고객품목을 찾지 못하면 출력은 빈 문자열이지만 집계 조건은 원래 `B.CUST_ITM_CD`와의 `=` 비교이므로 NULL이면 공백 고객품목 실적과도 연결되지 않는다. 검사일자를 작업일자와 다르게 선택하면 상단 날짜 기준 집계에 포함되지 않는 제약도 있다.

개별 생산실적별 검사를 요구한다면 생산실적 키의 저장·조회·기존 데이터 이관 정책과 고객품목 매핑 기준을 함께 설계해야 한다. 이번에는 DB 키나 SQL 집계 조건을 변경하지 않았다.

## 자동 테스트와 재현

최종 자동 테스트 **195개 성공 / 실패 0개**: 신규 자주검사 테스트 13개와 기존 회귀 182개. 여러 필터·검사구분·유형·고객품목 조합은 각 테스트 내부 subcase로 검증했다. 로그의 DB 업무 오류·시스템 오류 메시지는 예외 응답을 확인하기 위해 주입한 모의 오류이며 테스트 실패가 아니다.

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

이 환경에서는 기존 검증 명령처럼 Anaconda의 설치된 httpx를 보조 경로로 사용한다. 독립 환경은 기존 requirements와 개발용 httpx가 필요하다.

실제 읽기 검증은 자동 테스트 검색 대상에서 제외했다. KSTD 접근이 가능한 환경에서 다음 스크립트를 명시적으로 실행한다. 메타데이터 스크립트를 재실행하면 비교 기준 스냅샷을 다시 작성한다.

```powershell
.\.venv\Scripts\python.exe tests/inspect_qlt_jaju_db.py
.\.venv\Scripts\python.exe tests/verify_qlt_jaju_read.py
```

실제 조회 검증 스크립트는 SELECT 메타데이터 조회와 지정된 두 조회 프로시저만 실행한다. 쓰기 프로시저 호출이나 commit은 없다. JSON 기록에서 512자를 넘는 긴 문자열은 길이·SHA256으로 축약하지만 SQL/API 비교 자체는 축약 전 전체 값으로 수행한다. 고정 관측 건수 33/9를 일반 자동 테스트에서 강제하지 않는다.

## 실제 응답 예시

아래는 실제 읽기 검증 응답 중 각 1개 행을 발췌한 것이며 전체 조회 건수는 위 표와 같다.

`work_all`: `{"fmDt": "2025-01-01", "toDt": "2026-12-31"}`

```json
{
  "rtnCd": "OK",
  "rtnMsg": "조회되었습니다.",
  "data": [
    {
      "rn": 1,
      "chnlCd": "C250915-SY",
      "prodOrdNo": "S261007-0030001",
      "prodOrdSeq": 2,
      "procLotNo": "26J23-B-0002",
      "routItmCd": "110-PRD-PRS-006",
      "routCd": "110",
      "routNm": "절단",
      "routSeq": "1",
      "itmCd": "PRD-PRS-006",
      "itmNm": "베이스 플레이트 소형",
      "itmSzNm": "1.6T × 150 × 200",
      "custItmCd": "",
      "makeDt": "2026-10-23 14:36:00",
      "makeEndDt": "2026-10-23 14:36:00",
      "makeUsrId": "PRS001",
      "makeUsrNm": "김민수",
      "locCd": "300",
      "locNm": "작업장 3",
      "itmQty": 999.0,
      "eqNo": "CUT-02",
      "eqNm": "CNC 절단기 2호기",
      "clzFlg": "N",
      "inspStsA": "",
      "inspStsB": "",
      "inspStsC": "",
      "inspStsZ": "",
      "inspStsNm": "미진행",
      "nextGbn": "A",
      "nextGbnNm": "초물",
      "aKnt": 0,
      "bKnt": 0,
      "cKnt": 0,
      "zKnt": 0
    }
  ]
}
```

`detail_500_N`: `{"itmCd": "500-ITEM001", "inspSelfClssCd": "A", "inspSelfDt": "2026-10-23", "inspTpCd": "N"}`

```json
{
  "rtnCd": "OK",
  "rtnMsg": "조회되었습니다.",
  "data": [
    {
      "itmCd": "500-ITEM001",
      "itmNm": "샤워기",
      "itmGrpNm": "",
      "itmSzNm": "",
      "inspItmImg": null,
      "inspN1stClssNm": "두께",
      "inspN2ndClssNm": "",
      "inspN3rdClssNm": "",
      "inspN4thClssNm": null,
      "inspTpCd": "N",
      "inspTpNm": "정량적",
      "inspNoSgnCd": null,
      "inspChrTrueVal": "",
      "inspNoTolVal": "1.2000",
      "inspMaxVal": "0.20",
      "inspMinVal": "0.20",
      "inspSelfVal": "0.0000",
      "inspSelfVal2": "0.0000",
      "inspSelfVal3": "0.0000",
      "inspSelfVal4": "0.0000",
      "inspSelfVal5": "0.0000",
      "okFlg": "",
      "okFlg2": "",
      "okFlg3": "",
      "okFlg4": "",
      "okFlg5": "",
      "cfmFlg": "N",
      "cfmFlg2": "N",
      "cfmFlg3": "N",
      "cfmFlg4": "N",
      "cfmFlg5": "N",
      "inspSeq": "2",
      "custItmCd": "",
      "inspOrdSeq": 1,
      "itmPlsteFile": null,
      "itmStdFile": null,
      "inspSelfDt": null,
      "inspHisFlg": "N"
    }
  ]
}
```

`detail_650_S`: `{"itmCd": "650-test1111", "inspSelfClssCd": "A", "inspSelfDt": "2026-05-28", "inspTpCd": "S"}`

```json
{
  "rtnCd": "OK",
  "rtnMsg": "조회되었습니다.",
  "data": [
    {
      "itmCd": "650-test1111",
      "itmNm": "테스트0527",
      "itmGrpNm": "테스트대그룹0528",
      "itmSzNm": "",
      "inspItmImg": null,
      "inspN1stClssNm": "외관",
      "inspN2ndClssNm": "스크래치 없음",
      "inspN3rdClssNm": "이물 없음",
      "inspN4thClssNm": null,
      "inspTpCd": "S",
      "inspTpNm": "정성적",
      "inspNoSgnCd": null,
      "inspChrTrueVal": "OK",
      "inspNoTolVal": "2.0000",
      "inspMaxVal": null,
      "inspMinVal": null,
      "inspSelfVal": "0.0000",
      "inspSelfVal2": "0.0000",
      "inspSelfVal3": "0.0000",
      "inspSelfVal4": "0.0000",
      "inspSelfVal5": "0.0000",
      "okFlg": "Y",
      "okFlg2": "Y",
      "okFlg3": "Y",
      "okFlg4": "N",
      "okFlg5": "N",
      "cfmFlg": "N",
      "cfmFlg2": "N",
      "cfmFlg3": "N",
      "cfmFlg4": "N",
      "cfmFlg5": "N",
      "inspSeq": "2",
      "custItmCd": "test1111",
      "inspOrdSeq": 1,
      "itmPlsteFile": null,
      "itmStdFile": null,
      "inspSelfDt": "2026-05-28 00:00:00",
      "inspHisFlg": "Y"
    }
  ]
}
```
