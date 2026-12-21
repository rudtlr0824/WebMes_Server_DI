from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_rep_list_schema import ItmRepListResponse


class ItmRepListService:

    @staticmethod
    def get_item_rep_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> list[ItmRepListResponse]:

        sql = text("""
            EXEC dbo.SP_CD_ITM_REP_LIST
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
        })

        rows = result.fetchall()

        return [
            ItmRepListResponse(
                chnlCd=row.CHNL_CD,
                carTpCd=row.CAR_TP_CD,
                carTpNm=row.CAR_TP_NM,
                carTpSubNm=row.CAR_TP_SUB_NM,
                coCd=row.CO_CD,
                coNm=row.CO_NM,
                deltFlg=row.DELT_FLG,
            )
            for row in rows
        ]