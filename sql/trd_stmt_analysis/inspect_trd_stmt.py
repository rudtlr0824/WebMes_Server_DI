import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pyodbc
from database import connection_string
c=pyodbc.connect(connection_string,timeout=15); c.timeout=60
out={}
queries={
'definitions': "SELECT o.name,m.definition FROM sys.sql_modules m JOIN sys.objects o ON o.object_id=m.object_id WHERE o.name IN ('SP_INAUD_IGS_HIST','SP_SAL_SL_RESULT_LIST') OR m.definition LIKE '%INSERT%TB_INAUD_DTL%' OR m.definition LIKE '%INSERT%TB_INAUD_MAST%'",
'columns': "SELECT t.name,c.name AS col,ty.name AS type,c.max_length,c.precision,c.scale,c.is_nullable FROM sys.tables t JOIN sys.columns c ON c.object_id=t.object_id JOIN sys.types ty ON ty.user_type_id=c.user_type_id WHERE t.name IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE','TB_SL_RLSE_DTL','TB_SL_RLSE_CMD_DTL','TB_CD_ITM','TB_CD_CO','TB_CD_CO_TP','TB_SYS_CLSS_CD') ORDER BY t.name,c.column_id",
'indexes': "SELECT t.name,i.name AS idx,i.is_unique,i.is_primary_key,c.name AS col,ic.key_ordinal,ic.is_included_column FROM sys.tables t JOIN sys.indexes i ON i.object_id=t.object_id JOIN sys.index_columns ic ON ic.object_id=i.object_id AND ic.index_id=i.index_id JOIN sys.columns c ON c.object_id=ic.object_id AND c.column_id=ic.column_id WHERE t.name IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE','TB_SL_RLSE_DTL','TB_SL_RLSE_CMD_DTL','TB_CD_ITM','TB_CD_CO','TB_CD_CO_TP') ORDER BY t.name,i.name,ic.key_ordinal",
'dependencies': "SELECT OBJECT_SCHEMA_NAME(referencing_id) AS sch,OBJECT_NAME(referencing_id) AS obj,referenced_entity_name FROM sys.sql_expression_dependencies WHERE referenced_entity_name IN ('SP_INAUD_IGS_HIST','TB_INAUD_DTL','TB_INAUD_MAST')",
'foreign_keys': "SELECT OBJECT_NAME(parent_object_id) AS parent,name,OBJECT_NAME(referenced_object_id) AS ref FROM sys.foreign_keys WHERE OBJECT_NAME(parent_object_id) IN ('TB_INAUD_DTL','TB_INAUD_MAST','TB_SL_RLSE_DTL')"
}
for k,q in queries.items():
 cur=c.cursor().execute(q); cols=[x[0] for x in cur.description]; out[k]=[dict(zip(cols,r)) for r in cur.fetchall()]
Path('sql/trd_stmt_analysis').mkdir(exist_ok=True)
Path('sql/trd_stmt_analysis/db_inspection.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print({k:len(v) for k,v in out.items()})
