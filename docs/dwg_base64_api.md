# 도면관리 JSON Base64 API 명세 및 변경 보고

2026-10-23 / DB KSTD

후속 실제 KSTD 점검: [통합 검증 사전 결과 및 롤백 승인 범위](dwg_base64_integration_verification.md). 실제 GET·422 리허설은 통과했으며 실제 쓰기 검증은 별도 승인 대기다.

품목도면·작업표준서·금형도면·설비도면의 기존 URL에서 JSON Base64 파일 전송을 지원한다. 등록·수정 Service에서 Base64를 실제 바이트로 디코딩하고, 조회 Service에서 DB 바이트를 Base64로 인코딩한다. 실제 DB 정의·운영 데이터 변경, 배포, multipart API 추가는 수행하지 않았다.

## 1. URL 및 요청 계약

모든 요청은 기존 Bearer Access Token을 사용한다. CHNL_CD, 등록자, 수정자는 기존 `get_current_user`에서 가져온다. 프론트가 body에 채널·사용자를 보내도 해당 값으로 SQL을 실행하지 않는다.

| 구분 | POST 등록 | PUT 수정 | GET 조회 | DELETE 삭제 |
|---|---|---|---|---|
| 품목도면 | `/dwg/itm/dwg/dtl/create` | `/dwg/itm/dwg/dtl/update` | `/dwg/itm/dwg/dtl/list?itm_cd=값` | `/dwg/itm/dwg/dtl/delete` |
| 작업표준서 | `/dwg/itm/sop/create` | `/dwg/itm/sop/update` | `/dwg/itm/sop/list?itm_cd=값` | `/dwg/itm/sop/delete` |
| 금형도면 | `/dwg/mold/dwg/create` | `/dwg/mold/dwg/update` | `/dwg/mold/dwg/list?mold_no=값` | `/dwg/mold/dwg/delete` |
| 설비도면 | `/dwg/eq/dwg/create` | `/dwg/eq/dwg/update` | `/dwg/eq/dwg/list?prod_eq_no=값` | `/dwg/eq/dwg/delete` |

POST·PUT·DELETE body는 `application/json`이다. 품목·작업표준서 GET의 `itm_cd`는 필수다. 금형·설비 GET의 선택 query를 생략하면 로그인 채널의 삭제되지 않은 전체 도면을 조회한다.

| 구분 | POST 필수 필드 | PUT·DELETE 필수 식별자 | 파일 필드 |
|---|---|---|---|
| 품목도면 | `itm_cd`, `dwg_nm` | `itm_cd`, `itm_dwg_seq` | `dwg_file` |
| 작업표준서 | `itm_cd` | `itm_cd`, `itm_wrk_doc_seq` | `wrk_doc_file` |
| 금형도면 | `mold_no`, `mold_nm`, `mold_file_nm`, `mold_rmk` | `mold_no`, `itm_mold_seq` | `mold_file` |
| 설비도면 | `prod_eq_no` | `prod_eq_no`, `itm_eq_seq` | `eq_file` |

KSTD의 품목 `DWG_NM`, 금형 `MOLD_NM`·`MOLD_FILE_NM`·`MOLD_RMK`가 NOT NULL임을 실제 메타데이터에서 확인했다. 등록 Schema에 필수값을 반영해 누락·null을 DB 실행 전 422로 거부한다. 금형 비고가 없으면 `mold_rmk: ""`를 명시할 수 있다. 금형 파일명은 빈 문자열을 허용하지 않는다. 금형 등록 `delt_flg`는 기본 `N`이며 null을 허용하지 않는다.

각 도면의 나머지 메타데이터 필드는 기존 이름을 유지한다.

| 구분 | 메타데이터 |
|---|---|
| 품목도면 | `dwg_nm`, `dwg_file_nm`, `dwg_rmk`, `delt_flg` |
| 작업표준서 | `wrk_doc_nm`, `wrk_doc_file_nm`, `wrk_doc_rmk`, `delt_flg` |
| 금형도면 | `mold_nm`, `mold_file_nm`, `mold_rmk`, `delt_flg` |
| 설비도면 | `eq_nm`, `eq_file_nm`, `eq_rmk`, `delt_flg` |

도면명·파일명은 기존 프로시저 `NVARCHAR(200)`에 맞춰 최대 200자, 비고는 `NVARCHAR(500)`에 맞춰 최대 500자로 요청 검증한다. DB 메타데이터 컬럼은 기존 VARCHAR이므로 코드페이지 및 바이트 한도 제약은 그대로다. 이 작업은 메타데이터 컬럼을 유니코드로 변경하지 않는다.

## 2. Base64 및 PUT 정책

사용자가 1번 정책을 명시적으로 확정했다. 아래 생략·교체·null 거부 정책을 최종 계약으로 유지한다. 기존 구현이 해당 정책과 일치하여 확정 후 운영 코드 추가 변경은 없었다. 전체 245개 테스트와 등록 OpenAPI를 재검증해 모두 통과했다.

파일 요청·응답 Schema는 모두 `Optional[str]`이다. 실제 파일 바이트는 기존 `VARBINARY(MAX)` 컬럼에 저장한다.

| 입력 | POST | PUT |
|---|---|---|
| 파일 필드 생략 | 파일 NULL로 등록 | 기존 파일 유지 |
| 파일 `null` | 파일 NULL로 등록 | **422, 변경 없음** |
| 유효한 표준 Base64 문자열 | 디코딩한 바이트 저장 | 디코딩한 바이트로 교체 |
| 빈 문자열 `""` | 0바이트 파일 저장 | 0바이트 파일로 교체. NULL 삭제가 아님 |
| 잘못된 Base64 | **422, DB 호출 없음** | **422, DB 호출 없음** |

표준 Base64 알파벳과 필요한 패딩을 사용한다. data URL 접두사, 줄바꿈·공백, URL-safe 변형, 불필요한 패딩 및 비정규 패딩 비트는 허용하지 않는다. Service에서 `b64decode(..., validate=True)` 후 재인코딩값을 비교하여 검증한다. GET은 `b64encode(...).decode("ascii")`를 사용하며, `b""`와 DB NULL을 구분해 각각 `""`, `null`로 반환한다.

PUT의 파일명·도면명·비고·`delt_flg`도 **생략하면 기존 값을 유지**한다. 명시적 null은 모두 422로 거부한다. 파일만 NULL로 제거하는 정책은 추가하지 않았다. 기존 DELETE는 도면 이력 행 삭제 동작을 유지한다. 비고를 빈 문자열로 바꾸는 것은 허용하며 null로 비우는 것과 구분한다.

PUT Service는 정확한 채널·코드·이력 순번으로 기존 행을 `UPDLOCK, HOLDLOCK` 조회하고, `payload.model_fields_set`으로 실제 전달된 필드만 교체한 뒤 기존 UPDATE 프로시저에 전달한다. 조회와 UPDATE는 같은 DBAPI 연결·트랜잭션에서 실행하여 보존값 조회 후 동시 수정으로 값이 소실되는 것을 방지한다. 예외 시 rollback하고 커서를 닫는다. 대상이 없거나 다른 채널이면 쓰기 프로시저 호출 없이 404다.

테이블의 기존 도면명·파일명 길이가 프로시저 한도보다 길 수 있다. 생략한 기존 값을 프로시저에 다시 넘기면서 조용히 자르지 않도록, 기존 값이 입력 한도를 초과하면 **409, 변경 없음**으로 거부한다. 해당 필드를 허용 길이의 값으로 명시적으로 바꾸면 수정할 수 있다. PUT Service의 추가 검사는 NVARCHAR의 UTF-16 코드 단위 기준이며, 명시한 값이 이 한도를 초과하면 422다.

## 3. 응답 계약

GET의 기존 `{ "items": [...], "count": n }` 구조와 필드명을 유지한다. 파일 필드는 Base64 또는 null이다.

| 구분 | GET items[] 필드 |
|---|---|
| 품목도면 | `rn`, `cre_dt`, `cre_usr_id`, `dwg_nm`, `dwg_file`, `dwg_file_nm`, `dwg_rmk`, `itm_cd`, `itm_dwg_seq`, `chnl_cd` |
| 작업표준서 | `rn`, `cre_dt`, `cre_usr_id`, `wrk_doc_nm`, `wrk_doc_file`, `wrk_doc_file_nm`, `wrk_doc_rmk`, `itm_cd`, `itm_wrk_doc_seq`, `chnl_cd` |
| 금형도면 | `rn`, `cre_dt`, `cre_usr_id`, `mold_cd`, `itm_mold_seq`, `mold_nm`, `mold_file`, `mold_file_nm`, `mold_rmk`, `chnl_cd` |
| 설비도면 | `rn`, `cre_dt`, `cre_usr_id`, `eq_nm`, `eq_file`, `eq_file_nm`, `eq_rmk`, `prod_eq_no`, `itm_eq_seq`, `chnl_cd` |

| 구분 | POST·PUT·DELETE 정상 응답 필드 |
|---|---|
| 품목도면 | `rtn_cd`, `rtn_msg`, `itm_cd`, `itm_dwg_seq` |
| 작업표준서 | `rtn_cd`, `rtn_msg`, `itm_cd`, `itm_wrk_doc_seq` |
| 금형도면 | `rtn_cd`, `rtn_msg`, **`mold_cd`**, `itm_mold_seq` |
| 설비도면 | `rtn_cd`, `rtn_msg`, `prod_eq_no`, `itm_eq_seq` |

정상 프로시저 결과는 `rtn_cd: "00"`, `rtn_msg: "SUCCESS"`다. 금형 요청은 `mold_no`, 응답은 `mold_cd`라는 기존 이름 차이를 유지한다. 기존 DELETE 프로시저는 영향 행 수를 반환하지 않으므로 정상 응답만으로 실제 행 삭제 건수를 판단하지 않는다.

## 4. 변경 파일과 SQL

아래 각 기준명에 `_ins_schema.py`, `_upd_schema.py`, `_list_schema.py`를 붙인 **12개 Schema**와 `_ins_service.py`, `_upd_service.py`, `_list_service.py`를 붙인 **12개 Service**를 변경했다.

| 구분 | 수정 Schema | 수정 Service |
|---|---|---|
| 품목도면 등록 | [dwg_itm_dwg_dtl_ins_schema.py](../app/schemas/dwg/dwg_itm_dwg_dtl_ins_schema.py) | [dwg_itm_dwg_dtl_ins_service.py](../app/services/dwg/dwg_itm_dwg_dtl_ins_service.py) |
| 품목도면 수정 | [dwg_itm_dwg_dtl_upd_schema.py](../app/schemas/dwg/dwg_itm_dwg_dtl_upd_schema.py) | [dwg_itm_dwg_dtl_upd_service.py](../app/services/dwg/dwg_itm_dwg_dtl_upd_service.py) |
| 품목도면 조회 | [dwg_itm_dwg_dtl_list_schema.py](../app/schemas/dwg/dwg_itm_dwg_dtl_list_schema.py) | [dwg_itm_dwg_dtl_list_service.py](../app/services/dwg/dwg_itm_dwg_dtl_list_service.py) |
| 작업표준서 등록 | [dwg_itm_sop_ins_schema.py](../app/schemas/dwg/dwg_itm_sop_ins_schema.py) | [dwg_itm_sop_ins_service.py](../app/services/dwg/dwg_itm_sop_ins_service.py) |
| 작업표준서 수정 | [dwg_itm_sop_upd_schema.py](../app/schemas/dwg/dwg_itm_sop_upd_schema.py) | [dwg_itm_sop_upd_service.py](../app/services/dwg/dwg_itm_sop_upd_service.py) |
| 작업표준서 조회 | [dwg_itm_sop_list_schema.py](../app/schemas/dwg/dwg_itm_sop_list_schema.py) | [dwg_itm_sop_list_service.py](../app/services/dwg/dwg_itm_sop_list_service.py) |
| 금형도면 등록 | [dwg_mold_dwg_ins_schema.py](../app/schemas/dwg/dwg_mold_dwg_ins_schema.py) | [dwg_mold_dwg_ins_service.py](../app/services/dwg/dwg_mold_dwg_ins_service.py) |
| 금형도면 수정 | [dwg_mold_dwg_upd_schema.py](../app/schemas/dwg/dwg_mold_dwg_upd_schema.py) | [dwg_mold_dwg_upd_service.py](../app/services/dwg/dwg_mold_dwg_upd_service.py) |
| 금형도면 조회 | [dwg_mold_dwg_list_schema.py](../app/schemas/dwg/dwg_mold_dwg_list_schema.py) | [dwg_mold_dwg_list_service.py](../app/services/dwg/dwg_mold_dwg_list_service.py) |
| 설비도면 등록 | [dwg_eq_dwg_ins_schema.py](../app/schemas/dwg/dwg_eq_dwg_ins_schema.py) | [dwg_eq_dwg_ins_service.py](../app/services/dwg/dwg_eq_dwg_ins_service.py) |
| 설비도면 수정 | [dwg_eq_dwg_upd_schema.py](../app/schemas/dwg/dwg_eq_dwg_upd_schema.py) | [dwg_eq_dwg_upd_service.py](../app/services/dwg/dwg_eq_dwg_upd_service.py) |
| 설비도면 조회 | [dwg_eq_dwg_list_schema.py](../app/schemas/dwg/dwg_eq_dwg_list_schema.py) | [dwg_eq_dwg_list_service.py](../app/services/dwg/dwg_eq_dwg_list_service.py) |

- 등록·수정 Service: 파일 Base64 검증·디코딩. 수정 Service에는 생략값 보존 추가.
- 조회 Service: 파일 바이트 Base64 인코딩.
- Schema: 파일 string 통일, 요청·응답 Base64 설명, 정상 Base64 예시, PUT null 거부, NOT NULL 및 입력 길이 검증.
- Router 수정 없음. 기존 Router가 변경된 Schema·Service를 그대로 사용한다.
- 신규 운영 공통 모듈 없음. 기존 DELETE·품목 상단 목록 모듈 수정 없음.
- `/cd/mold`, `/cd/eq`의 Schema·Service·Router 수정 없음.
- 테스트: `tests/test_dwg_base64_api.py` 추가.
- 보고서: 이 문서와 `docs/dwg_base64_verification.json` 추가.

사전 비교 모듈은 `app/services/cd/eq_ins_service.py`의 JSON Base64 처리와 `app/services/sys/notice_ins_service.py`였다. 기존 Service에서 변환하고 Schema에서 HTTP 필드를 정의하는 구조를 유지하되, 도면은 잘못된 Base64의 저장을 막기 위해 엄격하게 검증한다.

**수정이 필요한 SQL 프로시저는 없다. SQL 변경안·ALTER·테이블 변경을 작성하거나 적용하지 않았다.** 기존 프로시저는 이미 파일 바이트를 받을 수 있는 VARBINARY(MAX) 파라미터를 사용한다.

| 구분 | 그대로 사용하는 프로시저 |
|---|---|
| 품목도면 | `dbo.SP_DWG_ITM_DWG_DTL_INS/UPD/LIST/DEL` |
| 작업표준서 | `dbo.SP_DWG_ITM_SOP_INS/UPD/LIST/DEL` |
| 금형도면 | `dbo.SP_DWG_MOLD_DWG_INS/UPD/LIST/DEL` |
| 설비도면 | `dbo.SP_DWG_EQ_DWG_INS/UPD/LIST/DEL` |

위 `/` 표기는 각 접미사의 개별 프로시저를 뜻한다. 금형 파일명 NOT NULL은 등록 필수 입력과 PUT 기존값 보존으로 준수한다.

## 5. Swagger 및 프론트 연동

등록 애플리케이션 `app.main.app`의 OpenAPI에서 대상 URL, `application/json`, 파일 `string` 및 `contentEncoding: base64`, 정상 Base64 요청 예시를 확인하는 자동 테스트를 추가했다. 파일의 기존 `format: binary` 표시는 제거됐다. `/docs`에서 Authorize 후 JSON body를 편집해 전송한다. PUT의 선택 필드는 설명대로 생략 가능하며 명시적 null은 검증 오류다. 배포 서버 Swagger 화면이나 실제 토큰 발급은 검증하지 않았다.

상·하단 연결은 다음을 유지한다.

```text
GET /cd/mold → data[].moldNo → 하단 query/body mold_no
GET /cd/eq   → [].prodEqNo   → 하단 query/body prod_eq_no
금형 하단 응답 mold_cd → PUT/DELETE body mold_no
```

상단 `moldSeq`는 도면 이력의 `itm_mold_seq`와 다르다. 수정·삭제에는 하단 응답의 이력 순번을 사용한다.

새 다운로드 URL은 추가하지 않았다. GET의 Base64를 프론트에서 바이트로 디코딩해 Blob을 만들고, 별도 파일명 필드를 다운로드 이름으로 사용한다. 예를 들어 PDF는 다음과 같다.

```javascript
const bytes = Uint8Array.from(atob(row.mold_file), c => c.charCodeAt(0));
const url = URL.createObjectURL(new Blob([bytes], { type: "application/pdf" }));
// PDF 미리보기 또는 <a href=url download=row.mold_file_nm>에 사용
// 사용 종료 후 URL.revokeObjectURL(url)
```

파일이 null일 때는 다운로드·표시를 비활성화한다. 이미지에는 적절한 MIME을 사용한다. DWG는 다운로드하거나 해당 포맷을 지원하는 별도 뷰어에서 사용한다. 서버는 파일명에서 확장자를 자동 추출하거나 파일 형식을 변환하지 않는다.

## 6. 검증 결과와 범위

**최종 자동 테스트는 245개 성공 / 실패 0 / 오류 0 / 건너뜀 0이다. 기존 228개와 신규 도면 테스트 메서드 17개를 합산한 수치이며, 각 도면 테스트에는 네 유형을 반복하는 subTest와 여러 HTTP 검증이 포함된다.** 상세 결과는 [검증 JSON](dwg_base64_verification.json)에 기록했다. 도면 테스트는 실제 Router·Schema·Service를 TestClient로 호출하고 DBAPI만 메모리 대역으로 대체한다. 실제 DB에 등록·수정·삭제 요청을 보내는 테스트가 아니다.

검증 범위:

- 네 도면 유형의 POST 디코딩 → GET 인코딩 → 원본 바이트 일치.
- PDF 서명과 비 UTF-8 바이트, 1×1 PNG 데이터, DWG 서명과 0~255 바이트를 포함한 바이너리. 포맷 파서·렌더링 테스트는 아니다.
- 잘못된 알파벳·패딩·공백·data URL·비정규 Base64의 DB 호출 전 거부.
- PUT 파일 교체, 파일 미전달 유지, 파일명 별도 변경, 다른 메타데이터 보존.
- 명시적 null 거부, NULL 파일과 0바이트 파일 구분.
- 기존 임의 바이너리 fixture의 조회와 DB 바이트 불변.
- NOT NULL 등록 검증, 초과 길이 기존값의 무손실 거부, 다른 채널·없는 행의 PUT 404.
- UPDATE 실패 시 rollback·커서 정리, DELETE 기존 계약, 상단 API OpenAPI 호환성.

KSTD에서는 메타데이터 SELECT와 수정된 GET Service만 읽기 전용으로 확인했다. `C250915-SY` 채널의 품목도면은 기존 1행·파일 NULL, 나머지 세 도면 목록은 0행이었다. 해당 채널에 기존 실제 바이너리 파일이 없어 실제 저장 파일의 왕복은 실행하지 않았고, 바이너리 호환성은 DBAPI fixture로 검증했다. 실제 DB 쓰기 통합 테스트·DDL 적용·운영 데이터 변경은 수행하지 않았다.

기존 VARCHAR 메타데이터의 코드페이지·바이트 한도, 기존 프로시저의 순번 생성·DELETE 결과 정책은 이번 변경 범위 밖이다. 과거 잘못 저장한 Base64 문자 바이트가 있다면 GET은 그 **저장 바이트 자체를** Base64로 반환한다. 기존 데이터를 추측해서 재해석하거나 마이그레이션하지 않는다.

표준 재현 명령(프로젝트 의존성과 TestClient용 httpx가 설치된 Python 환경):

```powershell
python -B -m unittest discover -s tests -p "test_dwg_base64_api.py"
python -B -m unittest discover -s tests -p "test_*.py"
```

현재 `.venv`에는 httpx가 없고 시스템 Python에는 python-multipart가 없어, 검증 시 `.venv` Python의 검색 경로 끝에 기존 Anaconda site-packages를 추가해 설치된 httpx를 사용했다. 패키지 설치·requirements 변경은 하지 않았다. 사용된 FastAPI·Pydantic·SQLAlchemy는 프로젝트 `.venv`의 버전이다.

## 7. 프론트 개발자 전달용

### 한국어

기존 도면 API URL과 JSON 응답 구조를 유지하면서 네 파일 필드를 표준 Base64 문자열로 통일했습니다. POST·PUT은 Base64를 실제 바이트로 저장하고 GET은 저장된 바이트를 Base64로 반환합니다. 잘못된 Base64는 422입니다. PUT에서 파일·파일명·기타 선택 필드를 생략하면 기존 값을 유지하며, 명시적 null은 422로 거부합니다. 파일만 NULL로 삭제하는 정책은 추가하지 않았고 기존 DELETE는 이력 행 삭제입니다. 빈 문자열 파일은 0바이트 파일로 구분합니다.

금형 등록은 `mold_no`, `mold_nm`, `mold_file_nm`, `mold_rmk`가 필수이며, 비고가 없으면 빈 문자열을 명시합니다. 품목 도면 등록은 `itm_cd`, `dwg_nm`이 필수입니다. 상단 선택값은 `moldNo → mold_no`, `prodEqNo → prod_eq_no`로 연결합니다. CHNL_CD와 작성·수정자는 로그인 정보에서 서버가 가져옵니다. 실제 DB 변경·배포는 수행하지 않았습니다.

### English

The existing drawing URLs and JSON response envelopes are preserved. All four file fields now use standard Base64 strings. POST/PUT decode Base64 into actual file bytes; GET encodes the stored bytes as Base64. Invalid Base64 returns HTTP 422. On PUT, omitted file, filename, and optional metadata fields retain their current values. Explicit null is rejected with 422. No file-only NULL deletion policy was introduced; existing DELETE endpoints still delete drawing-history rows. An empty Base64 string represents a zero-byte file.

Mold creation requires `mold_no`, `mold_nm`, `mold_file_nm`, and `mold_rmk`; send an empty remark explicitly if needed. Item drawing creation requires `itm_cd` and `dwg_nm`. Map `moldNo → mold_no` and `prodEqNo → prod_eq_no` from the upper lists. The server obtains the channel and audit users from authentication. No live database changes or deployment were performed.

## 8. API별 JSON 예시

아래는 요청·응답 형식 예시이며 실제 KSTD 행이나 생성 번호가 아니다. Base64는 생략 부호 없는 정상 인코딩 문자열이다. 예시 PDF 서명 바이트는 전송 형식 설명용이며 완성된 PDF 문서 렌더링을 뜻하지 않는다. 실제 파일 업로드에는 해당 파일 전체를 Base64로 인코딩한다.

### 품목도면

POST `/dwg/itm/dwg/dtl/create`:

```json
{
  "delt_flg": "N",
  "dwg_file": "JVBERi0xLjQKJUVPRgo=",
  "dwg_file_nm": "sample.pdf",
  "dwg_nm": "도면 예시",
  "dwg_rmk": "Base64 파일",
  "itm_cd": "ITEM-EXAMPLE"
}
```

PUT `/dwg/itm/dwg/dtl/update` — 파일·파일명 교체:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_dwg_seq": 1,
  "dwg_file": "JVBERi0xLjQKJUVPRgo=",
  "dwg_file_nm": "replacement.pdf"
}
```

같은 PUT — 파일·파일명 유지, 비고만 변경:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_dwg_seq": 1,
  "dwg_rmk": "수정 비고"
}
```

GET `/dwg/itm/dwg/dtl/list?itm_cd=ITEM-EXAMPLE` 응답:

```json
{
  "items": [
    {
      "rn": 1,
      "cre_dt": "2026-10-23 10:00:00",
      "cre_usr_id": "SY",
      "dwg_nm": "도면 예시",
      "dwg_file": "JVBERi0xLjQKJUVPRgo=",
      "dwg_file_nm": "sample.pdf",
      "dwg_rmk": "Base64 파일",
      "itm_cd": "ITEM-EXAMPLE",
      "itm_dwg_seq": 1,
      "chnl_cd": "C250915-SY"
    }
  ],
  "count": 1
}
```

POST·PUT·DELETE 정상 응답:

```json
{
  "rtn_cd": "00",
  "rtn_msg": "SUCCESS",
  "itm_cd": "ITEM-EXAMPLE",
  "itm_dwg_seq": 1
}
```

DELETE `/dwg/itm/dwg/dtl/delete` body:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_dwg_seq": 1
}
```

### 작업표준서

POST `/dwg/itm/sop/create`:

```json
{
  "delt_flg": "N",
  "itm_cd": "ITEM-EXAMPLE",
  "wrk_doc_file": "JVBERi0xLjQKJUVPRgo=",
  "wrk_doc_file_nm": "sample.pdf",
  "wrk_doc_nm": "도면 예시",
  "wrk_doc_rmk": "Base64 파일"
}
```

PUT `/dwg/itm/sop/update` — 파일·파일명 교체:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_wrk_doc_seq": 1,
  "wrk_doc_file": "JVBERi0xLjQKJUVPRgo=",
  "wrk_doc_file_nm": "replacement.pdf"
}
```

같은 PUT — 파일·파일명 유지, 비고만 변경:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_wrk_doc_seq": 1,
  "wrk_doc_rmk": "수정 비고"
}
```

GET `/dwg/itm/sop/list?itm_cd=ITEM-EXAMPLE` 응답:

```json
{
  "items": [
    {
      "rn": 1,
      "cre_dt": "2026-10-23 10:00:00",
      "cre_usr_id": "SY",
      "wrk_doc_nm": "도면 예시",
      "wrk_doc_file": "JVBERi0xLjQKJUVPRgo=",
      "wrk_doc_file_nm": "sample.pdf",
      "wrk_doc_rmk": "Base64 파일",
      "itm_cd": "ITEM-EXAMPLE",
      "itm_wrk_doc_seq": 1,
      "chnl_cd": "C250915-SY"
    }
  ],
  "count": 1
}
```

POST·PUT·DELETE 정상 응답:

```json
{
  "rtn_cd": "00",
  "rtn_msg": "SUCCESS",
  "itm_cd": "ITEM-EXAMPLE",
  "itm_wrk_doc_seq": 1
}
```

DELETE `/dwg/itm/sop/delete` body:

```json
{
  "itm_cd": "ITEM-EXAMPLE",
  "itm_wrk_doc_seq": 1
}
```

### 금형도면

POST `/dwg/mold/dwg/create`:

```json
{
  "delt_flg": "N",
  "mold_file": "JVBERi0xLjQKJUVPRgo=",
  "mold_file_nm": "sample.pdf",
  "mold_nm": "도면 예시",
  "mold_no": "MOLD-EXAMPLE",
  "mold_rmk": "Base64 파일"
}
```

PUT `/dwg/mold/dwg/update` — 파일·파일명 교체:

```json
{
  "mold_no": "MOLD-EXAMPLE",
  "itm_mold_seq": 1,
  "mold_file": "JVBERi0xLjQKJUVPRgo=",
  "mold_file_nm": "replacement.pdf"
}
```

같은 PUT — 파일·파일명 유지, 비고만 변경:

```json
{
  "mold_no": "MOLD-EXAMPLE",
  "itm_mold_seq": 1,
  "mold_rmk": "수정 비고"
}
```

GET `/dwg/mold/dwg/list?mold_no=MOLD-EXAMPLE` 응답:

```json
{
  "items": [
    {
      "rn": 1,
      "cre_dt": "2026-10-23 10:00:00",
      "cre_usr_id": "SY",
      "mold_cd": "MOLD-EXAMPLE",
      "itm_mold_seq": 1,
      "mold_nm": "도면 예시",
      "mold_file": "JVBERi0xLjQKJUVPRgo=",
      "mold_file_nm": "sample.pdf",
      "mold_rmk": "Base64 파일",
      "chnl_cd": "C250915-SY"
    }
  ],
  "count": 1
}
```

POST·PUT·DELETE 정상 응답:

```json
{
  "rtn_cd": "00",
  "rtn_msg": "SUCCESS",
  "mold_cd": "MOLD-EXAMPLE",
  "itm_mold_seq": 1
}
```

DELETE `/dwg/mold/dwg/delete` body:

```json
{
  "mold_no": "MOLD-EXAMPLE",
  "itm_mold_seq": 1
}
```

### 설비도면

POST `/dwg/eq/dwg/create`:

```json
{
  "delt_flg": "N",
  "eq_file": "JVBERi0xLjQKJUVPRgo=",
  "eq_file_nm": "sample.pdf",
  "eq_nm": "도면 예시",
  "eq_rmk": "Base64 파일",
  "prod_eq_no": "EQ-EXAMPLE"
}
```

PUT `/dwg/eq/dwg/update` — 파일·파일명 교체:

```json
{
  "prod_eq_no": "EQ-EXAMPLE",
  "itm_eq_seq": 1,
  "eq_file": "JVBERi0xLjQKJUVPRgo=",
  "eq_file_nm": "replacement.pdf"
}
```

같은 PUT — 파일·파일명 유지, 비고만 변경:

```json
{
  "prod_eq_no": "EQ-EXAMPLE",
  "itm_eq_seq": 1,
  "eq_rmk": "수정 비고"
}
```

GET `/dwg/eq/dwg/list?prod_eq_no=EQ-EXAMPLE` 응답:

```json
{
  "items": [
    {
      "rn": 1,
      "cre_dt": "2026-10-23 10:00:00",
      "cre_usr_id": "SY",
      "eq_nm": "도면 예시",
      "eq_file": "JVBERi0xLjQKJUVPRgo=",
      "eq_file_nm": "sample.pdf",
      "eq_rmk": "Base64 파일",
      "prod_eq_no": "EQ-EXAMPLE",
      "itm_eq_seq": 1,
      "chnl_cd": "C250915-SY"
    }
  ],
  "count": 1
}
```

POST·PUT·DELETE 정상 응답:

```json
{
  "rtn_cd": "00",
  "rtn_msg": "SUCCESS",
  "prod_eq_no": "EQ-EXAMPLE",
  "itm_eq_seq": 1
}
```

DELETE `/dwg/eq/dwg/delete` body:

```json
{
  "prod_eq_no": "EQ-EXAMPLE",
  "itm_eq_seq": 1
}
```
