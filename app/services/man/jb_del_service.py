from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.man.jb_del_schema import (
    JbDeleteRequest,
    JbDeleteResponse,
)


class JbDeleteService:

    @staticmethod
    def delete_jb(
        *,
        db: Session,
        chnl_cd: str,
        req: dict
    ) -> JbDeleteResponse:

        sql = text("""
            EXEC dbo.SP_JB_DELETE
                 @CHNL_CD     = :chnl_cd,
                 @PROC_LOT_NO = :proc_lot_no,
                 @ROUT_ITM_CD = :rout_itm_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "proc_lot_no": req["procLotNo"],
                "rout_itm_cd": req["routItmCd"],
            },
        )

        row = result.fetchone()

        db.commit()

        return JbDeleteResponse(
            rtnCd=row.RTN_CD,
            rtnMsg=row.RTN_MSG,
        )