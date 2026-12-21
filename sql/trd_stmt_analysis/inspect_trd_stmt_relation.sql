USE [KSTD];
GO
/* 읽기 전용 조사 SQL. DB 미실행. 아래 후보 일치는 정식 연결 관계의 증명이 아니다.
   우선 메타데이터와 정의를 확인하고, 실제 컬럼/채널키 확인 후 데이터 부분을 실행한다.
   HIS의 고유 이력키/변환키 컬럼명은 추정하지 않았다.
*/

-- 1. 등록/수불 생성 프로시저, HIS/DTL 변환 모듈 및 트리거 전체 정의.
SELECT OBJECT_SCHEMA_NAME(O.object_id) AS SCHEMA_NM, O.name, O.type_desc, M.definition
  FROM sys.objects AS O
  JOIN sys.sql_modules AS M ON M.object_id = O.object_id
 WHERE O.name IN ('SP_INAUD_IGS_INSERT', 'saleRlseYM_LOT', 'SP_INAUD_IGS_HIST')
    OR M.definition LIKE '%TB_INAUD_HIS%'
    OR M.definition LIKE '%TB_SL_RLSE_CMD_DTL%'
    OR M.definition LIKE '%TB_INAUD_DTL%'
 ORDER BY O.name;

-- NULL 정의/암호화 모듈과 누락된 정의는 별도 확인 필요.
SELECT OBJECT_SCHEMA_NAME(T.parent_id) AS TABLE_SCHEMA, OBJECT_NAME(T.parent_id) AS TABLE_NM
     , T.name AS TRIGGER_NM, T.is_disabled, M.definition
  FROM sys.triggers AS T
  LEFT JOIN sys.sql_modules AS M ON M.object_id = T.object_id
 WHERE T.parent_id IN (OBJECT_ID('dbo.TB_INAUD_HIS'), OBJECT_ID('dbo.TB_INAUD_MAST'),
                       OBJECT_ID('dbo.TB_INAUD_DTL'), OBJECT_ID('dbo.TB_SL_RLSE_CMD_DTL'))
 ORDER BY TABLE_NM, T.name;

-- 2. 실제 수불 이력/상세 및 출고지시 컬럼, 금액 자료형/설명 확인.
SELECT T.name AS TABLE_NM, C.column_id, C.name AS COLUMN_NM, Y.name AS DATA_TYPE
     , C.max_length, C.precision, C.scale, C.is_nullable
     , CONVERT(NVARCHAR(4000), E.value) AS COLUMN_DESCRIPTION
  FROM sys.tables AS T
  JOIN sys.columns AS C ON C.object_id = T.object_id
  JOIN sys.types AS Y ON Y.user_type_id = C.user_type_id
  LEFT JOIN sys.extended_properties AS E
    ON E.class = 1 AND E.major_id = C.object_id AND E.minor_id = C.column_id AND E.name = 'MS_Description'
 WHERE T.object_id IN (OBJECT_ID('dbo.TB_INAUD_HIS'), OBJECT_ID('dbo.TB_INAUD_MAST'),
                       OBJECT_ID('dbo.TB_INAUD_DTL'), OBJECT_ID('dbo.TB_SL_RLSE_CMD_DTL'))
 ORDER BY T.name, C.column_id;

-- 3. PK/유일 인덱스/필터/인덱스 순서.
SELECT OBJECT_NAME(I.object_id) AS TABLE_NM, I.name AS INDEX_NM
     , I.is_primary_key, I.is_unique, I.is_disabled, I.filter_definition
     , C.name AS COLUMN_NM, IC.key_ordinal, IC.is_included_column
  FROM sys.indexes AS I
  JOIN sys.index_columns AS IC ON IC.object_id = I.object_id AND IC.index_id = I.index_id
  JOIN sys.columns AS C ON C.object_id = IC.object_id AND C.column_id = IC.column_id
 WHERE I.object_id IN (OBJECT_ID('dbo.TB_INAUD_HIS'), OBJECT_ID('dbo.TB_INAUD_MAST'),
                       OBJECT_ID('dbo.TB_INAUD_DTL'), OBJECT_ID('dbo.TB_SL_RLSE_CMD_DTL'))
 ORDER BY TABLE_NM, I.name, IC.key_ordinal, IC.index_column_id;
GO

DECLARE @CHNL_CD VARCHAR(50) = 'C250915-SY';

-- 4. 출고지시 상세 키 중복 여부. 결과 0행 필요. 메타데이터로 실제 PK도 확인한다.
SELECT C.CHNL_CD, C.RLSE_CMD_NO, C.RLSE_CMD_SEQ, COUNT_BIG(*) AS KEY_COUNT
  FROM dbo.TB_SL_RLSE_CMD_DTL AS C
 WHERE C.CHNL_CD = @CHNL_CD
 GROUP BY C.CHNL_CD, C.RLSE_CMD_NO, C.RLSE_CMD_SEQ
HAVING COUNT_BIG(*) > 1;

-- 5. 동일 수주 상세의 복수 등록. 이 결과가 있으면 수주 키만으로 CMD를 JOIN하면 안 된다.
SELECT C.SL_RLSE_NO, C.SL_RLSE_SEQ, COUNT_BIG(*) AS COMMAND_DETAIL_COUNT
  FROM dbo.TB_SL_RLSE_CMD_DTL AS C
 WHERE C.CHNL_CD = @CHNL_CD
 GROUP BY C.SL_RLSE_NO, C.SL_RLSE_SEQ
HAVING COUNT_BIG(*) > 1;

-- 6. DTL.ORD가 지시 키인지 확인할 후보 비교. 목록 SQL에는 이 JOIN을 사용하지 않는다.
-- 번호가 우연히 같을 수 있으므로 일치해도 변환 모듈 정의 및 HIS 원본과 대조해야 한다.
SELECT D.INSRL_NO, D.INSRL_SEQ, D.ORD_NO, D.ORD_SEQ, D.ITM_CD
     , D.INAUD_QTY, D.INAUD_PRC, D.INAUD_AMT
     , C.RLSE_CMD_NO AS CANDIDATE_CMD_NO, C.RLSE_CMD_SEQ AS CANDIDATE_CMD_SEQ
     , C.SL_RLSE_NO AS CANDIDATE_ORDER_NO, C.SL_RLSE_SEQ AS CANDIDATE_ORDER_SEQ
     , C.ITM_QTY AS REGISTERED_QTY, C.ITM_PRC AS REGISTERED_PRICE, C.ITM_AMT AS REGISTERED_AMOUNT
  FROM dbo.TB_INAUD_DTL AS D
  LEFT JOIN dbo.TB_SL_RLSE_CMD_DTL AS C
    ON C.CHNL_CD = D.CHNL_CD AND C.RLSE_CMD_NO = D.ORD_NO AND C.RLSE_CMD_SEQ = D.ORD_SEQ
 WHERE D.CHNL_CD = @CHNL_CD AND D.INAUD_CD = 'IGS'
 ORDER BY D.INSRL_NO, D.INSRL_SEQ;

/* 다음 단계: 정의에서 HIS -> DTL의 키 복사/분할/병합 규칙을 확인한다.
   HIS 고유키 및 CMD 키가 DTL에 보존되는 실제 컬럼을 확인한 뒤 연결 SQL을 작성한다.
   하나의 CMD가 여러 LOT/수불 상세로 분할되면 ITM_AMT를 각 행에 복제하지 않는다.
   공급가의 분할/잔여 반올림 배분 규칙을 확정하고, CMD별 배분합계=등록금액을 검증한다.
   출고번호/수주번호 문자열이나 수량/품목/날짜 유사성만으로 정식 JOIN을 확정하지 않는다.
*/
