# 시스템관리 공지사항·게시판 API 확장

작성일: 2026-10-23. DB: KSTD. 테스트 채널: `C250915-SY`.

후속 적용·검증 결과: [SQL 적용 후 API 통합 검증](sys_notice_board_integration_verification.md). 사용자가 SQL을 적용한 뒤 실제 8개 정의와 SQL/FastAPI 롤백 테스트를 확인했다. 아래 ‘미적용’ 설명은 최초 개발·사전 검토 시점의 기록이다.

최종 검토와 적용 후 검증 절차는 [SQL 적용 전 최종 검토](sys_notice_board_final_review.md)를 참조한다. 사용자 선택에 따라 날짜 생략은 전체 기간으로 수정했고 SQL 변경 대상은 8개로 확장했다.

기존 `/sys/notice`에 공지사항 A와 게시판 C를 함께 지원하도록 Python 코드와 SQL 변경안을 준비했다. **DB에는 읽기 전용 조회만 수행했다. SQL 변경안 적용과 실제 DB 등록·수정·삭제·첨부파일 쓰기는 수행하지 않았다.** 따라서 운영 연동 완료나 실제 C 데이터 저장 성공을 의미하지 않는다. 배포 시 SQL 8개 프로시저와 Python 변경을 함께 반영해야 한다. 현재 DB 정의로 새 Python만 배포하면 추가 SQL 인자·결과 형식이 맞지 않는다.

## 기존 API와 최종 계약

| Method | 기존 URL 유지 | 최종 입력 |
|---|---|---|
| GET | `/sys/notice` | `ntcCd=A/C`, 기본 A. 기존 `fm_dt`, `to_dt` 날짜 조건 유지 |
| POST | `/sys/notice` | 기존 JSON에 `ntcCd=A/C` 추가, 기본 A |
| GET | `/sys/notice/{ntc_no}` | 선택 query `ntcCd=A/C` |
| PUT | `/sys/notice/{ntc_no}` | 기존 제목·내용 JSON에 선택 body `ntcCd=A/C` |
| DELETE | `/sys/notice/{ntc_no}` | 선택 query `ntcCd=A/C` |
| POST | `/sys/notice/{ntc_no}/file` | 기존 multipart `file`, 선택 query `ntcCd=A/C` |
| DELETE | `/sys/notice/{ntc_no}/file` | 선택 query `ntcCd=A/C` |
| GET | `/sys/notice/{ntc_no}/download` | 선택 query `ntcCd=A/C` |

별도 `/sys/board` 또는 PUT `/sys/notice` 경로는 생성하지 않았다. 기존 실제 수정 URL은 `PUT /sys/notice/{ntc_no}`이다. JWT `Authorization: Bearer <access_token>`을 유지하며 채널·사용자는 기존 `get_current_user`의 `chnlCd`, `usrId`에서만 받는다. 프론트가 채널·사용자를 추가로 전송할 필요가 없다.

목록의 기존 `ntc_cd` query도 호환용으로 유지하고 Swagger에 deprecated 표시했다. 둘 다 전송하면 값이 같아야 하며 불일치는 422이다. B, 빈 문자열, 소문자, 잘못된 구분값은 422이다. 기존 `/sys/notice?ntc_cd=B` 접근은 메뉴 분리를 위해 차단하고 B는 `/sys/request`로 조회한다.

날짜 이름은 기존 `fm_dt`, `to_dt`를 유지한다. 변경 LIST SQL은 NULL 날짜 경계를 제한하지 않는다. 양쪽 생략은 전체 기간, 한쪽만 전달하면 해당 경계만 적용한다. 시작일이 종료일보다 늦으면 422이다. 실사용 예시는 다음과 같다.

```http
GET /sys/notice?ntcCd=A&fm_dt=2026-10-01&to_dt=2026-10-23
GET /sys/notice?ntcCd=C&fm_dt=2026-10-01&to_dt=2026-10-23
```

POST 최종 요청 예시:

```json
{
  "ntcCd": "C",
  "titDesc": "게시판 제목",
  "subjDesc": "게시판 내용",
  "file_Nm": "",
  "ntc_File": ""
}
```

A 등록은 `ntcCd`를 A로 지정하거나 생략한다. 기존 `file_Nm` / `ntc_File` 필드명과 Base64 디코딩·응답 `data.ntcNo`는 유지한다.

PUT 최종 요청 예시:

```http
PUT /sys/notice/123
Content-Type: application/json
```

```json
{
  "ntcCd": "C",
  "titDesc": "수정한 제목",
  "subjDesc": "수정한 내용"
}
```

`ntcCd`는 필수가 아니다. 생략 또는 null이면 실제 DB 유형을 확인한다. A/C가 명시되면 DB 대상 유형과 일치해야 한다. 요청의 유형은 대상 확인용이며 유형을 변경하지 않는다. 제목·내용은 기존처럼 필수이다.

## 유형·채널·번호 검증

현재 테이블의 `NTC_NO`는 IDENTITY이지만 실제 유일 기본키는 `(NTC_NO, NTC_SEQ, NTC_CD, CHNL_CD)`이다. 번호 단독 전역 유일성을 제약조건으로 보장하지 않는다. 번호 기반 API는 로그인 채널·번호·순번 1로 실제 유형을 조회하고 A/C만 허용한다. 다른 채널 또는 B 게시글만 있거나 명시한 유형과 불일치하면 404, 유형을 생략한 번호가 중복되면 409이다. 이때 `ntcCd`를 명시하면 해당 유형만 처리한다. PUT은 body, 나머지 번호 기반 API는 query에 지정한다.

실제 프로시저에도 채널·유형·번호·순번 조건을 전달한다. 사전 조회 뒤 대상이 삭제·변경되더라도 다른 유형을 수정하지 않는다. UPDATE/DELETE의 영향 행 수는 SQL `AFFECTED_ROWS`로 확인하며 0건이면 기존 응답 형식의 `NO_DATA`를 반환한다. SQL Server `SET NOCOUNT ON`에서 신뢰하기 어려운 드라이버 rowcount에 의존하지 않는다. 상세조회 이후 반환하는 `downloadUrl`에는 `?ntcCd=A` 또는 `?ntcCd=C`를 포함하여 번호 중복 때도 같은 유형을 다운로드한다.

기존 JWT 인증과 권한 정책은 유지한다. 기존 notice 수정 라우터의 작성자/관리자 제한은 미구현 상태였으며 이번 작업에서 소유자 권한 정책을 새로 만들지 않았다.

## 확인한 프로시저와 SQL 변경

읽기 전용으로 현재 KSTD 정의·컬럼·키를 확인하고 `docs/sys_notice_db.json`에 저장했다. 작업 전 공지사항 전체 모듈, 개발요청 전체 모듈, 공통 첨부파일, 유사 `sys_cd_ins_service`와 `usr_upd_service` 구현을 확인했다.

| 프로시저 | 확인 결과 및 변경안 |
|---|---|
| `SP_SYS_NTC_LIST` | 기존 `@NTC_CD`·채널 필터와 작성일 내림차순 RN 유지. NULL 날짜 경계를 제한하지 않도록 수정 |
| `SP_SYS_NTC_INSERT` | 고정 A를 기본 A인 새 마지막 인자 `@NTC_CD`로 교체. A/C만 허용 |
| `SP_SYS_NTC_DETAIL` | 고정 A를 기본 A인 `@NTC_CD`로 교체. 정확한 유형만 조회 |
| `SP_SYS_NTC_UPDATE` | 기존에 없던 유형 필터 추가. 기본 A인 `@NTC_CD`, 영향 행 수 반환. 입력을 NVARCHAR(200)/NVARCHAR(MAX)로 변경. 테이블 VARCHAR/TEXT는 유지. 유형 SET 없음 |
| `SP_SYS_NTC_DELETE` | 고정 A를 기본 A인 `@NTC_CD`로 교체. 영향 행 수 반환 |
| `SP_SYS_NTC_FILE_UPDATE` | 허용 유형 A/B에 C만 추가. 기존 정확한 키 조건·트랜잭션 유지 |
| `SP_SYS_NTC_FILE_DELETE` | 동일 |
| `SP_SYS_NTC_FILE_DOWNLOAD` | 동일 |
| `SP_SYS_RQST_LIST`, `SP_SYS_RQST_INSERT`, `SP_SYS_RQST_DETAIL`, `SP_SYS_RQST_UPDATE`, `SP_SYS_RQST_ANS_UPDATE` | 현재 정의 확인, 변경 없음 |

`sql/alter_sys_notice_board_c.sql`은 KSTD용 ALTER 8개를 포함한다. `sql/rollback_sys_notice_board_c.sql`은 읽어 둔 기존 정의로 되돌리는 ALTER 8개이며 데이터 삭제 스크립트가 아니다. SQL 적용 전 현재 정의가 스냅샷과 같은지 확인해야 한다. 정의 복구와 Python 복구도 함께 수행해야 한다. 새 C 데이터가 생긴 뒤 이전 코드로 복구하면 이전 API에서 C를 사용할 수 없다.

기존 SQL 생성 파일과 과거 백업은 보존했다. 공통 첨부파일 Python 서비스는 변경하지 않고 notice 진입점에서 실제 A/C 유형을 결정하여 전달한다. request는 기존 B를 계속 전달하며 공유 SQL의 B 처리도 유지한다. 기존 응답 메시지는 유지하여 C에서도 일부 응답 문구가 ‘공지사항’으로 표시된다.

## 파일 목록

| 작업 | 파일 경로 |
|---|---|
| 요청 스키마 수정 | `app/schemas/sys/notice_schema.py`, `notice_ins_schema.py`, `notice_upd_schema.py` |
| 기존 서비스 수정 | `app/services/sys/notice_ins_service.py`, `notice_dtl_service.py`, `notice_upd_service.py`, `notice_del_service.py` |
| 기존 라우터 수정 | `app/routers/sys/notice_router.py`, `notice_ins_router.py`, `notice_dtl_router.py`, `notice_del_router.py` |
| SQL 변경·복구안 신규 | `sql/alter_sys_notice_board_c.sql`, `sql/rollback_sys_notice_board_c.sql` |
| 테스트 신규 | `tests/test_sys_notice_board_api.py` |
| 읽기 전용 메타데이터 점검 신규 | `tests/inspect_sys_notice_db.py` |
| 점검 결과·보고서 신규 | `docs/sys_notice_db.json`, `docs/sys_notice_board_api.md` |

표에서 축약한 파일명은 같은 행의 첫 파일과 동일 디렉터리이다. `/sys/request` Schema / Service / Router 및 공통 첨부파일 모듈은 수정하지 않았다.

## 검증 결과와 한계

신규 **22개 성공 / 0개 실패**, 전체 **228개 성공 / 0개 실패**(기존 206개 포함). 반복 A/C 및 endpoint 조합은 테스트 내부 subcase이며 별도 개수로 세지 않았다. 기존 별도 SYS request 테스트 파일은 없었으므로 신규 테스트에 B 목록·등록·첨부파일 회귀 확인을 포함했다.

검증 범위는 FastAPI TestClient + Mock DB SQL 바인딩·요청/응답 검증, SQLite에서 실제 대상 조회 SELECT의 채널·순번·중복 분리, SQL 변경안의 키 조건 검증이다. A/C 등록·기본 A·잘못된 값 차단·수정 유형 유지·삭제·상세·첨부 업로드/교체/삭제/다운로드·B 및 타 채널 차단·번호 중복 처리·인증·Swagger를 확인했다. Mock 첨부 교체 테스트는 각 호출의 바이트·키 매핑을 확인하며 실제 DB의 연속 저장 검증은 아니다. 전체 실행 중 출력되는 오류 로그는 기존 예외 처리 테스트가 의도적으로 발생시킨 오류이며 실패 건수는 0이다.

실제 `app.main.app.openapi()`에서도 기존 8개 notice 동작, `ntcCd` A/C enum·GET/POST 기본 A·PUT 선택값·Bearer 인증을 확인했다. LIST 프로시저에는 기존과 동일하게 정확한 채널/유형 등호 조건이 있다. 변경 SQL은 실제 SQL Server에 적용·실행하지 않았으므로 SQL Server 컴파일 및 실제 C 데이터 등록부터 첨부 다운로드까지의 통합 검증은 배포 전 승인된 환경에서 추가 확인이 필요하다. 실제 DB 쓰기·프로시저 변경·테이블 변경·실데이터 롤백 테스트는 모두 수행하지 않았다.

자동 테스트 재현:

```powershell
.\.venv\Scripts\python.exe -c "import sys; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); import unittest; unittest.main(module=None, argv=['unittest','discover','-s','tests','-p','test_*.py','-q'])"
```

현재 환경의 기존 Anaconda httpx 보조 경로를 사용했다. 독립 개발 환경에서는 프로젝트 requirements와 테스트용 httpx를 설치한다. `tests/inspect_sys_notice_db.py`는 SELECT만 수행하고 메타데이터 JSON을 갱신한다.

## 프론트 전달 요약 / Frontend change summary

조회기간 정책: 날짜 양쪽 생략은 전체 기간, 한쪽 전달은 해당 경계만 적용한다. 변경 LIST SQL 적용이 필요하다.

한글: 공지사항과 게시판은 기존 `/sys/notice`를 공유합니다. GET query 및 POST body에 `ntcCd` A/C를 사용하며 생략하면 A입니다. B는 `/sys/request`를 사용합니다. PUT은 기존 `/sys/notice/{ntc_no}`에 제목·내용을 보내며 선택 body `ntcCd`는 대상 확인용입니다. 상세·삭제·첨부 API에는 선택 query `ntcCd`를 사용할 수 있고 메뉴별로 명시하는 것을 권장합니다. 첨부 URL·multipart `file`·Base64 필드명은 유지합니다. 반환된 `downloadUrl`은 유형 query를 포함하므로 그대로 사용합니다. 채널·사용자는 로그인에서 결정합니다. 잘못된 유형 422, 대상 없음/불일치 404, 유형 생략 시 번호 중복 409을 처리하세요. SQL과 Python 동시 배포 후 사용 가능합니다.

English: Notices (A) and board posts (C) share the existing `/sys/notice` routes. Set `ntcCd` in the list query or create body; omission defaults to A. Use `/sys/request` for B. Update remains `PUT /sys/notice/{ntc_no}` with `titDesc` and `subjDesc`; optional body `ntcCd` verifies the existing type and never changes it. Detail, delete and attachment routes accept an optional `ntcCd` query; specifying the current menu type is recommended. Reuse multipart `file`, existing Base64 field names and the returned `downloadUrl`, which now includes the type query. Channel and user come from authentication. Handle 422 for invalid types, 404 for missing/mismatched targets and 409 for ambiguous numbers without a type. Omitting both dates returns all dates; a single supplied date applies only that boundary. Deploy the SQL and Python changes together before use.
