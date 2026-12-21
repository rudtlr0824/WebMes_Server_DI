from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.rout_list_schema import RoutListResponse


class RoutListService:

    @staticmethod
    def get_rout_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> list[RoutListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_ROUT_LIST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
        })

        rows = result.fetchall()

        return [
            RoutListResponse(
                rn=row.RN,
                routOrdSeq=row.ROUT_ORD_SEQ,
                routCd=row.ROUT_CD,
                routNm=row.ROUT_NM,
                chnlCd=row.CHNL_CD,
                locCd=row.LOC_CD,
                routRmk=row.ROUT_RMK,
            )
            for row in rows
        ]