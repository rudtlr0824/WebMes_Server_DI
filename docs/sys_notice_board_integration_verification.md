# 게시판(C) SQL 적용 후 API 통합 검증

2026-10-23 / DB KSTD / 로그인 채널 `C250915-SY`.

## 최종 결과

**사용자가 적용한 8개 프로시저의 정의·파라미터가 검토안과 일치한다. SQL 자체 롤백 테스트와 FastAPI 실제 DB 통합 테스트가 통과했다.** 이번 검증에서는 ALTER·테이블 변경·운영 API 구현 변경을 수행하지 않았다. 쓰기는 승인된 롤백 트랜잭션 안의 신규 테스트 행에만 수행했다.

- SQL 자체 테스트: 수정 후 `ROLLBACK_OK`, 최종 `@@TRANCOUNT=0`, `XACT_STATE()=0`.
- 최종 FastAPI 테스트: **45개 요청 검증 통과**, 실제 프로시저 **29회**. 예상된 거부 응답 404도 성공한 검증 사례에 포함한다.
- 일반 자동 테스트: **228개 성공 / 0개 실패**. 실제 DB 통합 테스트와 별도 집계한다.
- SQL/API 종료 후 각각 **별도 물리 연결에서 잔여 0건**, 전체 `TB_SYS_NTC` 데이터의 검증 전후 SHA-256 동일.
- 최종 데이터는 기존 A 26건 / B 19건 / C 0건이다. 기존 데이터 삭제·수정, 보상 DELETE, DBCC 재시드는 하지 않았다.

## 사전 확인

실행 서버는 `WIN-FTAR0QLUFKD\JSS`, DB `KSTD`, 연결 로그인 `gsdb`, DB 사용자 `dbo`였다. 테스트 API 로그인은 기존 `get_current_user` 의존성을 `chnlCd=C250915-SY`, `usrId=SY`로 대체했다. 채널은 body가 아닌 로그인 의존성에서 추출했다. SY 사용자 이름 `시스템관리자`의 존재를 확인했다. 대상 테이블 트리거는 0개였다.

작업 전에 기존 notice·request Schema / Service / Router, 공통 첨부파일과 유사 `sys_cd_ins_service`, `usr_upd_service`를 확인했다. 기존 `verify_qlt_jaju_write_rollback.py`의 외부 트랜잭션·commit 차단 패턴을 재사용했다. 새로운 운영 공통 모듈이나 API는 만들지 않았다.

| 실제 확인한 프로시저 | 적용된 계약 |
|---|---|
| `SP_SYS_NTC_INSERT` | `@NTC_CD VARCHAR(1)` 포함. 기본 A, A/C 허용 |
| `SP_SYS_NTC_DETAIL` | `@NTC_CD` 포함. 정확한 채널·유형·번호·순번 필터 |
| `SP_SYS_NTC_UPDATE` | `@NTC_CD`, NVARCHAR 제목/내용 입력, `AFFECTED_ROWS` 반환 |
| `SP_SYS_NTC_DELETE` | `@NTC_CD`, `AFFECTED_ROWS` 반환 |
| `SP_SYS_NTC_LIST` | NULL 날짜 경계 제한 없음. 채널·유형 등호 유지 |
| `SP_SYS_NTC_FILE_UPDATE` | 기존 A/B에 C 허용 추가, 정확한 키·중첩 트랜잭션 유지 |
| `SP_SYS_NTC_FILE_DELETE` | 동일 |
| `SP_SYS_NTC_FILE_DOWNLOAD` | 정확한 채널·유형·번호·순번 조건과 C 허용 |

사전 점검과 각 테스트 후 현재 정의를 재확인했다. 포맷·주석·CREATE/ALTER 차이를 제외한 SQL 토큰은 로컬 변경안과 8개 모두 일치했다. 기존 request 프로시저 5개는 최초 원본과 문자열이 그대로 같았다. 실제 정의·전체 파라미터 타입/길이/순서는 증거 JSON에 저장했다.

## SQL 자체 테스트

기존 `sql/test_sys_notice_board_c_rollback.sql`을 재사용했다. 파일 기본값은 계속 `@APPROVED_ROLLBACK_TEST=0`이다. 승인된 실행기에서 메모리상의 해당 값만 1로 바꾸어 실행했다. SQLAlchemy 외부 트랜잭션과 중복하지 않고 DBAPI autocommit 연결에서 SQL 파일 자체의 BEGIN/ROLLBACK을 사용했다.

최초 실행은 중복 번호 테스트 fixture가 필수 `UPD_USR_ID`를 누락해 SQL 515로 중단됐다. 필수 감사 컬럼 `UPD_USR_ID`, `UPD_DT`를 신규 fixture에 추가했다. 이는 **테스트 SQL 결함**이며 운영 프로시저 문제는 아니었다. 최초 실패 후에도 전체 데이터 해시와 A/B 행 수가 같음을 별도 연결에서 확인했다. 실행기의 실패 보고 중 `ROLLBACK_OK` 결과를 무조건 찾던 부분도 보완했다.

수정 후 새 번호 A=459, C=460으로 재실행하여 성공했다.

| SQL 검증 | 결과 |
|---|---|
| 유형 생략 A 등록, 명시 C 등록 | 성공 |
| 같은 번호에 A/B/C 및 순번 2 fixture | 새로 만든 번호에만 생성 |
| 정확한 A/C 수정, 한글 제목·긴 본문 왕복 | 영향 1건씩, 저장값 일치 |
| A/C 상세 | 각 대상 1행 |
| 첨부 업로드→교체→다운로드→삭제 | A·충돌 C·별도 등록 C 모두 성공 |
| 날짜 생략 C 목록 | 새 C 등록 포함, 유형·채널 조건 확인 |
| 다른 채널 상세·수정·삭제·첨부 | 조회 없음 / 영향 0건 |
| A 삭제 시 충돌 C 보존 | 성공 |
| A/C 삭제 시 B 및 순번 2 보존 | 성공 |
| 종료 트랜잭션·롤백 | `ROLLBACK_OK`, 0/0 |
| 별도 연결 잔여 및 기존 데이터 | 0건 / 전체 해시 동일 |

SQL 실행 SPID는 73, 별도 확인 연결 SPID는 151이었다. 이 SQL 결과는 HTTP 테스트 결과와 별도로 기록했다.

## FastAPI 실제 DB 검증

FastAPI의 실제 notice/request 경로와 Schema / Service / SQL을 `TestClient`로 실행했다. 인증과 DB 의존성만 대체했으므로 **실제 토큰 발급·네트워크 배포 서버 검증은 아니다.**

하나의 연결에 명시적 외부 BEGIN과 `Session(bind=connection, join_transaction_mode='rollback_only')`를 연결했다. 연결 commit 이벤트를 차단하고 쓰기 전에 Session.commit이 외부 트랜잭션을 유지하는지 확인했다. 각 DB 호출 전과 HTTP 응답 후 SPID·트랜잭션 상태가 같은지 확인했다. UPDATE/DELETE SQL의 대상 번호가 이번 API 등록으로 만들어진 번호인지도 실행기에서 제한했다.

최종 실행의 신규 번호는 A=467 / C=468 / B=469였다. 29회 프로시저 호출과 응답 후 상태가 **SPID=107, @@TRANCOUNT=2, XACT_STATE()=1**로 유지됐다. SQLAlchemy/DBAPI 트랜잭션과 명시적 BEGIN이 함께 있어 카운트가 2였다.

| API 검증 | 결과 |
|---|---|
| `POST /sys/notice`, ntcCd 생략 | 200 OK, A 저장 |
| `POST /sys/notice`, ntcCd=C | 200 OK, C 저장 |
| `GET /sys/notice?ntcCd=A`, 날짜 생략 | 200 OK, 기존 26 + 신규 A = 27행. 신규 C 제외 |
| `GET /sys/notice?ntcCd=C`, 날짜 생략 | 200 OK, 신규 C 1행. A/B 제외 |
| A/C 상세 | 200 OK, 저장한 한글 내용 반환 |
| A/C PUT | 200 OK, 한글 수정 내용 일치, 기존 NTC_CD 유지 |
| A/C 파일 POST 2회 | 업로드·교체 성공, 저장 바이트 일치 |
| 상세의 downloadUrl GET | 교체된 바이트 및 SHA-256 일치 |
| A/C 파일 DELETE | 성공, DB 첨부 NULL, 이후 download 404 |
| 유형 불일치 PUT | 404, 쓰기 없음 |
| A/C 게시글 DELETE | 200 OK, 이후 상세 404 |
| B 신규 POST·상세·PUT·날짜 지정 목록 | 기존 request API 성공, B 유형 유지. 목록에 신규 B 포함, A/C 제외 |
| B 파일 업로드·다운로드·삭제 | 기존 request API 성공 |
| B 번호를 notice의 6개 번호 기반 경로로 요청 | 모두 404, B 내용 보존 |
| 로그인 채널을 다른 채널로 바꾼 notice 6개 요청 | 모두 404 |

A/C는 기존 DELETE API 동작 검증을 위해 삭제했고, 외부 롤백 직전에는 B 신규 행 1건이 남아 있었다. 최외부 rollback으로 B까지 제거했다. 이로써 DELETE 호출 성공만을 잔여 0건의 근거로 삼지 않았다.

최종 롤백 후 동일 연결의 트랜잭션 전용 SELECT는 **@@TRANCOUNT=0, XACT_STATE()=0**이었다. 테스트 연결을 닫고 새 물리 연결(SPID=158)에서 테스트 marker 0건과 기존 데이터 전체 해시 불변을 확인했다.

## 진단 보완과 재실행 이력

최초 API 실행의 45개 시나리오는 통과했고 잔여도 0건이었다. 다만 rollback 후 SQLAlchemy SELECT가 새 읽기 트랜잭션을 시작해 상태를 1로 표시했다. 진단을 DBAPI autocommit 방식으로 바꾼 다음 실행에서는 `SELECT @@SPID, @@TRANCOUNT, XACT_STATE()`가 이 서버에서 `[SPID, 0, 1]`을 반환해 종료 상태 단언이 실패했다. 해당 실행도 45개 HTTP 검증·잔여 0건·기존 해시 동일을 확인했다.

쓰기 없는 별도 진단에서 `SELECT @@TRANCOUNT, XACT_STATE()`는 `[0,0]`, @@SPID 포함 시 `[SPID,0,1]`, 다시 트랜잭션만 조회하면 `[0,0]`임을 재현했다. 상태를 읽는 SELECT의 영향을 구분하여 최종 진단은 @@SPID를 제외하고, 기존에 확인한 SPID를 기록하도록 보완했다. 보완 후 최종 전체 API 재실행은 종료 0/0까지 통과했다. 실패·최초 실행 증거는 덮어 버리지 않고 별도 JSON으로 보존했다.

테스트 전체의 IDENTITY는 **456 → 469**로 증가했다. 실패한 SQL 2건, 성공 SQL 2건, API 3회×3건으로 총 13개 번호가 소모됐다. 행 데이터 롤백은 성공했지만 번호 할당은 롤백되지 않는다. 재시드는 하지 않았다. 최종 새 물리 연결에서 **할당된 457~469 전체 번호의 잔여 0건**을 확인했다.

## 변경 파일·증거

운영 Schema / Service / Router와 DB 정의는 이번 검증에서 수정하지 않았다. 변경은 테스트·보고서에 한정한다.

| 파일 | 내용 |
|---|---|
| `sql/test_sys_notice_board_c_rollback.sql` | fixture 필수 감사 필드 보완. 기본 실행 쓰기 차단 유지 |
| `tests/verify_sys_notice_board_rollback.py` | 읽기 전용 preflight, 기존 SQL 재사용 실행, 동일 연결 API 롤백 검증. 일반 자동 검색 제외 |
| `docs/sys_notice_board_preflight_verification.json` | 적용 8개 정의·파라미터·계정·사전 데이터 |
| `docs/sys_notice_board_sql_verification.json` | SQL 최종 성공·0건·해시 증거 |
| `docs/sys_notice_board_api_verification.json` | 최종 API 45개 요청·응답·동일 세션 상태·롤백 증거 |
| `docs/sys_notice_board_sql_initial_failure.json` | 최초 SQL fixture 실패 후 기존 데이터 불변 |
| `docs/sys_notice_board_api_initial_verification.json` | 최초 API 성공 기록 |
| `docs/sys_notice_board_api_diagnostic_failure.json` | API 시나리오 통과 후 종료 상태 진단 단언 실패 기록 |
| `docs/sys_notice_board_transaction_diagnostic.json` | 읽기 전용 상태 SELECT 차이 재현 |
| `docs/sys_notice_board_final_postcheck.json` | 전체 할당 번호 0건·최종 행 수·프로시저 불변 |
| `docs/sys_notice_board_integration_verification.md` | 이 보고서 |
| 기존 `sys_notice_board_api.md`, `sys_notice_board_final_review.md` | 후속 검증 보고서 링크 추가 |

## 재현과 추가 수정 필요사항

```powershell
# 기본 실행은 읽기 전용이며 적용된 정의가 검토안과 다르면 중단한다.
.\.venv\Scripts\python.exe tests/verify_sys_notice_board_rollback.py
# 다음 명령은 별도로 승인된 동일 범위의 테스트에서만 실행한다.
.\.venv\Scripts\python.exe tests/verify_sys_notice_board_rollback.py --execute-sql
.\.venv\Scripts\python.exe tests/verify_sys_notice_board_rollback.py --execute-api
```

전체 자동 테스트는 기존 API 보고서의 unittest 명령으로 228개 성공했다. 정상 예외 처리 테스트가 출력하는 오류 로그는 실패 건수가 아니다. 이번 실제 DB 검증 45개 HTTP 사례와 SQL 시나리오는 자동 228개에 합산하지 않는다.

이번 검증에서 **운영 API 또는 프로시저의 추가 수정이 필요한 결함은 확인되지 않았다.** 테스트 fixture·오류 보고·종료 상태 진단만 보완했다. 기존의 제목 VARCHAR(100) 바이트 한도, TEXT/VARCHAR의 코드페이지 밖 문자 손실, 전체 기간 응답량, 작성자/관리자 제한 미구현은 남아 있다. 실제 토큰·네트워크 배포 서버는 이번 검증 범위 밖이다. 저장소 내 B 회귀와 실제 request 신규 fixture 검증을 수행했으며 운영 B 데이터는 수정하지 않았다.
