from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.bom_dtl_list_schema import BomDtlListResponse


class BomDtlListService:

    @staticmethod
    def get_bom_dtl_list(
        *,
        db: Session,
        chnl_cd: str,
        assy_cd: str,
    ) -> list[BomDtlListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_BOM_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @ASSY_CD = :assy_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "assy_cd": assy_cd,
        })

        rows = result.fetchall()

        return [
            BomDtlListResponse(
                chk=row.CHK,
                rn=row.RN,
                cmpoCd=row.CMPO_CD,
                itmNm=row.ITM_NM,
                itmSzNm=row.ITM_SZ_NM,
                uomCd=row.UOM_CD,
                uomNm=row.UOM_NM,
                inpQty=row.INP_QTY,
                torVal=row.TOR_VAL,
                routCd=row.ROUT_CD,
                bomDesc=row.BOM_DESC,
                assySeq=row.ASSY_SEQ,
                routNm=row.ROUT_NM,
                locRmk=row.LOC_RMK,
                useStDt=row.USE_ST_DT,
                useEndDt=row.USE_END_DT,
                itmInclFlg=row.ITM_INCL_FLG,
            )
            for row in rows
        ]