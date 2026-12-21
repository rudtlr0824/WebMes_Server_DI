# 거래명세서 목록 SQL 수정 및 검증 준비

기준일: 2026-10-19. DB KSTD / 채널 C250915-SY.

## 현재 상태

요청한 4개 파라미터와 공급가 후보·10% 부가세·합계 계산을 파일에 반영했다. **출고지시 등록금액 우선 적용은 미완료**다. HIS → DTL 변환 정의와 유일 연결키를 확인하지 못했으므로 CMD JOIN을 임의로 추가하지 않았다. 현재 조회는 수불 상세 저장값을 사용하는 후보 SQL이며, 확정 거래명세서 인쇄용으로 사용하면 안 된다.

이번 작업에서 DB 접속/실행 테스트 및 프로시저 적용은 하지 않았다. 과거 자동 승인 검토 오류 이후 저장소와 사용자 제공 정보를 기준으로 작업했다. 실제 조회 건수, 금액 일치, 중복 여부, SQL Server 바인딩/실행계획은 미확인이다.

## 파일

- `../SP_SAL_TRD_STMT_LIST.sql`: CREATE OR ALTER PROCEDURE 전체, 주석 처리한 테스트 EXEC 포함. DB 적용하지 않았다.
- `select_trd_stmt_list.sql`: 프로시저 설치 없이 실행할 동일 본문.
- `validate_trd_stmt_select.sql`: 기존 상세/JOIN 건수, 키 중복, 날짜, 수불 금액 NULL/0/대체 계산 진단.
- `inspect_trd_stmt_relation.sql`: 신규 관계 조사. 전체 정의, 트리거, 실제 컬럼/PK, CMD 키 중복 및 후보 비교 SELECT.

## 최종 파라미터

```sql
@CHNL_CD VARCHAR(50),
@FM_DT VARCHAR(10),
@TO_DT VARCHAR(10),
@CO_NO VARCHAR(50) = NULL
```

프로시저, 독립 SELECT, 테스트 EXEC는 모두 위 4개만 사용한다.

## 확인된 처리 경로와 미확정 연결

사용자가 확인한 SP_INAUD_IGS_INSERT의 저장 위치:

| 값 | 출고지시 상세 저장 컬럼 |
|---|---|
| 등록수량 | TB_SL_RLSE_CMD_DTL.ITM_QTY |
| 등록단가 | TB_SL_RLSE_CMD_DTL.ITM_PRC |
| 등록금액 | TB_SL_RLSE_CMD_DTL.ITM_AMT |
| 수주번호/순번 | TB_SL_RLSE_CMD_DTL.SL_RLSE_NO / SL_RLSE_SEQ |

사용자가 확인한 saleRlseYM_LOT의 변환:

| CMD 컬럼 | TB_INAUD_HIS 컬럼 |
|---|---|
| RLSE_CMD_NO / RLSE_CMD_SEQ | ORD_NO / ORD_SEQ: 출고지시 키 |
| SL_RLSE_NO / SL_RLSE_SEQ | CONN_NO / CONN_SEQ: 수주 키 |
| ITM_QTY / ITM_PRC | ITM_QTY / ITM_PRC |

HIS INSERT에 ITM_AMT가 전달되지 않는다는 사용자 확인을 반영했다. HIS 이후 DTL에 지시 키/수주 키/금액이 어떻게 복사되는지는 확인하지 못했다. 따라서 HIS.ORD_NO와 DTL.ORD_NO의 의미가 같다고 단정하지 않는다.

현재 목록의 출고 식별은 DTL.INSRL_NO + INSRL_SEQ, 마스터 JOIN은 CHNL_CD + INSRL_NO다. DTL.ORD_NO/ORD_SEQ를 수주 키로 사용하는 부분은 최초 요청의 기존 SP_INAUD_IGS_HIST 조건을 **잠정 유지**한 것이다. 실제 변환에서 지시 키로 저장된다면 수주 출력/연결 모두 수정해야 한다.

수주번호만으로 CMD를 JOIN하지 않았다. TOP 1, DISTINCT, 수량/날짜/품목 유사 일치로 관계를 확정하지 않았다. 조사 SQL의 DTL.ORD=CMD.RLSE_CMD 후보 비교도 정식 연결로 사용하지 않는다. 실제 변환 정의와 고유키 보존을 확인해야 한다.

같은 수주의 여러 출고는 지시번호+지시순번으로 구분해야 한다. 하나의 지시가 여러 LOT/수불 상세로 나뉘면 지시 등록금액을 각 행에 전액 복제할 수 없다. 1:1 여부 또는 분할 배분/잔여 반올림 처리 기준 및 CMD별 상세 공급가 합계=등록금액을 검증해야 한다.

## 금액 구현 및 한계

확정 업무 규칙은 등록금액 우선, 없으면 적용단가×출고수량, 부가세 10%, 합계=공급가+세액이다. CMD 등록금액이 세전 공급가인지 실제 정의/데이터로 확인하는 단계는 남아 있다.

현재 파일에서 구현한 후보 계산:

```sql
ITM_PRC = TB_INAUD_DTL.INAUD_PRC
SUPPLY_AMT = CAST(COALESCE(INAUD_AMT, INAUD_PRC * INAUD_QTY) AS NUMERIC(18,3))
TAX_AMT = CAST(ROUND(SUPPLY_AMT * CAST(0.1 AS NUMERIC(2,1)), 0) AS NUMERIC(18,3))
TOTAL_AMT = SUPPLY_AMT + TAX_AMT
```

- CMD 등록금액/단가 전달 여부 및 수불 저장금액의 세전 여부는 미확인이다. 따라서 위 식이 출고 등록금액과 일치한다고 보고하지 않는다.
- 수불 저장금액이 0이면 0을 유지한다. NULL일 때만 수불 저장단가×수량을 사용한다.
- 저장금액이 없고 단가 또는 수량도 없으면 공급가·세액·합계는 NULL이다. 임의 0원 처리나 수주단가 대체는 하지 않는다.
- 저장금액을 단가×수량으로 덮어쓰지 않는다. 할인율도 다시 적용하지 않는다.
- NUMERIC(18,3) 변환과 ROUND(...,0)은 기존 `alter_sp_sal_sl_result_list_amt_fix.sql` 패턴을 따른다. 입력 저장값이 소수 3자리보다 정밀하면 이 변환으로 반올림될 수 있으므로 실제 타입/업무 정밀도 확인이 필요하다.
- 이번 확정 규칙에 따라 일률 10%를 계산한다. 기존 매출현황의 IR 면세 예외나 수주 저장 세액 우선 로직은 이식하지 않았다.
- 두 CROSS APPLY는 각각 입력 행당 계산값 한 행을 반환하므로 행을 늘리지 않는다. 실제 테이블 JOIN 상대 키 유일성은 별도 검증해야 한다.

## 출력 매핑

| 출력 | 현재 매핑 |
|---|---|
| RN | INAUD_DT DESC, INSRL_NO DESC, INSRL_SEQ ASC |
| INSRL_NO / INSRL_SEQ | DTL.INSRL_NO / INSRL_SEQ |
| SL_RLSE_NO | DTL.ORD_NO: 변환 확인 전 잠정 수주 참조 |
| SL_RLSE_DT | TB_SL_RLSE.SL_RLSE_DT: 잠정 수주 연결 결과 |
| INAUD_DT | MAST.INAUD_DT |
| CO_NO / CO_NM | DTL.CO_NO / TB_CD_CO의 ISNULL(ABBR_NM, CO_NM) |
| ITM_CD / ITM_NM | DTL.ITM_CD / TB_CD_ITM.ITM_NM |
| SL_ITM_QTY | TB_SL_RLSE_DTL.SL_ITM_QTY: 잠정 수주 연결 결과 |
| INAUD_QTY | DTL.INAUD_QTY |
| ITM_PRC / SUPPLY_AMT / TAX_AMT / TOTAL_AMT | 위 후보 금액 계산 참조 |
| INAUD_RMK | DTL.INAUD_RMK |

## 스타일 및 범위

`alter_sp_sal_sl_result_list_amt_fix.sql`의 SELECT 나열/별칭/JOIN/CROSS APPLY/금액 변환 패턴과 수불 조회 SQL의 TRY_CONVERT/THROW/다음날 미만 조건을 유지했다. Python 판매등록 서비스의 입력 파라미터도 재확인했다. 기존 테이블·프로시저·API는 수정하지 않았다. 발행이력/발행번호/인쇄 기능은 추가하지 않았다.

## SSMS 실행 순서와 검증 항목

1. `inspect_trd_stmt_relation.sql`의 메타데이터/정의부터 조회한다. 특히 HIS 트리거와 호출 모듈에서 DTL 키/금액 전달을 추적한다. 실제 컬럼 확인 후 데이터 비교 부분을 실행한다. 정의가 NULL이면 권한/암호화를 확인한다.
2. 기존 `inspect_trd_stmt_metadata.sql`로 나머지 테이블 PK/인덱스도 확인한다.
3. `validate_trd_stmt_select.sql`로 각 JOIN 키 중복 0행, 업무일자 기준 상세 건수=JOIN 건수, NULL/0 금액, 단가 누락, 업무일자/등록일자 차이를 확인한다. 이 파일의 수주 연결도 잠정 조건임에 유의한다.
4. `select_trd_stmt_list.sql`: C250915-SY / 2021-01-01~2030-01-01 / CO_NO=NULL로 조회한다. CO_NO 공백/실제 코드, 같은 날짜 조회, 역전 기간, 경계일 포함/제외를 확인한다.
5. CMD 연결을 확정한 후 실제 등록금액 우선 로직을 구현하고, 분할출고 포함 CMD별 합계/금액 NULL 대체/0원 유지와 기존 결과를 비교한다.

`../SP_SAL_TRD_STMT_LIST.sql`은 DDL이므로 이번 조회 검증에서는 실행하지 않는다. EXEC 예시는 향후 별도 승인된 배포 이후 참고용이다.

로컬 정적 점검과 수식 예시 점검은 실제 DB 실행 테스트를 대체하지 않는다. SQL Server 구문/컬럼 바인딩, 실제 데이터 및 대량 성능 검증은 남아 있다. 채널 조건은 모든 테이블 JOIN에 유지하고 기간은 업무일자 시작일 이상/종료일 다음날 미만, 거래처 NULL/공백은 전체 조회로 유지했다.

이번 로컬 점검 결과: 프로시저/독립 SELECT 본문 일치, 입력 4개/출력 17개, 테이블 JOIN별 채널 조건, CMD 정식 JOIN 없음, 검증 스크립트 3개에 DB 변경문 없음 확인. Decimal 기반 수식 예시 7건(저장값 우선, 0원 유지, NULL 대체, 근거 누락 NULL, 양수/음수 반올림)도 통과했다. 예시는 실제 테스트 데이터를 생성·변경하지 않고 로컬에서만 계산했으며 SQL Server 자료형 연산 및 실데이터 검증을 의미하지 않는다.

## 다음에 필요한 정보

1. HIS → MAST/DTL 변환 모듈 전체 정의 및 지시/수주 키 보존 컬럼.
2. CMD 고유키와 DTL/HIS 고유키, 1:1 또는 1:N/분할 관계 및 연결 증거.
3. CMD.ITM_AMT의 세전 의미와 DTL.INAUD_AMT/INAUD_PRC로의 전달 여부, 실제 저장 정밀도.
4. CMD가 여러 수불 상세로 분할될 때 금액 배분·세액 반올림 단위, 취소/역분개 포함 방식.
5. 출고 거래처와 수주 거래처가 다를 때 적용 기준, 마스터 없는 상세 처리 기준.

위 결과 없이 CMD 금액을 안전하게 연결했다고 주장하거나 금액 검증 완료로 보고하지 않는다. KSTD DB 적용 없음.
