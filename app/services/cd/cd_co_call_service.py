from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.cd_co_call_schema import (
    CdCoCallItem,
    CdCoCallResponse,
)


class CdCoCallService:

    @staticmethod
    def get_cd_co_call(
        *,
        db: Session,
        chnl_cd: str,
        co_tp_cd: str | None = None,
    ) -> CdCoCallResponse:

        sql = text("""
            EXEC dbo.SP_CD_CO_CALL
                 @CHNL_CD   = :chnl_cd,
                 @CO_TP_CD  = :co_tp_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "co_tp_cd": co_tp_cd,
            }
        ).mappings().all()

        items = [
            CdCoCallItem(
                coNo=row["CO_NO"],
                coNm=row["CO_NM"],
            )
            for row in rows
        ]

        return CdCoCallResponse(
            rtnCd="OK",
            rtnMsg="정상조회되었습니다.",
            data=items,
        )