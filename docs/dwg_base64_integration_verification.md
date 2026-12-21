# 도면관리 Base64 실제 KSTD 통합 검증 — 사전 점검 및 승인 대기

2026-10-23 / KSTD / 채널 `C250915-SY`

## 현재 결과

**실제 KSTD 연결·프로시저 계약·GET과 쓰기 없는 422 검증은 성공했다. 실제 POST 저장, PUT 교체, DELETE 및 파일 바이트 왕복 검증은 별도 롤백 범위 승인 전이므로 실행하지 않았다.** 이를 실제 쓰기 통합 성공으로 집계하지 않는다.

사용자 요청의 다음 조건에 따라 실제 쓰기 전에 아래 구체적 범위를 승인받는다.

> 실제 쓰기 테스트는 별도 승인된 복제 DB 또는 승인된 롤백 테스트 범위에서만 수행합니다.

| 구분 | 결과 |
|---|---|
| 실제 연결 | `WIN-FTAR0QLUFKD\JSS` / DB `KSTD` / 로그인 `gsdb` / DB 사용자 `dbo` |
| 최종 계약 | [기존 Base64 명세](dwg_base64_api.md)의 1번 정책 확인 |
| 프로시저 계약 | 16개 모두 Service 호출 파라미터 이름·순서 일치. 실제 타입·길이·정의 저장 |
| 대상 테이블 | 활성/비활성 트리거 모두 0, 관련 FK 0, CHECK 제약 0, IDENTITY 0 |
| 상위 데이터 | 네 유형 모두 채널 내 기존 코드 존재. 테스트 전용으로 지정된 데이터라는 의미는 아님 |
| 실제 GET | 네 유형 각각 200. 실제 SQL LIST 프로시저 4회 실행 |
| 422 검증 | 36개 통과. 파일·파일명·선택 필드 null, 잘못된 Base64, 금형 등록 필수값 누락/null |
| 자동 테스트 | **250개 성공 / 실패 0 / 오류 0 / 건너뜀 0** |
| 실제 쓰기 | **미실행**. 운영 데이터·SQL 정의·운영 코드 변경 없음 |

## 읽기 전용 사전 확인

기존 도면 Schema / Service / Router, 기존 `tests/verify_sys_notice_board_rollback.py`, 유사한 공지·첨부 Service의 연결·트랜잭션 패턴을 확인했다. 기존 URL과 파일명·경로·프로시저명을 유지했다. 신규 운영 공통 모듈을 만들지 않았다.

| 구분 | 실제 프로시저 접두사 | 테이블 | 기존 상위 참조 후보 |
|---|---|---|---|
| 품목도면 | `dbo.SP_DWG_ITM_DWG_DTL_` | `TB_CD_ITM_DWG_RVIS` | `TB_CD_ITM.ITM_CD=0001` |
| 작업표준서 | `dbo.SP_DWG_ITM_SOP_` | `TB_CD_ITM_WRK_DOC_RVIS` | `TB_CD_ITM.ITM_CD=0001` |
| 금형도면 | `dbo.SP_DWG_MOLD_DWG_` | `TB_CD_ITM_MOLD_RVIS` | `TB_PROD_MOLD_CD.MOLD_NO=M-PRS-001` |
| 설비도면 | `dbo.SP_DWG_EQ_DWG_` | `TB_CD_ITM_EQ_RVIS` | `TB_PROD_EQ.PROD_EQ_NO=CUT-01` |

각 접두사의 `INS`, `UPD`, `LIST`, `DEL`을 모두 확인했다. 일부 품목 프로시저의 정의 문자열에는 과거 `SP_MAN_*` 이름이 남아 있지만, 실제 카탈로그 이름과 Service 호출은 `SP_DWG_*`이다.

현재 16개 정의에는 명시적 BEGIN TRANSACTION / COMMIT / ROLLBACK, 중첩 EXEC, NEXT VALUE 구문이 없다. INSERT·UPDATE·DELETE 정의를 검토하여 각 도면 테이블만 변경하는 것을 확인했다. INSERT는 기존 `ISNULL(MAX(순번), 0) + 1`을 사용한다. 필수 감사 컬럼은 기존 프로시저가 로그인 사용자와 GETDATE()로 채운다.

KSTD에서 확인한 NOT NULL 컬럼:

- 공통: 채널·대상 코드·이력 순번·등록자·등록일·수정자. 품목·금형은 수정일도 필수.
- 품목: `DWG_NM` 필수.
- 금형: `MOLD_NM`, `MOLD_FILE_NM`, `MOLD_RMK`, `DELT_FLG` 필수.
- 파일 본문 네 컬럼은 모두 NULL 가능한 `VARBINARY(MAX)`.

실제 전체 컬럼, 파라미터 타입·길이, 프로시저 정의, FK·트리거·CHECK 결과는 [사전 증거 JSON](dwg_base64_integration_preflight.json)에 저장했다. 상위 데이터는 조회만 했으며 새 상위 코드를 만들거나 기존 상위 행을 변경하지 않았다.

## 트랜잭션 보존 리허설

도면 Service는 SQLAlchemy의 `Session.commit()` 대신 `db.connection().connection.commit()`으로 **DBAPI commit을 직접 호출**한다. 따라서 게시판 검증기의 SQLAlchemy commit 이벤트 차단만 복사하면 외부 트랜잭션을 보호할 수 없다.

기존 명시적 외부 BEGIN과 `Session(bind=connection, join_transaction_mode='rollback_only')`, 인증·DB 의존성 교체 패턴을 재사용했다. 테스트 실행기 안에서만 DBAPI 연결·커서를 감싸 실제 SQL은 같은 물리 연결로 전달하고, Service의 commit은 전달하지 않도록 보완했다. 예기치 않은 Service rollback은 전체 검증을 중단하고 최외부 finally에서 실제 rollback한다. 운영 Service는 변경하지 않았다.

리허설에서 쓰기 허용값은 false다. 쓰기 프로시저와 허용되지 않은 SQL은 드라이버에 전달하기 전에 차단한다. 매 SQL·HTTP 전후 트랜잭션 상태를 확인한다. 실제 로그인 의존성은 `chnlCd=C250915-SY`, `usrId=SY`로 대체했으므로 실제 토큰 발급·로그인 세션·배포 서버 검증은 아니다.

| 리허설 근거 | 결과 |
|---|---|
| 실제 요청 | **40개: 200 GET 4개 + 예상한 422 36개** |
| 실제 프로시저 | LIST만 4회. INS / UPD / DEL 0회 |
| 연결 | 테스트 SPID 102 / 별도 확인 SPID 103 |
| 실행 중 상태 | `@@TRANCOUNT=2`, `XACT_STATE()=1` 유지 |
| commit 탐지 | Session.commit 보존 확인 + DBAPI commit 1회 차단 리허설 |
| 최종 rollback 후 | `@@TRANCOUNT=0`, `XACT_STATE()=0` |
| 신규 행 | 생성 0건 / 최외부 rollback 직전 0건 / 별도 연결 잔여 각 유형 0건 |
| 기존 데이터 | 감시한 8개 테이블의 모든 컬럼을 포함한 전체 데이터 SHA-256 불변 |
| SQL 정의 | 16개 문자열 불변 |

테스트 물리 연결을 유지한 상태에서 별도 NullPool 연결을 열어 재사용을 막고 다른 SPID에서 확인했다. 전체 데이터 해시는 각 행의 모든 컬럼·파일 바이트를 포함한 행 해시를 정렬해 계산했다. 대상은 도면 4개 테이블, 상위 3개 테이블, `TB_SYS_NTC`이다. `TB_SYS_NTC` 전체 45행도 불변이다. 이 결과는 **쓰기 없는 리허설의 불변성**이며 승인 후 쓰기 rollback 결과와 구분한다.

파일 null 422, 다른 선택 필드 null 422와 잘못된 Base64 422는 DB 호출 없이 거부되는 것을 확인했다. 금형 등록의 네 필수 입력 각각에 대해 누락·null 8건이 422였다. 실제 금형 INSERT로 NOT NULL 제약을 검증한 결과는 아직 없다.

## 실제 쓰기 결과 — 아직 실행하지 않음

| 유형 | POST / GET 파일 왕복 | PUT 교체·유지 | DELETE | 저장·응답 SHA-256 |
|---|---|---|---|---|
| 품목도면 | 승인 대기 | 승인 대기 | 승인 대기 | 미측정 |
| 작업표준서 | 승인 대기 | 승인 대기 | 승인 대기 | 미측정 |
| 금형도면 | 승인 대기 | 승인 대기 | 승인 대기 | 미측정 |
| 설비도면 | 승인 대기 | 승인 대기 | 승인 대기 | 미측정 |

승인 후 사용할 세 fixture의 원본 해시는 리허설 JSON의 `fixtures`에 저장했다. PDF 서명과 비 UTF-8 바이트, 실제 1×1 PNG 데이터, DWG 서명과 0~255 임의 바이트를 사용한다. 파일 전송 무결성 검증용이며 PDF/DWG 문서 파서·뷰어 검증용은 아니다. 아직 이 바이트를 실제 DB에 저장하지 않았으므로 저장 전후 해시 일치를 주장하지 않는다.

## 승인 요청 범위

복제 DB 연결 정보가 주어지지 않았으므로 다음 KSTD 롤백 범위를 제안한다.

1. 채널 `C250915-SY`, 사용자 `SY`, 위 기존 상위 코드 세 개는 **참조만** 한다.
2. 도면 네 테이블에 **각 3행, 최대 12개 신규 테스트 행만** POST한다. 기존 행의 UPDATE·DELETE는 실행기에서 차단한다.
3. 유형마다 PDF·PNG·DWG 바이트를 POST→GET으로 비교한다. 직접 DB SELECT의 파일 바이트와 API 디코딩 바이트를 원본과 비교하고 세 SHA-256을 기록한다.
4. 각 신규 행에서 파일 교체·조회, 파일 생략 유지, 파일명만 변경, 선택 필드 전체 생략 유지 PUT을 확인한다. 422 거부도 재확인한다.
5. 유형마다 신규 2행만 기존 DELETE로 삭제하고 실제 소실을 확인한다. **나머지 각 1행, 총 4행을 남겨 최외부 ROLLBACK 자체가 행을 제거함을 검증**한다.
6. 예상 HTTP 검증은 **172개**다. 정상 200 사례와 기대한 422를 별도 기록한다. 실제 프로시저는 원본 그대로 사용한다.
7. 모든 Service commit을 차단하고 동일 연결·외부 트랜잭션을 유지한다. 프로시저·트리거·FK·상위 데이터 조건이 바뀌면 중단한다. 예외 시에도 실제 rollback 후 별도 연결 잔여 0건과 8개 테이블 해시·정의 불변을 확인한다.
8. DDL·기존 데이터 수정·보상 DELETE·DBCC 재시드·상위 데이터 생성은 하지 않는다.

트랜잭션 보존 리허설은 성공했지만, **실제 DML이 포함된 트랜잭션 보존은 위 승인을 받은 후 확인**한다. `--execute-api`는 이 대화에서 별도로 승인받은 뒤에만 실행한다.

```powershell
# 읽기 전용 사전 확인
.\.venv\Scripts\python.exe -B tests/verify_dwg_base64_rollback.py
# 쓰기 금지 GET/422 + 외부 트랜잭션 리허설
.\.venv\Scripts\python.exe -B tests/verify_dwg_base64_rollback.py --rehearse
# 아래 명령은 제안 범위가 별도로 승인된 후에만 실행
.\.venv\Scripts\python.exe -B tests/verify_dwg_base64_rollback.py --execute-api --approved-rollback-scope "C250915-SY:12-new-drawing-rows"
```

## 자동 테스트와 변경 파일

전체 `test_*.py`는 기존 245개와 신규 commit/SQL 범위 차단 테스트 5개를 합쳐 **250개 통과**했다. 실제 DB 쓰기 검증은 이 숫자에 포함하지 않는다. 실행 환경은 기존 검증과 같이 `.venv` Python에 이미 설치된 Anaconda httpx 검색 경로를 추가했다. 패키지 설치·requirements 수정은 하지 않았다.

| 추가 파일 | 용도 |
|---|---|
| `tests/verify_dwg_base64_rollback.py` | 기본 읽기 전용 사전 확인, 쓰기 금지 리허설, 별도 승인용 롤백 실행기. 자동 발견에서 제외 |
| `tests/test_dwg_rollback_guard.py` | commit 위임 차단, 예외 rollback 중단, 읽기 전용 쓰기 거부, 신규 행만 DELETE, 미검토 SQL 차단 |
| `docs/dwg_base64_integration_preflight.json` | 실제 KSTD 정의·메타데이터·상위 코드·기존 전체 데이터 해시 |
| `docs/dwg_base64_integration_rehearsal.json` | 40개 요청, 연결 상태, commit 탐지, 잔여·해시 증거 |
| `docs/dwg_base64_integration_automated_tests.json` | 250개 자동 테스트 결과 |
| 이 문서 | 사전 결과·미실행 범위·구체적인 승인 요청 |

기존 Base64 보고서에는 이 후속 보고서 링크만 추가한다. 이번 통합 검증 준비에서 운영 Schema / Service / Router 및 SQL은 변경하지 않았다. 기존 A/B 게시판을 포함한 업무 회귀 테스트가 통과했고 실제 notice 데이터 해시도 같지만, 실제 도면 쓰기 후 다른 업무 영향 여부는 승인 후 결과로 별도 보고해야 한다.

## 배포 서버 확인 및 프론트 안내

배포 후 실제 토큰·로그인 세션, 프록시의 JSON body 크기 제한·타임아웃, PDF·이미지 미리보기와 DWG 뷰어, 네트워크 업로드·다운로드를 별도로 확인해야 한다. 이번 검증은 TestClient와 실제 KSTD 연결이며 배포 서버 HTTP 검증은 아니다.

프론트 계약은 기존 [한·영 API 명세](dwg_base64_api.md#7-프론트-개발자-전달용)를 유지한다. 네 파일 필드는 `application/json`의 표준 Base64 문자열이다. PUT 생략은 유지, 유효한 Base64는 교체, 파일·파일명·기타 선택 필드의 명시적 null은 422다. GET Base64를 바이트로 디코딩해 Blob으로 사용한다. 금형 등록 필수 입력과 `moldNo → mold_no`, `prodEqNo → prod_eq_no` 연결도 유지한다. **현재 프론트에 전달할 검증 상태는 “실제 GET·검증 거부와 자동 테스트 통과, 실제 파일 저장 왕복은 롤백 범위 승인 대기”다.**
