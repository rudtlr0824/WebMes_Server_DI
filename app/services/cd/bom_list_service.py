from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.bom_list_schema import BomListResponse


class BomListService:

    @staticmethod
    def get_bom_list(
        *,
        db: Session,
        chnl_cd: str,
        assy_cd: str,
    ) -> list[BomListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_BOM_LIST
                 @CHNL_CD = :chnl_cd,
                 @ASSY_CD = :assy_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "assy_cd": assy_cd,
        })

        rows = result.fetchall()

        return [
            BomListResponse(
                rn=row.RN,
                lvl=row.LVL,
                itmDesc=row.ITM_DESC,
                cmpoCd1=row.CMPO_CD1,
                assyCd1=row.ASSY_CD1,
                cmpoCd=row.CMPO_CD,
                assyCd=row.ASSY_CD,
                locRmk=row.LOC_RMK,
            )
            for row in rows
        ]