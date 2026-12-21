# 자재청구 의뢰등록 — 1차 조사 및 API·프로시저 계약 제안

> 이 문서는 1차 조사 당시의 기록이다. 이후 실제 DB 확인과 9개 API 구현을 완료했다. 현재 계약·검증 결과는 `docs/comm_item_request_api_report.md` 및 Swagger를 기준으로 한다. 아래의 미확인/보류 상태와 6개 프로시저 제안은 현재 구현 계약이 아니다.

조사일: 2026-10-28 (Asia/Seoul). 대상: WEB MES / KSTD.

**상태: 내부 검토용 계약안이며 확정·구현·실DB 연동 완료가 아니다.** SQL 프로시저 작성·적용, 테이블 변경, 업무 데이터 조회 및 쓰기 테스트는 수행하지 않았다. 이 문서의 신규 프로시저명·파라미터·응답 별칭·업무 정책은 모두 제안이다. 실제 테이블 형식과 아래 의사결정 사항을 내부 담당자가 확인한 뒤 3차 구현에 착수한다.

## 1. 조사 결과와 증거 범위

| 항목 | 확인 결과 | 근거 및 한계 |
|---|---|---|
| 동일 테이블 사용 API | 저장소에서 미발견 | `app`, `metadata`, `sql`, `docs`에서 `TB_COMM_ITM_RQST`, `SP_COMM_ITM_RQST`, `RQST_OUT_QTY` 검색. 이번 산출물 추가 전 기준 |
| 기존 자재청구 테이블 사용 현황 | 저장소 참조 미발견, DB 사용 현황 미확인 | 동적 SQL, 다른 서버·프로그램, 암호화 모듈까지 사용하지 않는다는 뜻은 아님 |
| 기타청구서 화면/API | 해당 명칭의 구현 미발견 | 이 저장소에는 요청받은 프론트 화면이 없으므로 화면 자체 검증 불가 |
| 유사 업무 1: 구매발주 | 마스터·상세 별도 Schema / Service / Router 존재 | `app/{schemas,services,routers}/pur/pur_ord_mst_*`, `pur_ord_dtl_*`. 마스터 번호로 상세 조회, 로그인 채널 전달, DB 저장 후 commit / 예외 rollback 참고 |
| 유사 업무 2: 수금등록 | 다건 상세 JSON 단일 프로시저 호출 | `app/services/sal/clt_bil_ins_service.py`, `clt_bil_upd_service.py`. Decimal 문자열 보존, 모든 결과 소비 후 commit, 예외 rollback 참고 |
| 인증 | JWT + 로그인 세션 검증 후 채널·사용자 반환 | `app/core/dependencies.py:get_current_user`, `app/db/session.py:get_db` |
| 신규 경로 충돌 | 저장소에서 `/comm/item/request` 구현 미발견 | 신규 개발 경로로 제안 가능. 등록 시 실제 OpenAPI 중복 검사 필요 |
| 실제 DB 조사 | 접속 실패, SQLSTATE `08001` | `tests/inspect_comm_item_request_db.py` 실행 기록: `docs/comm_item_request_db.json`. 원인 상세는 미확인. 비밀정보는 기록하지 않음 |

`metadata/db_metadata.json`에는 대상 테이블과 대상 프로시저 문자열이 없다. 이는 현재 DB의 전체 카탈로그를 증명하지 않는다. `metadata/ori_db_metadata.json`은 이번 조사에서 JSON 파싱에 실패하여 근거로 사용하지 않았다.

DB 접속이 복구되면 카탈로그 전용 조사 스크립트를 다시 실행한다. 이 스크립트는 대상 컬럼·기본값·PK/인덱스·FK, 모듈 정의와 요청한 6개 객체를 SELECT로 조사하며 업무 프로시저는 실행하지 않는다. 결과가 비어도 `VIEW DEFINITION` 권한 및 암호화 여부에 따라 존재 부재를 단정할 수 없다. 접속 후 내부 담당자는 트리거, CHECK 제약, 시노님, 다른 DB 참조 및 외부 프로그램 사용도 추가 확인해야 한다.

## 2. 로그인 사용자 및 기존 조회 API 재사용

### 신원과 요청자 구분

- `CHNL_CD`: `current_user["chnlCd"]`에서만 추출한다.
- `CRE_USR_ID`, `UPD_USR_ID`: `current_user["usrId"]`에서만 추출한다. 요청자와 감사 사용자는 다를 수 있다.
- `get_current_user` 반환값은 `usrId`, `chnlCd`, `grpId`이며 사용자명·부서명을 반환하지 않는다. 사용자 ID는 토큰의 `usrId` 또는 `sub`를 사용한다.
- 주의: 현재 `LoginUser` Schema는 `usrId`, `usrN1stNm`만 정의한다. 로그인 서비스가 토큰에 그룹을 넣으려고 해도 `user_dict.get("grpId", "")`는 빈 값이 될 수 있다. refresh 경로도 그룹 claim을 보존하지 않는다. 따라서 로그인 `grpId`를 요청부서로 바로 저장하는 설계는 부적절하다. 기존 인증 코드를 이번 작업에서 변경하지 않았다.
- 요청자 `RQST_USR_ID`, 요청부서 `RQST_DEPT_ID`를 로그인 사용자로 고정할지, 대리청구를 허용할지는 미확정이다. 아래 저장 계약은 **선택 가능 모델의 제안**이며 고정 모델을 선택하면 두 요청 필드를 제거하고 서버/프로시저에서 조회해야 한다.

| 용도 | 기존 API / 프로시저 | 재사용 방법과 한계 |
|---|---|---|
| 품목 선택 | `GET /cd/item?itmGrpClssCd=...` / `SP_CD_ITM_LIST` | 응답은 배열. `itmCd`, `itmNm`, `itmSzNm`, `uomCd`, `uomNm`, `deltFlg` 활용. 품목 범위와 삭제품목 선택 제한은 내부 확정 필요 |
| 간단 품목 콤보 | `GET /cd/itm-call` / `SP_CD_ITM_CALL` | `rtnCd/rtnMsg/data` 구조, 코드·명칭·규격 제공. 현재 Schema에는 단위가 없어 이 API만으로 화면의 단위를 채울 수 없음 |
| 사용자·부서 선택 | `GET /sys/user` / `SP_SYS_USR_LIST` | `data`의 `grpId/grpNm/prntGrpId/usrId/usrN1stNm/isGroup/deltFlg` 트리를 활용. `isGroup` 값의 의미는 실제 프로시저 확인 필요. 그룹이 업무상의 요청부서와 동일한지 내부 확인 필요 |
| 선택 사용자 확인 | `GET /sys/user/{usr_id}` / `SP_SYS_USR_DTL` | 동일 로그인 채널에서 사용자 상세 조회. `data`는 일반 dict이므로 실제 반환 필드 확인 필요. `/sys/user` 결과와 함께 초기 요청자 표시 가능 |
| 일반 코드명 | `GET /sys/code/{clss_tp_cd}` / `SP_SYS_CD_CALL` | 단위·청구사유를 코드화할 경우 재사용 후보. 해당 분류코드가 무엇인지 미확정. 임의 코드값을 만들지 않음 |

프론트는 기존 사용자 목록에서 로그인 사용자 ID와 일치하는 행을 찾아 요청자·그룹을 초기 표시할 수 있다. 이를 요청부서 확정 근거로 사용하려면 그룹-부서 관계와 다중 그룹 정책을 먼저 확인한다. 저장 프로시저는 채널 내 사용자/부서/품목 존재와 사용 가능 여부를 다시 검증한다. 신규 사용자·부서·품목 조회 API 중복 개발은 현재 필요하지 않다.

## 3. 기존 채번 및 자재불출 연계

확인 가능한 채번 사례는 `sql/backup_inaud_c2_c3_before_20261009.sql`의 정입고 관련 정의와 `sql/fix_inaud_c2_c3_inspection_regular_receipt.sql`이다.

- 호출 형태: `EXEC @RTN = dbo.SP_SYS_SEQ @chnlCd = @CHNL_CD, @gu = '1', @dt = @SEQ_DT`.
- 날짜는 입출고일을 `YYYYMMDD`로 변환하며 정수 시퀀스를 프로시저 RETURN 값으로 받는다.
- 확인된 입고번호 조합은 `I` + `YYMMDD` + `-` + 4자리 시퀀스다. **자재청구번호 규칙으로 확인된 것이 아니다.**
- `SP_SYS_SEQ` 본체·현재 DB 존재·자료형·동시성 보장·분류값 목록은 확인하지 못했다. 자재청구에 `@gu='1'`을 그대로 사용하거나 신규 구분값을 임의로 추가하지 않는다.
- 내부 확정 대상: 청구 전용 구분값, 접두어·날짜·자리수·번호 길이, 날짜 기준(청구일/생성일), 채널별 초기화, 취소·롤백·재시도 시 번호 정책, 일일 초과 처리. 번호는 INS 내부에서 생성하고 응답으로 반환한다. 프론트/Python의 MAX+1 채번은 사용하지 않는다.

기존 생산불출은 `POST /inaud/igf` → `SP_INAUD_IGF_INSERT`이며 요청사원·창고·위치·품목·수량·작업지시 등의 필드를 전달한다. 현재 Schema/Service에는 `RQST_ITM_NO`와 `RQST_ITM_SEQ`가 없다. 일반 품목 입출고도 `/inaud/mast/list`, `/inaud/dtl/list`와 마스터·상세 저장 구조를 가지나 청구 테이블과의 연결은 저장소에서 확인되지 않았다.

따라서 현재 계약 그대로 청구번호와 불출을 연계할 수 있다고 보고할 수 없다. 후속 업무에서 `(CHNL_CD, RQST_ITM_NO, RQST_ITM_SEQ)`를 불출 데이터와 연결하는 방식, 누적/취소 불출수량 갱신과 잠금 정책을 별도 설계해야 한다. 이번 API는 재고 차감, 불출 생성, `RQST_OUT_QTY` 사용자 입력을 포함하지 않는다.

## 4. 신규 경로·파일명 제안

| Method / URL | 프로시저 제안 | 파일 stem |
|---|---|---|
| `GET /comm/item/request` | `dbo.SP_COMM_ITM_RQST_LIST` | `itm_rqst_list` |
| `GET /comm/item/request/detail` | `dbo.SP_COMM_ITM_RQST_DTL_LIST` | `itm_rqst_dtl_list` |
| `POST /comm/item/request` | `dbo.SP_COMM_ITM_RQST_INS` | `itm_rqst_ins` |
| `PUT /comm/item/request` | `dbo.SP_COMM_ITM_RQST_UPD` | `itm_rqst_upd` |
| `DELETE /comm/item/request` | `dbo.SP_COMM_ITM_RQST_DEL` | `itm_rqst_del` |
| `POST /comm/item/request/detail`（선택） | `dbo.SP_COMM_ITM_RQST_DTL_SAVE` | `itm_rqst_dtl_save` |

파일은 기존 계층별 패턴에 맞춰 `app/schemas/inaud/{stem}_schema.py`, `app/services/inaud/{stem}_service.py`, `app/routers/inaud/{stem}_router.py`로 제안한다. 필요 시 각 디렉터리의 `__init__.py`도 추가한다. 계약 확정 후 `app/main.py`에 라우터를 등록한다.

권장안은 POST/PUT에서 마스터와 전체 상세를 **단일 호출·단일 트랜잭션**으로 저장하는 것이다. 마스터 POST 후 상세 POST를 프론트에서 순차 호출하면 상세 실패 시 마스터만 남으므로 원자적 저장을 충족하지 못한다. 상세만 저장하는 별도 버튼이 없으면 여섯 번째 API는 생략 가능하다. 유지 시 기존 청구서의 상세만 저장하며 신규 마스터 생성 역할을 주지 않는다. 이 선택 역시 미확정이다.

## 5. 조회 API 계약 및 화면 필드 매핑 제안

목록 응답은 기존 SYS/INAUD 사례의 `{rtnCd: "OK", rtnMsg: "조회 성공", data: [...]}` 형식으로 통일하는 안이다. 조회 결과 없음은 HTTP 200 + `data: []`. 날짜·수량의 실제 null 허용 여부는 DB 형식 확인 후 Schema에 반영한다.

### 상단 조회

`GET /comm/item/request?fmDt=2026-10-01&toDt=2026-10-28&keyword=...`

| HTTP 필드 | 타입/필수 | SP 입력 | 의미 |
|---|---|---|---|
| `fmDt` | ISO date / 필수 | `@FM_DT` | 시작일 |
| `toDt` | ISO date / 필수 | `@TO_DT` | 종료일, 당일 포함 |
| `keyword` | string / 선택 | `@KEYWORD` | 공백 제거 후 빈 값은 NULL. 검색대상·와일드카드 처리는 미확정 |
| 없음 | 로그인에서 추출 | `@CHNL_CD` | 채널 격리 |

기간 시작 > 종료는 검증 오류로 처리한다. **화면의 ‘청구등록일자’가 `RQST_DT`인지 `CRE_DT`인지 반드시 확정해야 한다.** 아래는 청구일자 표시와 기간 필터를 `RQST_DT`로 맞추는 제안이며 아직 확정하지 않았다. timestamp 필터라면 종료일 다음날 미만 방식으로 하루 전체를 포함한다. 최댓값 날짜 처리도 구현 시 검증한다.

| 화면/용도 | SQL 결과 별칭 | API 필드 | 제안 타입/출처 |
|---|---|---|---|
| 순번 | `RN` | `rn` | integer, 정렬 후 ROW_NUMBER |
| 청구일자 | `RQST_DT` | `rqstDt` | ISO date, 마스터 |
| 청구번호 | `RQST_ITM_NO` | `rqstItmNo` | string, 마스터 PK |
| 요청부서 | `RQST_DEPT_NM` | `rqstDeptNm` | string/null, 부서 마스터 JOIN |
| 요청자 | `RQST_USR_NM` | `rqstUsrNm` | string/null, 사용자 마스터 JOIN |
| 수정용 코드 | `RQST_DEPT_ID` | `rqstDeptId` | string, 마스터 |
| 수정용 ID | `RQST_USR_ID` | `rqstUsrId` | string, 마스터 |

제안 정렬: 청구일자 DESC, 청구번호 DESC. 이름 JOIN은 채널까지 포함하고 명칭을 못 찾아도 청구 행을 누락하지 않도록 LEFT JOIN을 권장한다. 명칭의 현재값/등록시점값 정책은 미확정이며 제시된 테이블에는 명칭 스냅샷 컬럼이 없다.

### 하단 조회

`GET /comm/item/request/detail?rqstItmNo=<상단 선택 청구번호>`

SP 입력은 로그인 `@CHNL_CD`와 필수 `@RQST_ITM_NO`다. 상세 결과는 순번 ASC로 정렬한다.

| 화면/용도 | SQL 결과 별칭 | API 필드 | 제안 타입/출처 |
|---|---|---|---|
| 순번 | `RN` | `rn` | integer, 표시 전용 |
| 상세 식별자 | `RQST_ITM_SEQ` | `rqstItmSeq` | 정수형 값, 실제 SQL 숫자형 확인 필요 |
| 청구번호 | `RQST_ITM_NO` | `rqstItmNo` | string |
| 품번 | `RQST_ITM_CD` | `rqstItmCd` | string, 상세 |
| 품명 | `ITM_NM` | `itmNm` | string/null, 품목마스터 JOIN |
| 규격 | `ITM_SZ_NM` | `itmSzNm` | string/null, 품목마스터 JOIN |
| 청구수량 | `RQST_ITM_QTY` | `rqstItmQty` | Decimal, 상세 |
| 단위코드/단위명 | `UOM_CD` / `UOM_NM` | `uomCd` / `uomNm` | string/null, 품목·단위코드 조회 |
| 청구사유 | `RQST_ITM_RSN` | `rqstItmRsn` | string/null, 상세 |
| 요청부서 | `RQST_DEPT_ID` / `RQST_DEPT_NM` | `rqstDeptId` / `rqstDeptNm` | 마스터 및 부서 JOIN |
| 요청자 | `RQST_USR_ID` / `RQST_USR_NM` | `rqstUsrId` / `rqstUsrNm` | 마스터 및 사용자 JOIN |
| 비고 | `RQST_ITM_RMK` | `rqstItmRmk` | string/null, 상세 |
| 후속 처리 확인용 | `RQST_OUT_QTY` | `rqstOutQty` | Decimal/null, 읽기 전용 |

부서·사용자 명칭 JOIN은 `TB_SYS_GRP`, `TB_SYS_USR` 계열 후보를 기존 사용자 프로시저 정의와 대조해야 한다. 실제 부서 테이블·키를 확인하지 못했으므로 확정 JOIN SQL을 작성하지 않는다. 품목과 단위의 실제 테이블·코드 JOIN도 내부 확인 대상이다.

`rn`은 저장키가 아니다. 수정은 `rqstItmSeq`로 식별한다. 화면상 품목별 부서·요청자는 모두 마스터 값을 반복한다. 품목마다 다른 부서·요청자를 저장하려면 현재 제시된 테이블로는 지원할 수 없으며 별도 요구사항 확정이 필요하다.

## 6. 저장 API 요청·응답 제안

다음 JSON은 설명용이며 번호 `EXAMPLE-ONLY`는 실제 채번 규칙이 아니다. Decimal은 부동소수점 손실을 막기 위해 JSON 문자열 전달을 권장한다. SQL OPENJSON은 명시적 Decimal 변환과 정밀도·범위 검증이 필요하다.

신규 POST 본문（대리청구 허용 모델）:

```json
{
  "rqstDt": "2026-10-28",
  "rqstDeptId": "DEPT01",
  "rqstUsrId": "USER01",
  "details": [
    {"rqstItmCd": "ITEM01", "rqstItmQty": "2.500", "rqstItmRsn": "설비 보수", "rqstItmRmk": null},
    {"rqstItmCd": "ITEM02", "rqstItmQty": "1.000", "rqstItmRsn": "교체", "rqstItmRmk": "오후 요청"}
  ]
}
```

수정 PUT은 위 구조에 `rqstItmNo`를 추가하고, 기존 상세에 `rqstItmSeq`, 신규 상세에 `rqstItmSeq: null`을 전달하는 안이다. 신규 POST에서는 청구번호·상세순번을 받지 않고 SP가 생성한다. 상세 저장 POST는 `{rqstItmNo, details}`만 전달한다. 상세 저장의 신규 행도 순번 NULL, 기존 행은 기존 순번을 사용한다.

DELETE는 본문 없이 `?rqstItmNo=...`로 대상 식별자를 전달한다.

공통 성공 응답 제안（INS/UPD/DTL_SAVE）:

```json
{
  "rtnCd": "OK",
  "rtnMsg": "저장되었습니다.",
  "rqstItmNo": "EXAMPLE-ONLY",
  "dtlCnt": 2
}
```

저장 후 상세 GET을 재조회해 서버 부여 순번과 명칭·수량을 갱신한다. 배열 인덱스로 기존 순번을 재계산하지 않는다. DEL 성공은 `{rtnCd, rtnMsg, rqstItmNo}`를 반환한다.

채널·감사 사용자·생성수정시각·불출수량·품목명/단위명은 쓰기 요청 필드에서 제외한다. Schema는 `extra="forbid"`로 이들 필드의 임의 주입을 거부하는 안이다. 요청부서·요청자 ID를 선택 가능하게 하더라도 서버가 로그인 감사 ID를 덮어쓰지 않도록 분리한다.

## 7. 내부 SQL 담당자용 프로시저 명세 제안

### 공통 자료형과 응답 규약

현재 DB 컬럼 길이·정밀도는 확인하지 못했다. 아래 `T_*`는 **문서상의 도메인 표기이며 실제 SQL 타입이나 생성할 사용자 정의 타입이 아니다.** 최종 SQL 작성 전 컬럼 정의를 제공받아 모든 위치의 타입/길이/정밀도/null 허용을 동일하게 확정한다.

| 표기 | 대응 컬럼/권장 방향 | 현재 확정 상태 |
|---|---|---|
| `T_CHANNEL` | `TB_COMM_ITM_RQST.CHNL_CD`와 동일 | 기존 API에 VARCHAR(50) 사례가 있으나 대상 길이 미확인 |
| `T_NO` | `RQST_ITM_NO`와 동일 문자열형 | 길이·채번 포맷 미확인 |
| `T_DEPT` | `RQST_DEPT_ID` 및 부서키와 호환 | 부서 식별체계/길이 미확인 |
| `T_USER` | `RQST_USR_ID`, `CRE_USR_ID`, `UPD_USR_ID` 각각의 컬럼과 호환 | 기존 업무에 VARCHAR(20)/50 사례가 있어 임의 통일 금지 |
| `T_ITEM` | 상세 `RQST_ITM_CD`와 품목키 호환 | 길이 미확인 |
| `T_SEQ` | `RQST_ITM_SEQ`와 동일, API에서는 정수형 값 | SQL 형식·최대값 미확인 |
| `T_QTY` | `RQST_ITM_QTY`와 동일 Decimal(p,s) | p,s 미확인. float 사용하지 않음 |
| `T_OUT_QTY` | `RQST_OUT_QTY`와 동일 Decimal(p,s) | p,s 및 기존 NULL 의미 미확인 |
| `T_RSN` / `T_RMK` | `RQST_ITM_RSN` / `RQST_ITM_RMK`와 동일 | 길이·유니코드 지원·사유 코드 여부 미확인 |
| `T_DATE` | HTTP date, SQL은 DATE 제안 | 실제 `RQST_DT`에 시각 의미가 있는지 확인 필요 |
| `T_KEYWORD` | NVARCHAR(200) 제안 | 검색 대상과 길이 최종 확인 필요 |

저장 프로시저의 성공 결과는 단일 SELECT 결과셋 1행이다. `RTN_CD='OK'`, `RTN_MSG`(한글 문자열), `RQST_ITM_NO`(T_NO)를 공통 반환하고 INS/UPD/DTL_SAVE는 저장 후 전체 상세 개수 `DTL_CNT`(INT)를 추가한다. SQL OUTPUT 파라미터는 사용하지 않는 안이다. 기존 `SP_SYS_SEQ`의 RETURN 정수와 API 프로시저의 SELECT 결과를 혼동하지 않는다.

조회 프로시저는 5절의 행 결과셋만 반환하고 API가 `rtnCd/rtnMsg/data`를 감싼다. `SET NOCOUNT ON` 사용을 요청한다. 내부 업무 오류는 THROW를 제안하며, 오류번호·문구와 HTTP 매핑은 별도 합의한다. 결과 누락·잘못된 성공코드를 API가 성공으로 처리하지 않는다.

### A. `dbo.SP_COMM_ITM_RQST_LIST`

- IN: `@CHNL_CD T_CHANNEL` 필수, `@FM_DT DATE` 필수, `@TO_DT DATE` 필수, `@KEYWORD T_KEYWORD = NULL`.
- OUT: 5절 상단의 `RN, RQST_DT, RQST_ITM_NO, RQST_DEPT_ID, RQST_DEPT_NM, RQST_USR_ID, RQST_USR_NM`.
- 한 청구번호당 1행. 검색·필터·정렬·순번은 SQL에서 수행. 상세 JOIN 때문에 중복 마스터 행이 생기지 않도록 한다.
- 검색 후보: 청구번호, 부서명, 요청자명. 품번/품명 포함 여부, 부분일치와 `%/_` 처리, 페이징 필요 여부는 미확정.
- 데이터 변경 및 채번 호출 금지.

### B. `dbo.SP_COMM_ITM_RQST_DTL_LIST`

- IN: `@CHNL_CD T_CHANNEL` 필수, `@RQST_ITM_NO T_NO` 필수.
- OUT: 5절 하단의 전체 별칭. 마스터의 채널·번호와 상세의 채널·번호를 함께 JOIN.
- 품목 순번 ASC. 없는 번호/빈 상세는 제안상 0행. 존재하지 않는 번호를 404로 구분할 필요가 있으면 별도 상태 규약 확정 필요.
- `RQST_OUT_QTY`는 실제값을 읽기만 한다. NULL을 임의로 0 변환하지 않고 기존 데이터 의미 확인 후 확정한다.

### C. `dbo.SP_COMM_ITM_RQST_INS`

- IN: `@CHNL_CD T_CHANNEL`, `@RQST_DT T_DATE`, `@RQST_DEPT_ID T_DEPT`, `@RQST_USR_ID T_USER`, `@DETAIL_JSON NVARCHAR(MAX)`, `@CRE_USR_ID T_USER`, `@UPD_USR_ID T_USER` 모두 필수 제안.
- `@CHNL_CD`, 두 감사 ID는 인증값. 신규 요청에는 청구번호 입력 파라미터 없음.
- `@DETAIL_JSON`: 6절 신규 `details` 배열을 그대로 직렬화한 JSON. 허용 키는 `rqstItmCd`, `rqstItmQty`, `rqstItmRsn`, `rqstItmRmk`. 숫자 문자열을 T_QTY로 정확히 변환.
- 처리: 채널/요청자/부서/품목 검증 → 청구번호 채번 → 마스터 1건 → 상세 N건 → 결과 1행. 감사시각은 DB에서 생성.
- 신규 상세 순번과 초기 `RQST_OUT_QTY=0`은 SP에서 설정하는 안이다. 시작 순번·범위·행수 제한·최소 상세 개수와 초기값 저장 정책은 내부 확정 필요.
- OUT: `RTN_CD, RTN_MSG, RQST_ITM_NO, DTL_CNT`.
- 마스터·상세 중간 오류에 전체 롤백. 불출/재고 프로시저를 호출하지 않는다.

### D. `dbo.SP_COMM_ITM_RQST_UPD`

- IN: `@CHNL_CD T_CHANNEL`, `@RQST_ITM_NO T_NO`, `@RQST_DT T_DATE`, `@RQST_DEPT_ID T_DEPT`, `@RQST_USR_ID T_USER`, `@DETAIL_JSON NVARCHAR(MAX)`, `@UPD_USR_ID T_USER` 모두 필수 제안.
- 상세 JSON은 신규 형식에 `rqstItmSeq`를 추가한다. 기존은 실제 순번, 신규는 NULL. 누락 기존행을 삭제하는 **전체 교체 방식 제안**이며 내부 확정 전에는 구현하지 않는다. 빈 배열의 의미도 함께 확정한다.
- 기존 순번/생성자/생성시각을 유지하고 신규 행만 채번. 상세 전체 DELETE 후 재INSERT로 불출수량·순번·감사 이력을 초기화하지 않는다. 신규 상세의 감사 ID는 `@UPD_USR_ID` 사용.
- 대상 없음, 중복/다른 청구서 순번, 불법 품목/수량을 검증. 삭제 예정 행도 불출 검증 대상에 포함.
- 불출 존재 시 청구서 전체 수정 거부를 보수적 제안으로 제시한다. 비고만 수정, 미불출 행만 수정 등을 허용할지는 별도 확정.
- `RQST_OUT_QTY`는 기존값 보존. 마스터와 상세 전체를 동일 트랜잭션에서 처리.
- OUT: `RTN_CD, RTN_MSG, RQST_ITM_NO, DTL_CNT`.

### E. `dbo.SP_COMM_ITM_RQST_DEL`

- IN: `@CHNL_CD T_CHANNEL`, `@RQST_ITM_NO T_NO`, `@UPD_USR_ID T_USER` 모두 필수 제안.
- 감사 ID는 삭제 권한 검사/감사 정책용이다. 현재 테이블만으로 물리 삭제 후 감사자를 보존할 수 없으므로 감사 로그 필요 여부는 내부 확정. 임의 로그 테이블 생성 금지.
- 대상 존재/권한/불출 상태 검증 → 상세 삭제 → 마스터 삭제 → 결과 1행. FK NO ACTION인 경우를 포함하여 의존 관계 준수. 다른 FK/트리거 존재는 실DB 확인 필요.
- 일부라도 불출된 청구서 삭제 거부 제안. 물리 삭제/취소 방식, 없는 번호 재삭제 처리와 번호 재사용 정책은 미확정.
- OUT: `RTN_CD, RTN_MSG, RQST_ITM_NO`. 청구번호 채번 상태를 임의 되돌리거나 번호 재사용하지 않는다.

### F. `dbo.SP_COMM_ITM_RQST_DTL_SAVE`（별도 상세 저장이 필요할 때만）

- IN: `@CHNL_CD T_CHANNEL`, `@RQST_ITM_NO T_NO`, `@DETAIL_JSON NVARCHAR(MAX)`, `@UPD_USR_ID T_USER` 모두 필수 제안.
- 기존 마스터가 있는 경우만 처리. 새 마스터나 청구번호를 만들지 않는다.
- JSON·순번 유지·신규 순번 부여·누락행 삭제·불출 제한은 UPD와 동일한 확정 정책을 적용한다. 중복 정책이 생기지 않도록 내부 로직 공유를 검토한다.
- 전체 상세와 필요 시 마스터 수정자/수정시각을 같은 트랜잭션에서 갱신하는 안이다.
- OUT: `RTN_CD, RTN_MSG, RQST_ITM_NO, DTL_CNT`.

### 트랜잭션·동시성·오류 계약

- FastAPI Service가 연결 트랜잭션의 최종 commit/rollback을 담당하는 안이다. `app/db/session.py:get_db` 자체는 commit하지 않는다.
- SQL은 XACT_ABORT, TRY/CATCH와 외부 트랜잭션 유무를 고려한다. 외부 트랜잭션을 임의 commit하지 않고, 단독 실행 시에만 자신이 시작한 트랜잭션을 commit하는 방식 등을 내부에서 확정한다. 실패 시 오류를 삼키지 않는다.
- API는 결과 행 검증 및 남은 결과/지연 오류 확인 후 commit한다. commit 실패도 rollback 경로로 보낸다. DB 저장 성공을 확인하지 못했을 때 자동 재시도하지 않는다.
- 삭제/수정의 불출 확인과 실제 변경 사이에 경쟁이 생기지 않도록 같은 키 범위를 잠근다. 후속 불출도 동일한 잠금 규약을 사용해야 한다. 채번·상세 순번의 동시 중복 방지도 SP 책임이다.
- 동시 편집의 갱신 유실은 잠금만으로 방지되지 않는다. `UPD_DT` 비교 토큰 등 낙관적 동시성 필요 여부·정밀도를 확정한다. 제시된 계약에는 아직 토큰 파라미터를 추가하지 않았으며 필요하면 조회 응답/UPD/DEL/DTL_SAVE를 함께 확장한다.
- 오류 매핑 제안: 입력 422, 기간 역전 400, 인증 신원 누락 401, 업무 권한 403, 대상 없음 404, 불출·동시수정 충돌 409, DB 시스템 오류 500. SQL 오류번호와 안전한 공개 메시지를 먼저 합의한다. 시스템 예외 원문·접속정보는 HTTP 응답에 노출하지 않는다.
- 네트워크 재전송으로 인한 중복 신규 청구를 막을 필요가 있는지 확인한다. 현재 테이블에 멱등키가 없으므로 임의 지원하지 않는다.

## 8. 실제 DB에 없는 프로시저 목록

**현재 확정 가능한 ‘없음’ 목록은 없다. DB 연결 실패 때문에 아래 6개 모두 존재 여부 미확인이다.** 저장소에는 해당 정의와 호출이 발견되지 않았다.

| 프로시저 | 저장소 | 실제 KSTD |
|---|---|---|
| `dbo.SP_COMM_ITM_RQST_LIST` | 미발견 | 미확인 |
| `dbo.SP_COMM_ITM_RQST_DTL_LIST` | 미발견 | 미확인 |
| `dbo.SP_COMM_ITM_RQST_INS` | 미발견 | 미확인 |
| `dbo.SP_COMM_ITM_RQST_UPD` | 미발견 | 미확인 |
| `dbo.SP_COMM_ITM_RQST_DEL` | 미발견 | 미확인 |
| `dbo.SP_COMM_ITM_RQST_DTL_SAVE` | 미발견 | 미확인 |

## 9. 내부 확정이 필요한 업무 규칙

| 우선 | 결정 항목 | 제안 / 필요한 답변 |
|---|---|---|
| 필수 | 실제 컬럼 정의·키·트리거 | 두 테이블의 타입/길이/p,s/null/default/PK/FK, 관련 트리거와 기존 참조 모듈 확인 |
| 필수 | 부서·요청자와 권한 | 그룹=부서 여부, 대리청구 허용, 사용자 소속 일치 검증, 조회 범위(본인/부서/채널), 수정·삭제 권한 |
| 필수 | 기간 의미·검색 | `RQST_DT` 또는 `CRE_DT`, 키워드 대상·부분일치/와일드카드·페이징 |
| 필수 | 채번 | 전용 구분값·포맷·기준일·길이·초과/취소/실패 정책. 현재 입고 규칙을 전용하지 않음 |
| 필수 | 저장 단위 | 권장: 신규/수정 모두 마스터+전체 상세 원자 저장. 별도 상세 저장 버튼/API 필요 여부 |
| 필수 | 상세 수정 의미 | 전체 교체/명시 삭제 방식, 누락행·빈 배열 의미, 기존 순번 유지, 순서 재배치 및 순번 재사용 여부 |
| 필수 | 수량·사유·행수 | 소수 자리/범위·양수 필수 여부, 동일 품목 중복 허용, 사유 필수/코드/자유문자, 비고 길이, 최소·최대 상세 수 |
| 필수 | 불출 제한 | 초기 OUT=0 저장 확정, 기존 NULL/음수/취소 처리, 불출 존재 판정·전체 또는 행별 제한, 요청량을 불출량 미만으로 줄이는 처리 |
| 필수 | 삭제·감사 | 물리 삭제/취소, 삭제자 이력 보관, 없는 대상 처리 |
| 필수 | 트랜잭션·동시성 | 외부 트랜잭션 소유권, 후속 불출과 잠금 규약, 편집 버전 토큰, 오류번호/HTTP 매핑 |
| 확인 | 표시 명칭 | 품목·부서·사용자 현재 명칭 또는 등록시점 명칭. 삭제/미존재 마스터의 과거청구 표시 |
| 확인 | 날짜 및 재시도 | 과거/미래 청구 허용, 날짜 시간대·시각 필요 여부, 중복 클릭/재전송 방지 정책 |

## 10. 이번 산출물 및 다음 단계

완료: 기존 코드 조사, 재사용 검토, 상·하단 필드 매핑, 6개 프로시저 입력·출력·저장 단위·트랜잭션 제안, 카탈로그 전용 조사 스크립트, 접속 실패 기록.

계약 확정 전 임의 업무 규칙을 코드로 고정하지 않기 위해 신규 Schema/Service/Router와 `app/main.py` 등록은 보류했다. 현재 실행 가능한 신규 API가 추가된 것은 아니다. SQL 파일은 생성하지 않았다.

다음 진행 순서는 (1) 내부 담당자의 DB 정의/채번·업무 결정 확인, (2) 이 문서의 파라미터 타입과 정책 확정, (3) 확정 계약으로 API 구현 및 Mock 기반 인증·바인딩·오류/rollback 검증, (4) 내부 SQL 적용 후 읽기 연동, (5) 별도 승인된 환경·데이터로 쓰기 통합 검증이다. 실제 DB 쓰기 테스트는 사전 승인 없이 진행하지 않는다.
