from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.cd_eq_call_schema import (
    CdEqCallItem,
    CdEqCallResponse,
)


class CdEqCallService:

    @staticmethod
    def get_cd_eq_call(
        *,
        db: Session,
        chnl_cd: str,
    ) -> CdEqCallResponse:

        sql = text("""
            EXEC dbo.SP_CD_EQ_CALL
                 @CHNL_CD = :chnl_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
            }
        ).mappings().all()

        items = [
            CdEqCallItem(
                prodEqNo=row["PROD_EQ_NO"],
                eqNm=row["EQ_NM"],
                eqSzNm=row["EQ_SZ_NM"],
                eqLocCd=row["EQ_LOC_CD"],
                eqLocNm=row["EQ_LOC_NM"],
                deltFlg=row["DELT_FLG"],
            )
            for row in rows
        ]

        return CdEqCallResponse(
            rtnCd="OK",
            rtnMsg="정상조회되었습니다.",
            data=items,
        )