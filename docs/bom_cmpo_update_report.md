# BOM 디테일 자품번 변경 작업 보고

작업일: 2026-10-20. 대상 DB: KSTD.

## 변경 파일과 API

- `app/schemas/cd/bom_upd_schema.py`: 선택 필드 `newCmpoCd: str | None = None`, 최대 50자, 빈 문자열 및 공백만 있는 값 거부. Swagger 설명과 전체 요청 예시 추가.
- `app/services/cd/bom_upd_service.py`: `newCmpoCd` → `@NEW_CMPO_CD` 매핑. 기존 `cmpoCd` → `@CMPO_CD` 매핑 유지. SQL 실행·결과 조회·커밋 실패 시 롤백. 성공 결과만 커밋.
- `sql/SP_CD_BOM_UPDATE.sql`: 기존 프로시저 ALTER 스크립트.
- `sql/SP_CD_BOM_UPDATE.rollback.sql`: 적용 직전 KSTD 프로시저 원본을 보관한 복구 스크립트.
- `tests/test_bom_upd_api.py`: API 및 Swagger 테스트 11개.
- `tests/check_bom_update_db.py`: 명시적으로 실행하는 KSTD 통합 테스트. 모든 DDL·테스트 데이터는 finally에서 롤백.

기존 BOM 수정 및 등록 Schema/Service/Router를 먼저 확인했다. `PUT /cd/bom`, Router, 응답 `result/message`, 기존 수정 필드와 날짜 처리, 사용자 기반 채널·사용자 ID 전달 방식을 유지했다. 프론트엔드의 채널 입력을 사용하지 않는다. 등록·삭제·조회 API와 프론트엔드는 변경하지 않았다.

Swagger 예시는 `assyCd=ASSY-001`, `cmpoCd=PART-001`, `assySeq=1`, `newCmpoCd=PART-002`와 기존 수정 필드를 포함한다. `newCmpoCd` 누락·null은 기존 자품번을 유지하며 동일 품번도 기존 수정 처리를 수행한다.

## 실제 KSTD 스키마 확인과 SQL 처리

- `dbo.TB_PROD_BOM.CMPO_CD`: `VARCHAR(50)`. 신규 인자를 기존 18개 인자 뒤 19번째에 `@NEW_CMPO_CD VARCHAR(50) = NULL`로 추가했다. 기존 위치 기반·명명 기반 호출 모두 호환된다.
- 실제 PK `XPKTB_PROD_BOM`: `CHNL_CD, CMPO_CD, ROUT_ITM_CD, ASSY_CD`. `ASSY_SEQ`는 PK에 포함되지 않는다.
- 변경 전 `CHNL_CD + ASSY_CD + CMPO_CD + ASSY_SEQ` 조건을 존재 확인과 UPDATE에 그대로 사용한다. 잠금 조회 결과가 0행이면 기존 `RESULT=-1`, 2행 이상이면 오류로 차단한다.
- 신규 자품번이 기존과 다르면 같은 채널의 `TB_CD_ITM.ITM_CD` 존재 여부 및 `DELT_FLG <> 'Y'`를 검증한다. null 플래그는 사용 가능으로 처리한다. 기존 등록·수정 프로시저와 BOM 트리거에는 품목분류·모자품번 구성 검증 규칙이 없으므로 임의의 분류 제한이나 자기 참조 제한을 추가하지 않았다.
- 실제 PK 전체와 수정 후 `ROUT_ITM_CD`를 사용해 중복 검사한다. 같은 모품번·자품번이라도 공정품번이 다르면 허용한다. 실제 PK도 최종 충돌을 차단한다.
- 기존 모든 SET 컬럼 및 `ROUT_ITM_CD = @ROUT_CD + '-' + @ASSY_CD` 계산을 유지하고 `CMPO_CD = ISNULL(@NEW_CMPO_CD, @CMPO_CD)`를 추가했다.
- 트랜잭션 및 중첩 호출용 저장점을 사용한다. 대상·중복 조회에 `UPDLOCK, HOLDLOCK`을 적용하고 UPDATE 영향 행 수가 1인지 확인한다. SQL 오류는 THROW로 전달하며 API 서비스에서 롤백한다. 사용 불가능 상태의 외부 트랜잭션은 호출자가 전체 롤백해야 한다.

## 트리거 및 참조 관계

KSTD의 `TRG_TB_PROD_BOM_ITM_CHK`는 존재하지 않는다. BOM 테이블 트리거는 `IUD_TB_PROD_BOM`, `TRI_INS_TB_PROD_BOM`, `TRI_UPD_TB_PROD_BOM`이며 모두 기존부터 비활성 상태다. 해당 상태는 변경하지 않았다. 테이블을 참조하거나 테이블이 참조하는 FK는 없다.

기존 트리거 원문에는 품목마스터·중량 테이블 연계가 있으나 현재 비활성이다. MRP, BOM 전개 함수, 작업지시 및 재고 관련 객체 등 테이블 참조 객체 목록도 확인했다. 이들 전체 업무 동작이나 동적 SQL·외부 시스템 참조까지 검증한 것은 아니다. 트리거를 추후 활성화할 경우 별도 검증이 필요하다.

## 검증 결과와 적용

- 신규 API 테스트: **11/11 통과**. 누락/null/동일/다른 값 매핑, 채널 인증 정보, 빈 값·길이 제한, 존재하지 않는 행 응답, DB·커밋·무결과 오류 롤백, Swagger 검증.
- 실제 KSTD 롤백 통합 검증: **12/12 통과**. 기존 18개 인자 호출, null/동일 값, 미존재 원래 키, 빈 값·공백, 미등록/미사용 품번, 실제 PK 충돌, 공정이 다른 중복 자품번 허용, 정상 변경, 기존 수정 필드, 이전 키 제거 확인.
- 전체 `test_*.py` 회귀 테스트: **114/114 통과**. 위 신규 API 테스트 11개를 포함한다. DB 검증은 별도이므로 합계 126개 검증이 통과했다.
- 실행 환경: `.venv`에는 `httpx`가 없고 기본 Python에는 `python-multipart`가 없어, 전체 테스트는 `.venv` Python의 검색 경로 끝에 기본 Python의 site-packages를 추가해 실행했다. 의존성 파일이나 설치 환경은 변경하지 않았다.
- KSTD에 프로시저 **영구 적용 완료**. 적용 후 신규 인자가 19번째 `varchar(50)`인지 확인했다. Python 변경은 로컬 코드에 반영했으며 실행 서버 재시작·배포는 수행하지 않았다.
- 실제 DB 테스트에는 UUID 기반 별도 채널 데이터만 사용했고 프로시저 임시 변경까지 전체 롤백했다. 영구 적용 단계에서는 프로시저 DDL만 수행했으며 운영 BOM 행은 변경하지 않았다.

남은 검증 범위: 실제 활성 트리거의 오류 주입 테스트, HTTP 상세 조회를 통한 변경 후 확인, 동시 세션 경합 테스트, MRP·작업지시 등 후속 업무 종단 검증은 수행하지 않았다. SQL에서 변경 후 새 키와 이전 키를 직접 확인했으며 API 오류 롤백은 모의 DB 테스트로 확인했다.

## 재현 명령

```powershell
python -m unittest tests.test_bom_upd_api -v
# 실제 KSTD 접속 필요. 임시 DDL과 테스트 데이터는 전부 롤백됨.
& .venv/Scripts/python.exe -m tests.check_bom_update_db
```

복구 SQL을 적용할 경우 `newCmpoCd` 인자를 전달하는 Python 변경도 함께 되돌려야 한다.
