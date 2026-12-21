from sqlalchemy.orm import Session
from sqlalchemy import text

from app.schemas.cd.cd_mold_call_schema import (
    CdMoldCallItem,
    CdMoldCallResponse,
)


class CdMoldCallService:

    @staticmethod
    def get_cd_mold_call(
        *,
        db: Session,
        chnl_cd: str,
    ) -> CdMoldCallResponse:

        sql = text("""
            EXEC dbo.SP_CD_MOLD_CALL
                 @CHNL_CD = :chnl_cd
        """)

        rows = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
            }
        ).mappings().all()

        items = [
            CdMoldCallItem(
                moldNo=row["MOLD_NO"],
                moldSeq=int(row["MOLD_SEQ"]) if row["MOLD_SEQ"] is not None else 0,
                moldNm=row["MOLD_NM"],
                moldSz=row["MOLD_SZ"],
                moldLocCd=row["MOLD_LOC_CD"],
                moldLocNm=row["MOLD_LOC_NM"],
                deltFlg=row["DELT_FLG"],
            )
            for row in rows
        ]

        return CdMoldCallResponse(
            rtnCd="OK",
            rtnMsg="정상조회되었습니다.",
            data=items,
        )