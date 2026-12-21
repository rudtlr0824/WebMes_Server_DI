from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_cd_dtl_schema import SysCdDtlResponse


class SysCdDtlService:

    @staticmethod
    def get_sys_cd_dtl(
        *,
        db: Session,
        chnl_cd: str,
        clss_tp_cd: str,
    ) -> list[SysCdDtlResponse]:

        sql = text("""
            EXEC dbo.SP_SYS_CD_DTL
                @CHNL_CD     = :chnl_cd,
                @CLSS_TP_CD  = :clss_tp_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "clss_tp_cd": clss_tp_cd,
            }
        )
        rows = result.fetchall()

        return [
            SysCdDtlResponse(
                clssTpCd=row.CLSS_TP_CD,
                clssCd=row.CLSS_CD,
                clssDesc=row.CLSS_DESC,
                useStDt=row.USE_ST_DT,
                useEndDt=row.USE_END_DT,
                clssOrdSeq=row.CLSS_ORD_SEQ,
                deltFlg=row.DELT_FLG,
                chnlCd=row.CHNL_CD,
            )
            for row in rows
        ]