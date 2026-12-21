# 자주검사(1706) 등록·수정 API 연동 검증

작성일: 2026-10-23. DB KSTD, 테스트 채널 `C250915-SY`.

## 결과

**기존 등록·수정 API를 수정 없이 재사용할 수 있다.** 변경된 INSERT 프로시저는 이름을 지정한 기존 SQL 인자와 호환된다. 도면 없는 `500-ITEM001`의 공백 고객품목 검사항목 2개를 실제 API로 등록하고, 정성·정량 값을 수정한 뒤 외부 트랜잭션 전체를 롤백했다. 별도 DB 연결로 최종 잔여 데이터 0건을 확인했다.

운영 Schema / Service / Router, DB 프로시저·테이블은 이번 작업에서 변경하지 않았다. 실제 쓰기는 이 문서에 기록한 동일 세션 롤백 테스트 안에서만 수행했다. 부분 수정 시 생략값이 초기화되는 기존 UPDATE 동작은 유지하며, 호출 측에서 전체 값을 전달해야 한다.

## 기존 URL과 파일

| 구분 | 실제 FastAPI / Swagger URL | Schema | Service | Router |
|---|---|---|---|---|
| 등록 | `POST /qlt/jaju` | `app/schemas/qlt/qlt_jaju_ins_schema.py` | `app/services/qlt/qlt_jaju_ins_service.py` | `app/routers/qlt/qlt_jaju_ins_router.py` |
| 수정 | `PUT /qlt/jaju` | `app/schemas/qlt/qlt_jaju_upd_schema.py` | `app/services/qlt/qlt_jaju_upd_service.py` | `app/routers/qlt/qlt_jaju_upd_router.py` |

`app.openapi()`에서 기존 POST/PUT 경로, 요청·응답 스키마, 인증 요구를 확인했다. `/inaud`는 추가하지 않았다. 로그인 토큰은 `Authorization: Bearer <access_token>`으로 전달한다. 채널과 등록·수정 사용자는 기존 `get_current_user` 결과에서 추출한다. 요청 body의 채널·사용자 추가 필드는 로그인 정보를 덮어쓰지 않는다.

기존 라우터는 채널 키 `chnlCd` / `CHNL_CD` / `chnl_cd`, 사용자 키 `usrId` / `USR_ID` / `usr_id` / `sub`를 지원한다. 사용자 키가 없을 때 기존 `sy` fallback도 그대로 있다. 이 작업에서 인증 계약을 변경하지 않았다.

작업 전에 기존 자주검사 등록·수정 6개 모듈과 유사 쓰기 모듈 `qlt_jaju_insp_ins`, `qlt_jaju_insp_upd`, `sal_rtn_ins`, 기존 FakeDb 테스트 패턴을 확인했다.

## 생성·수정한 파일

| 파일 | 작업과 이유 |
|---|---|
| `tests/test_qlt_jaju_write_api.py` | 신규 Mock DB 테스트 11개. 전체 인자 매핑·5회 측정/플래그·NG·인증·입력 검증·생략값 초기화 계약 검증 |
| `tests/inspect_qlt_jaju_write_db.py` | 읽기 전용 사전 점검. 현재 정의·파라미터·트리거·대상 잔여 데이터 기록 |
| `tests/verify_qlt_jaju_write_rollback.py` | 명시적 실행용 실제 API 롤백 검증. 일반 자동 검색에서 제외 |
| `docs/qlt_jaju_write_db.json` | 현재 DB 정의 및 읽기 사전 점검 결과. 이전 조회 작업의 스냅샷과 분리 |
| `docs/qlt_jaju_write_rollback_verification.json` | 실제 API 요청·응답, 저장 행, 동일 세션·트랜잭션 상태, 롤백 후 0건 증거 |
| `docs/qlt_jaju_write_api.md` | 이 보고서와 연동 예시 |
| `docs/qlt_jaju_work_list_api.md` | 이전 보고서 상단에 후속 SQL 변경·검증 보고서 안내 추가. 당시 결과는 보존 |

## 요청 JSON 예시

등록은 검사항목 순번을 개별 전달하지 않는다. SQL이 재공품·고객품목 조건의 관리 항목을 찾아 실적을 생성한다. `itmCd`에는 상단 품번이 아닌 **재공품코드 `routItmCd`**를 전달한다.

### 등록 — POST /qlt/jaju

```json
{
  "itmCd": "500-ITEM001",
  "custItmCd": "",
  "gbn": "A",
  "inspDt": "2026-10-23"
}
```

실제 응답:

```json
{"rtnCd":"OK","rtnMsg":"저장되었습니다.","rowCount":2}
```

`500-ITEM001`의 순번 1은 정성적 SAMSUNG, 순번 2는 정량적 두께이며 도면은 0건이었다. 등록 직후 정성 측정값은 DB NULL, 정량 측정값은 0으로 초기화되었다.

### 정성적 수정 — PUT /qlt/jaju

```json
{
  "itmCd": "500-ITEM001",
  "custItmCd": "",
  "inspSeq": "1",
  "gbn": "A",
  "inspDt": "2026-10-23",
  "inspSelfDt": "2026-10-23",
  "inspSelfVal": null,
  "inspSelfVal2": null,
  "inspSelfVal3": null,
  "inspSelfVal4": null,
  "inspSelfVal5": null,
  "okFlg": "Y",
  "okFlg2": "Y",
  "okFlg3": "N",
  "okFlg4": "Y",
  "okFlg5": "N",
  "cfmFlg": "Y",
  "cfmFlg2": "Y",
  "cfmFlg3": "N",
  "cfmFlg4": "Y",
  "cfmFlg5": "N"
}
```

### 정량적 수정 — PUT /qlt/jaju

```json
{
  "itmCd": "500-ITEM001",
  "custItmCd": "",
  "inspSeq": "2",
  "gbn": "A",
  "inspDt": "2026-10-23",
  "inspSelfDt": "2026-10-23",
  "inspSelfVal": "1.2000",
  "inspSelfVal2": "1.2500",
  "inspSelfVal3": "1.1800",
  "inspSelfVal4": "1.2100",
  "inspSelfVal5": "1.2200",
  "okFlg": "",
  "okFlg2": "",
  "okFlg3": "",
  "okFlg4": "",
  "okFlg5": "",
  "cfmFlg": "Y",
  "cfmFlg2": "Y",
  "cfmFlg3": "Y",
  "cfmFlg4": "Y",
  "cfmFlg5": "Y"
}
```

두 수정 요청의 실제 응답:

```json
{"rtnCd":"OK","rtnMsg":"수정되었습니다.","rowCount":1}
```

위 예시는 5개 측정값·정성값·판정값을 모두 명시한다. 정성적 항목의 수치 null과 정량적 항목의 정성값 빈 문자열은 의도적인 입력이다. 다른 값이 이미 저장된 행을 수정할 때는 초기화할 의도가 없는 값까지 이 예시 기본값으로 덮지 말고 기존 값을 함께 전달해야 한다.

## SQL 인자 매핑 검증

등록은 SQL 인자 이름으로 호출하므로 새 프로시저 헤더에서 `@CUST_ITM_CD` 순서가 앞쪽으로 바뀌어도 영향이 없다. Mock 테스트에서 이름·바인딩·값 전체를 대조했다.

| 등록 API / 로그인 값 | SQL 파라미터 |
|---|---|
| 로그인 채널 | `@CHNL_CD` |
| `itmCd` | `@ITM_CD` |
| `custItmCd` | `@CUST_ITM_CD` |
| `gbn` | `@GBN` |
| `inspDt` | `@INSP_DT` |
| 로그인 사용자 | `@CRE_USR_ID`, `@UPD_USR_ID` |

| 수정 API / 로그인 값 | SQL 파라미터 |
|---|---|
| `itmCd` / `inspSeq` / `gbn` | `@ITM_CD` / `@INSP_SEQ` / `@GBN` |
| `inspDt` | `@INSP_DT` — 수정 대상을 찾는 기존 날짜 |
| `inspSelfDt` | `@INSP_SELF_DT` — 저장할 변경 후 날짜 |
| `inspSelfVal`, `inspSelfVal2`~`inspSelfVal5` | `@INSP_SELF_VAL`, `@INSP_SELF_VAL_2`~`@INSP_SELF_VAL_5` |
| `okFlg`, `okFlg2`~`okFlg5` | `@OK_FLG`, `@OK_FLG_2`~`@OK_FLG_5` |
| `cfmFlg`, `cfmFlg2`~`cfmFlg5` | `@CFM_FLG`, `@CFM_FLG_2`~`@CFM_FLG_5` |
| 로그인 채널 / 사용자 | `@CHNL_CD` / `@UPD_USR_ID` |
| `custItmCd` | `@CUST_ITM_CD` |

등록 7개·수정 23개 SQL 인자가 모두 매핑됐다. 날짜는 YYYY-MM-DD, 수치와 순번은 Decimal로 전달되며 float 변환은 없다. A/B/C/Z 구분과 공백/값 있는 고객품목 각각을 Mock으로 확인했다. 등록 ALL도 기존대로 전달된다.

응답의 `RTN_CD`, `RTN_MSG`, `ROW_COUNT`는 `rtnCd`, `rtnMsg`, `rowCount`로 매핑된다. 중복 등록·대상 없는 수정의 NG는 기존대로 **HTTP 200 + rtnCd=NG + rowCount=0**이다. 프론트는 HTTP 성공만으로 저장 성공을 판단하지 않아야 한다. 토큰 없음·채널 없음은 401/403 또는 401, 필수값 누락·잘못된 날짜·수치·길이는 422로 차단된다. 기존 gbn은 enum이 아닌 길이 제한 문자열이므로 A/B/C/Z 의미 검증을 API가 새로 추가하지 않았다.

## 부분 수정 시 초기화 위험

현재 요청 모델의 측정값·플래그는 선택 필드이고 기본값은 None이다. 서비스는 `exclude_unset` 등을 사용하지 않고 **수정 SQL 인자 23개를 항상 전달**한다. 따라서 body에서 생략된 값도 SQL NULL로 전달된다. 이는 기존 값 보존을 의미하지 않는다.

실제 API로 모든 값을 저장한 뒤 `inspSelfVal`만 전달하여 같은 테스트 행을 수정한 결과:

| 값 | 실제 결과 |
|---|---|
| 전달한 `inspSelfVal` | 1.3000 |
| 생략한 `inspSelfVal2`~`inspSelfVal5` | DB NULL |
| 생략한 `okFlg`~`okFlg5` | 빈 문자열 |
| 생략한 `cfmFlg`~`cfmFlg5` | N |

이번에는 호환성을 유지하여 모델·서비스·SQL을 변경하지 않았다. 현재 연동은 각 하단 행의 전체 측정값·정성값·판정값 15개를 포함하는 PUT 요청을 사용해야 한다. 실제 프론트 소스는 이 저장소에서 검증하지 않았으므로 프론트가 이를 항상 전달한다고 단정할 수 없다.

후속 대안은 호출 측 전체 값 전송을 보장하거나, 별도 부분 수정 계약을 설계하는 것이다. 서버에서 미전달 필드를 보존하도록 바꾸려면 생략과 명시적 null을 구분하고 동일 트랜잭션에서 기존 값·동시 수정 충돌을 처리해야 한다. 프로시저가 부분 수정 의미를 지원하게 변경하는 방법도 별도 검토 대상이다.

## 실제 KSTD 검증 방식과 결과

일반 서버에 HTTP를 보내고 별도 연결에서 ROLLBACK하는 방식은 사용하지 않았다. FastAPI `TestClient`로 실제 등록·수정 경로와 Schema / Service / SQL을 실행하되 인증 의존성만 테스트 로그인으로, `get_db`는 하나의 기존 연결에 바인딩한 SQLAlchemy Session으로 대체했다. 따라서 실제 토큰 로그인부터 네트워크 배포 서버까지의 검증은 아니다.

사전 확인에서 현재 프로시저 본문과 파라미터를 읽고 `TB_FPRF_SELF_INSP`의 활성 트리거가 없는 것을 확인했다. INSERT는 자체 BEGIN/COMMIT이 한 쌍인 SQL Server 중첩 트랜잭션이며 외부 트랜잭션이 있으면 최종 확정하지 않는다. UPDATE는 별도의 COMMIT이 없다.

외부 트랜잭션에 `Session(bind=connection, join_transaction_mode="rollback_only")`를 연결하여 서비스의 `db.commit()`이 외부 연결의 commit으로 전파되지 않게 했다. 연결 commit 이벤트에도 거부 가드를 설치했다. 쓰기 전에 Session.commit만 실행하여 외부 트랜잭션이 유지되는 것을 확인했다. 모든 프로시저 호출과 검증 SELECT가 같은 연결을 사용했다.

실측 상태는 **SPID=133, @@TRANCOUNT=2, XACT_STATE()=1**이었고 9회 프로시저 호출 전과 각 쓰기 API 호출 후 상태가 유지됐다. SQLAlchemy/DBAPI 트랜잭션에 명시적 BEGIN을 추가하여 카운트가 2였으며 종료 시 DBAPI 전체 rollback으로 모두 취소했다. 대상 날짜 2026-10-23~24의 기존 데이터가 0건일 때만 실행하도록 했다. 실제 쓰기와 읽기 총 9개 검증 사례는 다음과 같다.

| 실제 API 검증 | 결과 |
|---|---|
| 등록 전 수정 대상 없음 | 200, NG, 0건 |
| 도면 없는 500-ITEM001, 공백 고객품목, A 등록 | 200, OK, 2건 |
| 같은 요청 중복 등록 | 200, NG, 0건 |
| 순번 1 정성적 수정, 플래그 1~5 | 200, OK, 1건. DB 값 모두 일치 |
| 순번 2 정량적 수정, 측정값·판정 1~5 | 200, OK, 1건. DB 값 모두 일치 |
| 기존 하단 S 조회 | 200, 1행, inspHisFlg=Y, 저장한 정성·판정값 반환 |
| 기존 하단 N 조회 | 200, 1행, inspHisFlg=Y, 저장한 측정·판정값 반환 |
| 일부 값만 수정 | 200, OK, 1건. 생략된 값 초기화 확인 |
| 기존 날짜 2026-10-23 → 변경 후 날짜 2026-10-24 | 200, OK, 1건. 저장일자 변경 확인 |

검증 종료 후 외부 ROLLBACK을 실행했고, 별도 연결에서 대상 잔여 데이터가 **0건 → 0건**임을 확인했다. 보상 DELETE를 사용하지 않았다. 검증 전후 등록·수정·상단·하단 프로시저 정의가 동일했다. 사용자 제공 SSMS INSERT OK/2·정성 UPDATE OK/1·정량 UPDATE OK/1 결과와 별도로 이번 API 경로에서도 같은 결과를 재현했다.

## 추가 제약과 수정 필요 여부

| 항목 | 실제 영향과 판단 |
|---|---|
| 등록 SQL ITM_CD 50자 / 수정 SQL 25자 | 기존 API 모델은 등록·수정 모두 25자 제한이다. 현재 500-ITEM001 연동에는 문제가 없다. 26~50자 재공품코드를 API 등록하려면 현재 422이며 등록 API만 늘려도 수정 SQL과 불일치가 남는다. 이번에는 계약을 유지했고 긴 코드가 필요하면 등록·수정·테이블을 함께 검토해야 한다. |
| 등록 GBN 10자 / 기존 API 20자 | A/B/C/Z/ALL은 모두 정상이다. 11~20자 임의 문자열의 SQL 절삭·NG 가능성이 있다. 이번에는 기존 계약을 유지했으며 검사구분 입력 검증 정책은 별도 검토 대상이다. |
| CUST_ITM_CD NULL / 빈 문자열 | 현재 INSERT는 ISNULL 비교·저장 정규화로 NULL과 공백을 동일 처리한다. API는 필수 문자열이므로 null은 422, 빈 문자열은 허용한다. UPDATE는 여전히 `CUST_ITM_CD = @CUST_ITM_CD`여서 기존 실적에 NULL이 있으면 빈 문자열 요청으로 수정되지 않을 수 있다. 이번에 등록한 빈 문자열 행은 수정 성공했다. 기존 NULL 데이터의 존재와 정리 정책은 별도 확인 대상이다. |
| 미등록 항목 수정 | UPDATE만 호출하면 NG/0이다. 이번 실제 API에서 확인했다. 미실시 항목은 등록 성공 후 수정해야 한다. 중복 등록 NG가 기존 실적 존재인지 관리 항목 없음인지는 메시지·조회 결과를 함께 판단한다. |
| 상단·하단 고객품목 불일치 | 상단은 BOM의 TOP 1 고객품목, 하단은 각 검사항목의 고객품목이다. 기존 표본의 상단 -650-test1111과 하단 test1111/공백은 서로 다르다. 저장 요청은 각 하단 행의 custItmCd를 사용해야 한다. 상단 진행상태 집계 연결은 INSERT 변경으로 해결되지 않으며 별도 SQL 기준 검토가 필요하다. |
| PROC_LOT_NO 부재 | 실적 테이블과 등록·수정 인자에 생산실적 직접 연결키가 없다. 동일 재공품·고객품목·검사일자는 생산 회차별로 분리할 수 없다. 필요 시 DB 키와 API·기존 데이터 이관을 함께 설계해야 한다. |

도면 없는 등록 불가라는 이전 보고서의 제약은 사용자가 변경한 현재 INSERT에서 해소되었다. 고객품목 공백 항목도 이번 실제 API 롤백 테스트에서 등록·수정에 성공했다. 나머지 제약을 이번 검증으로 해소했다고 처리하지 않는다.

## 자동 테스트와 재현

신규 Mock 테스트 **11개 성공 / 0개 실패**. 전체 자동 테스트는 **206개 성공 / 0개 실패**로 기존 195개(조회·기타 회귀 포함)가 모두 통과했다. 반복 클래스·고객품목 조합은 각 테스트 내부 subcase이며 별도 테스트 개수로 부풀리지 않았다. 실제 KSTD 롤백 검증 9개 사례는 자동 테스트 206개와 구분한다.

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

현재 환경에서는 기존처럼 설치된 Anaconda httpx 보조 경로를 사용한다. 정상 독립 환경은 기존 requirements와 개발용 httpx를 설치한다. 자동 테스트에는 실제 DB 쓰기가 없다. 실제 롤백 검증은 기본 실행 시 쓰기를 수행하지 않으며, 별도로 검토·허용된 롤백 테스트에서만 명시 옵션으로 실행한다.

```powershell
.\.venv\Scripts\python.exe tests/inspect_qlt_jaju_write_db.py
# 현재 프로시저 정의·트리거·대상 데이터 사전 검토 후, 허용된 롤백 테스트에서만 실행
.\.venv\Scripts\python.exe tests/verify_qlt_jaju_write_rollback.py --execute-rollback
```

사전 점검 스냅샷의 프로시저 정의가 바뀌거나 활성 트리거가 생기거나 기존 대상 데이터가 있으면 쓰기를 중단하도록 구성했다. DB 키나 프로시저를 임의 수정하는 처리는 없다.
