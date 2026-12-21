from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.jjg_dan_list_schema import JjgDanListResponse


class JjgDanListService:

    @staticmethod
    def get_jjg_dan_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        assy_qty: float,
    ) -> list[JjgDanListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_JJG_DAN_LIST
                 @CHNL_CD = :chnl_cd,
                 @ITM_CD = :itm_cd,
                 @ASSY_QTY = :assy_qty
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "itm_cd": itm_cd,
            "assy_qty": assy_qty,
        })

        rows = result.fetchall()

        return [
            JjgDanListResponse(
                itmOrdCd=row.ITM_ORD_CD,
                prodLvl=row.PROD_LVL,
                assySeq=row.ASSY_SEQ,
                itmCd=row.ITM_CD,
                itmNm=row.ITM_NM,
                itmSzNm=row.ITM_SZ_NM,
                inpQty=row.INP_QTY,
                totQty=row.TOT_QTY,
            )
            for row in rows
        ]