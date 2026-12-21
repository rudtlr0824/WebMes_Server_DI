# 거래명세서 조회 개발 — 실제 DB 조사 대기

> 후속 진행: 저장소 근거로 `../SP_SAL_TRD_STMT_LIST.sql`, `select_trd_stmt_list.sql`, `validate_trd_stmt_select.sql`을 작성했다. 최신 상태와 금액 미확정 사항은 `implementation_report.md` 참조. 아래는 파일 작성 전의 조사 기록이며, DB 검증 미수행 상태는 계속 유효하다.

기준일: 2026-10-19. 대상 DB KSTD, 채널 C250915-SY.

## 사용자 승인 후 재실행 결과

사용자가 메타데이터 및 데이터의 읽기 전용 조회를 명시 승인한 뒤 기존 스크립트를 재실행했으나, 자동 승인 검토가 아래 오류로 실행 전에 거절했다.

```text
Automatic approval review failed: Selected model is at capacity.
The action was not executed because automatic approval review could not be completed.
This is a review failure, not a determination that the action is unsafe.
```

실행하지 못한 명령:

```powershell
python sql/trd_stmt_analysis/inspect_trd_stmt.py
```

실행되지 않은 SQL 전체는 `inspect_trd_stmt_metadata.sql`에 보관되어 있다. 내용은 sys.sql_modules/sys.objects 기반 프로시저 정의, sys.tables/sys.columns/sys.types 기반 컬럼, sys.indexes/sys.index_columns 기반 인덱스, sys.sql_expression_dependencies 기반 참조 관계, sys.foreign_keys 기반 FK 조회다. 이 실행에서는 어떠한 DB SQL도 실행되지 않았다. 실제 판매출고 데이터 SELECT는 스키마 확인 전이므로 아직 작성·실행하지 않았다.

현재 사용자 승인은 확보되어 있다. 재개에는 실행 환경의 자동 승인 검토 오류 해소가 필요하며, 같은 사용자 승인을 반복해서 받을 사안은 아니다. 대안으로 사용자가 기존 메타데이터 SQL을 DB 도구에서 실행하여 결과를 제공할 수 있다. 접속 권한이나 승인 절차를 변경·우회하지 않았다.

## 수행 상태

- 기존 API 호출 및 저장된 판매관리 SQL 분석 완료.
- 제한 환경 밖에서 `SELECT DB_NAME()` 실행 결과 KSTD 연결 확인.
- 실제 프로시저 정의·컬럼·PK·인덱스 수집 명령은 자동 승인 검토 시간 초과 및 재시도 검토 모델 용량 오류로 실행되지 않음.
- 실제 데이터 조회, 금액 검증, 기존 프로시저 결과 비교는 미수행. 조회 건수는 미확인.
- 신규 프로시저/완성 SELECT는 미작성. 검증하지 못한 컬럼·계산 규칙을 확정하지 않음.
- KSTD 적용 및 데이터 변경 없음. API/인쇄/발행이력 기능 변경 없음.

## 로컬에서 확인한 근거

1. `app/routers/inaud/inaud_igs_hist_router.py` → `InaudIgsHistService.get_list` → `dbo.SP_INAUD_IGS_HIST` 호출. 파라미터는 CHNL_CD, FM_DT, TO_DT, CO_NO. 서비스에서 채널·거래처 앞뒤 공백 및 선택값을 정규화한다.
2. `sql/alter_sp_sal_sl_result_list_amt_fix.sql`: 공급가는 수주 상세의 SL_ITM_AMT 우선, NULL이면 SL_ITM_QTY × SL_ITM_PRC_VAL. NUMERIC(18,3) 변환. 세액은 SL_ITM_TAX_AMT 우선, NULL이면 TB_CD_CO_TP의 CO_TP_CD='IR' 거래처는 0, 그 외 ROUND(공급가 × 0.1,0). 이는 로컬 변경 파일의 규칙이며 현재 DB 정의 확인은 필요하다.
3. 위 파일의 표시 단가는 SL_ITM_PRC_DC_VAL이다. 사용자가 제시한 할인율 재계산과 동일하다고 단정할 수 없다.
4. `app/services/inaud/inaud_igs_ins_service.py`는 판매등록 시 단가 SL_ITM_PRC_VAL과 금액 ITM_AMT를 SP_INAUD_IGS_INSERT로 전달한다. 실제 저장 테이블과 출고 상세에 대한 대응을 확인하기 전 수주단가로 덮어 계산해서는 안 된다.
5. 로컬 metadata/db_metadata.json에는 대상 MES 테이블이 없어 실제 스키마 근거로 사용할 수 없다.

## 확정할 설계 요구

- 출고 상세당 1행, INSRL_NO와 INSRL_SEQ 포함. 임의 집계 금지.
- 마스터 연결은 CHNL_CD + INSRL_NO, 모든 추가 연결에도 채널 조건 포함.
- 수주 상세 연결 후보는 CHNL_CD + ORD_NO=SL_RLSE_NO + ORD_SEQ=SL_RLSE_SEQ. 실제 유일키와 누락 검증 필요.
- INAUD_CD='IGS'. 업무일자 INAUD_MAST.INAUD_DT의 실제 타입·NULL·CRE_DT와 차이 및 등록 로직 확인 후 채택.
- 수주 없는 출고는 LEFT JOIN으로 보존하는 방향. 금액 근거가 없으면 임의 0원 처리 금지.
- 파라미터는 요청한 CHNL_CD, FM_DT, TO_DT, CO_NO, SEARCH_TXT. 날짜 타입 확인 후 컬럼 변환 없는 범위 조건 사용.

## 재개 후 필수 확인

1. inspect_trd_stmt_metadata.sql 실행으로 전체 정의·컬럼·인덱스·FK·호출 관계 수집. 동적 SQL 호출은 별도 소스 검색으로 보완.
2. 판매등록 및 수불 생성 정의에서 업무일자·등록일자·저장단가·저장금액·수주/출고 거래처·할인·세액 흐름 추적.
3. C250915-SY에서 출고 상세 기준 건수와 JOIN 후 건수/키 유일성 비교. 마스터 없는 상세, 수주 없는 상세, 거래처 차이, NULL 금액, 단가 차이 확인.
4. 업무일자/등록일자 날짜별 차이와 기존 조회 결과 비교. 차이가 있으면 구현 기준과 함께 먼저 보고.
5. 확정된 금액 근거로 부분출고·할인·면세·0원·NULL·반올림 검증. 저장 수주 총액을 출고 행에 그대로 복제하지 않음.
6. 목록 SELECT, CREATE PROCEDURE dbo.SP_SAL_TRD_STMT_LIST, 실행 예시 및 실제 검증 결과 저장. 정의를 설치하지 않고 본문 SELECT로 검증.
7. 결과 보고 후 최종 DB 적용은 별도 지시에 따름.

## 수집 도구

- inspect_trd_stmt_metadata.sql: SELECT 기반 사전 조사 SQL.
- inspect_trd_stmt.py: 프로젝트 루트에서 `python sql/trd_stmt_analysis/inspect_trd_stmt.py`로 실행. 연결 정보는 database.py의 기존 환경설정을 사용하며 출력하지 않는다. DB 조회 결과는 sql/trd_stmt_analysis/db_inspection.json에 기록한다.

현재 문서는 완료 보고서가 아니며 실제 DB 매핑·수치·성능 검증을 대체하지 않는다.
