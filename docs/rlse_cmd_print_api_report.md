# 거래명세서 발행 API 개발 보고

작업일: 2026-10-20.

신규 파일: `app/schemas/sal/trd_stmt_print_schema.py`, `app/services/sal/trd_stmt_print_service.py`, `app/routers/sal/trd_stmt_print_router.py`, `tests/test_rlse_cmd_print_api.py`.
수정한 기존 파일: `app/main.py`의 Router import/include 추가.
기존 거래명세서 목록과 수금등록 모듈의 구조, JSON 처리, 인증 및 공통 DB 예외 처리 패턴을 참고했다.

## API 및 요청

**GET `/sal/rlse/cmd/print`**. Swagger Tag는 `SAL - 거래명세서 발행`, Summary는 `Get Sales Statement Issue Data`다. 거래처별 전체/영업지역 미선택/다중 선택 요청 예시 3개와 응답 예시를 등록했다.

다음은 쿼리 파라미터 구성 예시이며 Request Body가 아니다. `selectedRows` 배열은 JSON 문자열로 직렬화해 URL 인코딩하여 전달한다.

```json
{
  "fmDt": "2026-01-01",
  "toDt": "2026-12-31",
  "areaCd": "100",
  "coNo": "PRS-C001",
  "selectedRows": [{"rlseCmdNo": "DO261020", "rlseCmdSeq": 1}]
}
```

번호는 설명용이다. 실제 존재하는 번호를 사용해야 한다.

| 입력 | dbo.SP_SAL_RLSE_CMD_PRINT 인자 |
|---|---|
| 인증 사용자 chnlCd | @CHNL_CD |
| fmDt | @FM_DT |
| toDt | @TO_DT |
| areaCd | @AREA_CD |
| coNo | @CO_NO |
| selectedRows | @SELECT_JSON |

`get_current_user`, `get_db`를 유지했다. 채널은 로그인 사용자에게서만 가져오고 Query의 chnlCd는 사용하지 않는다. 인증 채널 누락/공백은 401이다.
거래처 누락/빈 문자열/공백은 422다. null/빈 문자열/공백은 `거래처를 선택해 주세요.`를 제공하며 누락은 기존 FastAPI 필수 필드 오류 형식이다.
날짜는 Pydantic date 검증 후 ISO 문자열로 전달하며 시작일이 종료일보다 크면 422다.
selectedRows 누락/null은 SQL NULL이다. 선택행은 model_dump(mode="json")과 json.dumps(ensure_ascii=False)로 정확한 camelCase JSON 배열로 만든다. 빈 배열, 중복 키, 공백 번호, 순번 누락/비정수는 422다. 값은 전부 SQLAlchemy text의 명명 바인딩으로 전달한다.

선택행의 존재/거래처/기간 검증은 기존 프로시저에 위임하며 추가 DB 조회는 없다. 공통 DB 예외 처리기로 요청서의 한글 업무 오류 7종은 HTTP 400 detail로 전달하고 내부 연결 오류는 일반 HTTP 500 메시지로 숨긴다.

## 응답

요청서의 SQL 컬럼 30개를 지정된 camelCase로 매핑했다. 응답은 items 배열이며 결과가 없으면 items는 빈 배열이다.
SL_CO_CD는 slCoCd(실제 코드), CO_NO는 coNo(출력 수신처), CO_NM은 coNm이다. 단가/공급가/부가세/합계는 각 SQL 결과를 그대로 사용하며 재계산하지 않는다.
수량·금액·NUMERIC 순번은 Decimal을 유지하고 기존 Pydantic 방식대로 JSON 문자열로 반환한다. float 변환은 없다. 문자열 날짜는 그대로, date는 ISO 날짜, datetime은 공백 구분 ISO 일시로 반환하며 NULL은 JSON null이다.
실DB 메타데이터를 확인하지 못해 결과 필드는 보수적으로 모두 NULL을 허용했다. 실제 결과 자료형·NULL 가능 여부·필수 컬럼은 연결 복구 후 확인해야 한다.

## 검증 결과

- 신규 Mock/API/Swagger: **17개 통과, 실패 0개**.
- 기존 114개 포함 전체 회귀: **131개 통과, 실패 0개**.
- 마지막 메시지 및 테스트 매핑 정리 후 신규 17개 재실행도 통과.
- 정상/빈 결과, 지역 null/특정값, 날짜, 거래처 필수, 1건/다건 선택, 중복/빈 배열/잘못된 식별자, 인증 채널, 전체 30개 매핑, Decimal 정밀도, NULL/날짜, 업무 오류, 내부 오류 차단, OpenAPI를 검증했다.
- .venv에 httpx가 없어 기본 Python site-packages를 검색 경로 끝에 추가해 실행했다. 설치 환경/의존성 파일 변경은 없다.
- 실제 KSTD 연결 시도는 SQLAlchemy OperationalError로 실패했다. 프로시저 정의·메타데이터·정상 실데이터 조회는 미검증이다.
- 미존재 번호/순번, 다른 거래처 혼합, 기간 밖 선택의 실제 차단 및 채널 격리는 실DB 미검증이다. Mock은 오류의 HTTP 전달만 확인하며 프로시저 내부 검증을 대체하지 않는다.
- API에는 프로시저 EXEC 외의 DML/DDL 및 commit 호출이 없다. Mock DB에는 execute만 제공해 쓰기/commit 경로가 없는 것을 확인했다. 실제 프로시저의 읽기 전용 동작과 데이터 불변 여부는 연결 실패로 미검증이다.
- 프로시저·테이블·인덱스, 기존 판매출고/수금 API, 프론트엔드는 변경하지 않았다. 서버 배포·재시작은 수행하지 않았다.

의존성이 설치된 환경의 재현 명령: `python -m unittest discover -s tests -p 'test_*.py'`.
이번 환경에서는 .venv Python에서 `sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages')` 후 동일한 unittest discover를 실행했다.


## GET 전환 (2026-10-20)

Swagger 표시를 `SAL - 거래명세서 발행`으로 변경하고 GET 쿼리 방식으로 전환했다. POST는 제거되어 405를 반환한다. URL 경로와 DB 프로시저는 유지한다.
필수 쿼리는 fmDt, toDt, coNo이고 선택 쿼리는 areaCd, selectedRows다. 영업지역 전체 조회 시 areaCd를 생략한다. selectedRows는 생략하거나 JSON 문자열 null을 전달하면 전체 조회다. 다중 선택은 JSON 배열 문자열을 전달하며 빈 배열/중복/잘못된 JSON 및 식별자는 422다. HTTP 쿼리에는 JSON null 자료형이 없으므로 coNo 미선택 시 생략하거나 빈 값으로 전달한다.

```javascript
const query = new URLSearchParams({
  fmDt: "2026-01-01", toDt: "2026-12-31", coNo: "PRS-C001",
  selectedRows: JSON.stringify([{rlseCmdNo: "DO261020", rlseCmdSeq: 1}])
});
fetch(`/sal/rlse/cmd/print?${query}`);
```

Swagger에 Request Body가 없고 GET 및 5개 query 파라미터가 노출되는지 검증한다. 기존 DB 업무 오류 메시지는 프로시저 원문을 유지한다.
