from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_rep_del_schema import (
    ItmRepDeleteResponse,
)


class ItmRepDeleteService:

    @staticmethod
    def delete_item_rep(
        *,
        db: Session,
        chnl_cd: str,
        car_tp_cd: str,
    ) -> ItmRepDeleteResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_REP_DELETE
                 @CHNL_CD = :chnl_cd,
                 @CAR_TP_CD = :car_tp_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "car_tp_cd": car_tp_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return ItmRepDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )