from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.yjg_da_list_schema import YjgDaListResponse


class YjgDaListService:

    @staticmethod
    def get_yjg_da_list(
        *,
        db: Session,
        chnl_cd: str,
        itm_cd: str,
        assy_qty: float,
    ) -> list[YjgDaListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_YJG_DA_LIST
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
            YjgDaListResponse(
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