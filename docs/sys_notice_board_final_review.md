# 게시판(C) KSTD SQL 적용 전 최종 검토

2026-10-23 / KSTD / 테스트 채널 `C250915-SY`.

이 문서는 적용 전 검토 기록이다. 후속 사용자 SQL 적용 및 실제 롤백 검증 결과는 [SQL 적용 후 통합 검증](sys_notice_board_integration_verification.md)을 참조한다.

## 적용 상태

**실제 SQL 적용 없음. 실제 DB 쓰기·등록·수정·삭제·첨부 테스트 실행 없음.** 현재 DB 정의·컬럼·트리거 조회와 SELECT 변환/날짜 조건 검증만 수행했다. 변경안은 로컬 파일이며 SQL Server에서 ALTER 컴파일·실행한 결과가 아니다.

사용자가 선택한 기본 조회 정책은 **전체 기간**이다. 이를 반영하려면 기존 7개 외에 `SP_SYS_NTC_LIST`의 NULL 날짜 처리를 수정해야 하므로 최종 적용·복구 대상은 **8개**이다. `/sys/request` 관련 프로시저·API는 변경하지 않았다.

## 프로젝트 패턴과 한글 자료형

현재 DB의 `SP_SYS_CD_INSERT`, `SP_SYS_USR_UPDATE`와 해당 Python 서비스를 비교했다. 기존 Schema / Service / Router와 이름 지정 SQL 인자, 채널 조건, `SET NOCOUNT ON`, 기존 파일 구조를 유지한다. 새 공통 모듈은 만들지 않았다. 유사 프로시저에서도 VARCHAR 문자열을 사용하며, 현 notice INSERT는 이미 NVARCHAR 입력을 받는다.

실측 DB 및 제목·내용·파일명 컬럼 collation은 `Korean_Wansung_CI_AS`, 코드페이지 949이다. 현재 테이블은 `TIT_DESC VARCHAR(100)`, `SUBJ_DESC TEXT`, `FILE_NM VARCHAR(500)`이다. `TEXT`의 메타데이터 `max_length=16`은 내용 16바이트 제한을 의미하지 않는다.

읽기 전용 `SELECT CAST` 표본:

| 입력 | VARCHAR 변환 후 | 판단 |
|---|---|---|
| `한글 제목 및 내용 검증 가나다` | 동일 | 한글 표본 유지, 29바이트 |
| `A/C 공지사항 게시판` | 동일 | 한글 표본 유지, 19바이트 |
| `한글😀` | `한글??` | 표현 불가 문자 손실 확인 |

따라서 기존 UPDATE의 VARCHAR/TEXT가 현재 코드페이지에서 일반 한글을 무조건 손상시킨다고 판단하지 않는다. 입력 단계의 비유니코드 변환과 TEXT 매개변수를 줄이고 INSERT와 일치시키기 위해 **UPDATE의 입력만 `NVARCHAR(200)`, `NVARCHAR(MAX)`로 수정**했다. 테이블 자료형은 변경하지 않았으므로 이모지·코드페이지 밖 문자 보존은 여전히 보장하지 않는다. 모든 유니코드 보존이 필요하면 A/B/C 공유 테이블과 기존 요청 프로시저까지 포함하는 별도 이관 설계가 필요하다.

제목 테이블 한도는 **100바이트**이며 프로시저 입력 200자와 다르다. 일반 완성형 한글만 입력하면 약 50자 한도이고 영문 혼합 시 달라진다. API는 기존처럼 별도 바이트 길이 검증을 하지 않으므로 긴 제목은 저장 오류 위험이 남는다. 이번 작업에서는 공유 테이블·B 계약을 바꾸지 않았다. 실제 저장은 아직 테스트하지 않았으며 SELECT 변환 성공을 저장 성공으로 보고하지 않는다.

Microsoft 문서는 VARCHAR가 collation 코드페이지에 의존하며 문자 변환 손실이 보고되지 않을 수 있음을 설명한다. 참고: [char and varchar](https://learn.microsoft.com/en-us/sql/t-sql/data-types/char-and-varchar-transact-sql?view=sql-server-ver17), [Collation and Unicode Support](https://learn.microsoft.com/en-us/sql/relational-databases/collations/collation-and-unicode-support/).

## 날짜 정책과 실제 SELECT 비교

기존 목록은 `CRE_DT >= @FM_DT` / 종료일 다음 날 미만 조건이어서 NULL 경계가 있으면 결과가 없다. 변경안은 각 조건을 `@날짜 IS NULL OR 기존 조건`으로 감쌌다.

- 날짜 둘 다 생략: 해당 채널·유형의 전체 기간.
- 시작일만 전달: 시작일 00:00 이상.
- 종료일만 전달: 종료일 다음 날 00:00 미만.
- 둘 다 전달: 기존과 동일한 날짜 범위.
- 시작일 > 종료일: Router에서 422. 이름 `fm_dt` / `to_dt`와 선택 입력 형식 유지.

현재 데이터에 새 조건과 기존 조건을 **직접 SELECT로만** 비교했다. 변경 프로시저를 실행한 결과는 아니다.

| 유형·기간 | 기존 조건 | 새 조건 |
|---|---:|---:|
| A, 양쪽 생략 | 0 | 25 |
| A, 2026-10-01부터 | 0 | 16 |
| A, 2026-10-23까지 | 0 | 25 |
| A, 2026-10-01~23 | 16 | 16 |
| C, 위 4가지 각각 | 0 | 0 |

현재 실제 C 데이터는 없어서 C 저장·조회 연동 성공은 미확인이다. 기존 SQL 정렬/RN을 유지하고 페이징은 추가하지 않았다. 전체 기간은 데이터 증가 시 응답량·실행계획을 점검해야 한다. 날짜 매개변수의 기존 SQL DATETIME 범위와 극단값(9999-12-31의 종료일 다음 날 계산 등) 제약은 남는다.

## 8개 프로시저 영향과 충돌 검증

| 대상 | A/C 영향 | B 영향 |
|---|---|---|
| `SP_SYS_NTC_INSERT` | 선택 `@NTC_CD` 기본 A. A/C만 등록 | notice 등록은 B 거부, request INSERT 변경 없음 |
| `SP_SYS_NTC_DETAIL` | 채널·유형·번호·순번 1로 조회 | notice 경로에서 B 접근 차단 |
| `SP_SYS_NTC_UPDATE` | 정확한 유형만 갱신. 유형 변경 없음. NVARCHAR 입력, 영향 행 수 반환 | 기존 유형 필터 누락 보완으로 notice에서 B 갱신 차단. request UPDATE 변경 없음 |
| `SP_SYS_NTC_DELETE` | A 고정을 A/C 정확한 유형으로 확장. 영향 행 수 반환 | B 삭제 불가 |
| `SP_SYS_NTC_FILE_UPDATE` | 기존 공통 기능에 C 허용 추가 | B 허용·키·트랜잭션 유지 |
| `SP_SYS_NTC_FILE_DELETE` | 동일 | 동일 |
| `SP_SYS_NTC_FILE_DOWNLOAD` | 동일 | 동일 |
| `SP_SYS_NTC_LIST` | NULL 경계 무제한 처리. 채널·유형 필터 유지 | 별도 `SP_SYS_RQST_LIST` 변경 없음. 직접 호출 시에도 전달 유형 등호 유지 |

현재 PK는 `(NTC_NO, NTC_SEQ, NTC_CD, CHNL_CD)`이며 IDENTITY만으로 번호 전역 유일성을 가정하지 않는다. 현재 DB 조회에서 동일 채널·순번 1의 유형별 번호 중복은 0건이었지만, 향후 중복을 막는 근거로 사용하지 않는다.

Mock API 테스트를 확장해 같은 번호에 A/B/C가 모두 있는 경우 **상세·수정·삭제·파일 업로드·파일 삭제·다운로드** 각각에서 유형 생략은 409, C 명시는 C만 전달함을 확인했다. PUT의 확인값은 body `ntcCd`, 나머지는 query `ntcCd`이다. 다른 유형/채널 대상은 404이고 프로시저 호출까지 진행하지 않는다. SQLite에서 실제 대상 SELECT의 채널·순번 필터도 확인했다. 첨부 링크는 `?ntcCd=<실제 유형>`을 포함한다. 실제 DB 충돌 fixture 테스트는 준비만 했다.

기존 B 목록·등록·파일 바인딩 회귀 테스트를 유지했다. 기존 JWT 인증과 아직 미구현인 작성자/관리자 제한 상태도 유지했다.

## 원본 백업·복구 일치

읽기 전용 재점검에서 현재 notice/request 정의는 이전 `docs/sys_notice_db.json`과 모두 같았다. 현재 활성/비활성 트리거도 0개였다.

원본 백업: `sql/backups/sys_notice_before_board_c_20261023/`. notice 8개, request 5개, 비교용 2개 정의를 DB가 반환한 문자열 그대로 UTF-8 바이트로 저장했다. 기존 파일과 다른 내용이면 점검 스크립트가 덮어쓰기를 거부한다. 파일별 SHA-256과 `ANSI_NULLS`/`QUOTED_IDENTIFIER` 설정은 `docs/sys_notice_final_review_db.json`에 기록했다. 현재 두 설정은 모두 ON이며 적용·복구 스크립트도 ON으로 명시했다.

최초 복구안 7개는 CREATE→ALTER 및 줄바꿈/빈 줄 정리 외에 원본과 같았다. 날짜 변경 후 LIST를 추가한 최종 복구안 **8개도 모두 일치**했다. 복구안은 DB 정의의 포맷 정리본이며, 원문 바이트 보존은 별도 백업 파일로 검증한다. 자동 테스트에서 원문·SHA-256 일치도 확인한다.

복구 시 이전 Python과 DB 정의를 함께 되돌려야 한다. 복구 SQL은 C 데이터를 지우지 않지만 이전 API가 C를 지원하지 않으며, 이전 UPDATE는 유형 필터가 없는 원래 동작으로 돌아간다. 복구 전에 이 동작을 검토한다. 배포 직전에도 원본 정의가 백업과 같은지 다시 확인해야 한다.

## 변경 파일

이번 후속 검토에서 수정:

- `sql/alter_sys_notice_board_c.sql`: UPDATE NVARCHAR 입력, 목록 전체 기간, 원본 모듈 SET 설정 반영.
- `sql/rollback_sys_notice_board_c.sql`: 현 원본 기반 LIST 포함 8개 복구, SET 설정 반영.
- `app/routers/sys/notice_router.py`: 날짜 설명·역전 범위 422.
- `tests/test_sys_notice_board_api.py`: 단방향 날짜, 전체 경로 충돌, 백업 검증 추가.
- `docs/sys_notice_board_api.md`: 최종 계약·개수 갱신.

신규:

- `tests/review_sys_notice_db.py`: 읽기 전용 재점검·원문 백업·복구 비교.
- `docs/sys_notice_final_review_db.json`: 실제 조회 결과·해시·일치 증거.
- `sql/backups/sys_notice_before_board_c_20261023/*.sql`: 원본 15개.
- `sql/test_sys_notice_board_c_rollback.sql`: 승인 후 실행용 SQL 통합 테스트 초안.
- `docs/sys_notice_board_final_review.md`: 이 보고서와 실행 절차.

## 적용 후 통합 검증 절차

1. 별도 승인된 테스트 복제 DB(이름 KSTD)에서 먼저 진행한다. 서버·DB·접속 계정을 확인한다. 운영에서 실행할 경우 별도의 적용 및 테스트 승인이 필요하다.
2. `tests/review_sys_notice_db.py`로 현재 정의·트리거·원본 해시를 재확인한다. 기존 백업과 다르면 덮어쓰기·적용하지 말고 차이를 재검토한다. 현재 baseline 점검 도구이므로 배포 이후 원본과 다르다는 결과는 정상이며, 배포 후 새 백업으로 무심코 덮어쓰지 않는다.
3. SQL 변경안 8개와 Python을 함께 배포한다. SQL은 GO 단위이므로 실행 도구에서 첫 오류 즉시 중단하도록 설정하고, 부분 적용 시 원본 복구 여부를 판단한다. 적용된 파라미터·유형 조건·SET 설정·request 5개 정의 불변을 확인한다.
4. `sql/test_sys_notice_board_c_rollback.sql`을 전용 SSMS 연결에서 검토한다. 기본값 `@APPROVED_ROLLBACK_TEST=0`이면 쓰기 없이 RETURN한다. 별도 테스트 승인 뒤에만 1로 바꿔 실행한다. 자동 테스트 검색에서는 실행하지 않는다.
5. 이 SQL은 A 기본 등록·C 등록, 긴 한글 본문, A/C 수정, 같은 번호 A/B/C와 순번 2 fixture, 상세, 첨부 업로드/교체/다운로드/삭제, 날짜 없는 C 목록, 타 채널 차단, A/C 삭제와 B/순번 2 보존을 확인한다. 모든 테스트 행은 새로 할당된 번호에 한정한다. 테이블에 활성 트리거가 있거나 기존 번호 충돌이 발견되면 중단한다. 기존 B 프로시저를 수정하지 않는다.
6. 최외부 트랜잭션이 유지되는지 확인하고 성공·실패 모두 ROLLBACK한다. **IDENTITY 할당은 롤백되지 않으므로 정상 등록 테스트 두 건은 번호 공백을 남긴다.** DBCC 재시드로 원복하지 않는다. 충돌 fixture의 `IDENTITY_INSERT` 권한이 없으면 임의로 권한을 확대하지 말고 복제 환경 담당자와 조정한다. SQL 초안은 아직 SQL Server에서 실행·컴파일 검증하지 않았다.
7. 성공 결과의 `a_number`, `c_number`, `marker`를 기록하고 **다른 연결**에서 해당 번호 0건을 확인한다. 출력 `ROLLBACK_OK`와 트랜잭션 종료 상태를 함께 보관한다. 보상 DELETE는 사용하지 않는다.
8. API 검증은 동일 연결에 `Session(bind=connection, join_transaction_mode='rollback_only')`를 바인딩한 TestClient 방식으로 수행한다. 기존 `tests/verify_qlt_jaju_write_rollback.py`의 연결 commit 금지 가드·SPID/@@TRANCOUNT/XACT_STATE 확인 패턴을 재사용할 수 있다. 인증 override는 채널 `C250915-SY`, 기존 승인 사용자로 한정한다. SQL 초안은 `SY` 사용자가 없으면 쓰기 전에 중단하므로 실제 사용자 존재·이름 매핑을 확인하고 필요하면 초안 전체의 테스트 사용자와 override를 일치시킨다. Python 서비스의 commit이 외부 commit으로 전파되지 않음을 쓰기 전에 확인한다. 단순 HTTP 요청 후 별도 연결에서 ROLLBACK하면 이미 확정된 쓰기를 취소할 수 없다.
9. API 시나리오는 A/C POST→PUT→상세→파일 POST 2회→download 바이트 확인→파일 DELETE→게시글 DELETE이다. 중복 fixture에서는 ntcCd 생략 409·명시 C만 처리·B와 타 채널 404를 확인한다. 날짜 미전달/양쪽/한쪽 및 기존 `/sys/request` 목록·상세·파일도 회귀 확인한다. 실제 토큰·배포 서버 검증은 승인된 폐기 가능한 복제 환경에서 별도로 수행한다.

## 자동 검증과 남은 위험

최종 신규 notice 테스트 **22개 성공 / 0개 실패**, 전체 **228개 성공 / 0개 실패**. 기존 206개를 포함한다. 날짜·충돌·백업 검증은 subcase 개수를 부풀리지 않았다. 실행 명령은 기존 API 보고서와 동일하다.

남은 검증은 실제 SQL ALTER 컴파일·적용, 실제 A/C 저장·첨부 통합 흐름, 실제 인증·배포 서버 경로이다. 공유 테이블의 비유니코드 저장과 제목 100바이트, 전체 기간의 응답량, IDENTITY 번호 소모, 기존 작성자 권한 미구현, 기존 극단 날짜 제약은 별도 고려사항으로 남긴다. 이 보고서의 SELECT 결과나 자동 테스트 성공이 이 항목을 해소했다는 의미는 아니다.
