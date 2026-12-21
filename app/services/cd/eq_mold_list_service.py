from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.eq_mold_list_schema import (
    EqMoldItem,
    EqMoldListResponse,
)


class EqMoldListService:

    @staticmethod
    def get_eq_mold_list(
        *,
        db: Session,
        chnl_cd: str,
        eq_no: str,
    ) -> EqMoldListResponse:

        sql = text("""
            EXEC dbo.SP_CD_EQ_MOLD_LIST
                 @CHNL_CD = :chnl_cd,
                 @EQ_NO = :eq_no
        """)

        result = db.execute(sql, {
            "chnl_cd": chnl_cd,
            "eq_no": eq_no,
        })

        rows = result.fetchall()

        data = [
            EqMoldItem(
                nm=row.NM,
                sortNo=row.SORT_NO,
                creDt=row.CRE_DT,
                moldCd=row.MOLD_CD,
                moldSeq=row.MOLD_SEQ,
                moldNm=row.MOLD_NM,
            )
            for row in rows
        ]

        return EqMoldListResponse(
            result=1,
            message="조회되었습니다.",
            data=data,
        )