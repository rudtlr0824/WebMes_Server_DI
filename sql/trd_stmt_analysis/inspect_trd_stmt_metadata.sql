-- KSTD 거래명세서 사전 조사: 읽기 전용 메타데이터 SELECT.
-- 자동 승인 검토 오류로 실행되지 않음. DB 변경문 없음.
USE [KSTD];
GO

-- definitions
SELECT o.name,m.definition FROM sys.sql_modules m JOIN sys.objects o ON o.object_id=m.object_id WHERE o.name IN ('SP_INAUD_IGS_HIST','SP_SAL_SL_RESULT_LIST') OR m.definition LIKE '%INSERT%TB_INAUD_DTL%' OR m.definition LIKE '%INSERT%TB_INAUD_MAST%';
GO

-- columns
SELECT t.name,c.name AS col,ty.name AS type,c.max_length,c.precision,c.scale,c.is_nullable FROM sys.tables t JOIN sys.columns c ON c.object_id=t.object_id JOIN sys.types ty ON ty.user_type_id=c.user_type_id WHERE t.name IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE','TB_SL_RLSE_DTL','TB_SL_RLSE_CMD_DTL','TB_CD_ITM','TB_CD_CO','TB_CD_CO_TP','TB_SYS_CLSS_CD') ORDER BY t.name,c.column_id;
GO

-- indexes
SELECT t.name,i.name AS idx,i.is_unique,i.is_primary_key,c.name AS col,ic.key_ordinal,ic.is_included_column FROM sys.tables t JOIN sys.indexes i ON i.object_id=t.object_id JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id WHERE t.name IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE','TB_SL_RLSE_DTL','TB_SL_RLSE_CMD_DTL','TB_CD_ITM','TB_CD_CO','TB_CD_CO_TP') ORDER BY t.name,i.name,ic.key_ordinal;
GO

-- dependencies
SELECT OBJECT_SCHEMA_NAME(referencing_id) AS sch,OBJECT_NAME(referencing_id) AS obj,referenced_entity_name FROM sys.sql_expression_dependencies WHERE referenced_entity_name IN ('SP_INAUD_IGS_HIST','TB_INAUD_DTL','TB_INAUD_MAST');
GO

-- foreign_keys
SELECT OBJECT_NAME(parent_object_id) AS parent,name,OBJECT_NAME(referenced_object_id) AS ref FROM sys.foreign_keys WHERE OBJECT_NAME(parent_object_id) IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE_DTL');
GO
