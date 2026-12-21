from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.usr_dtl_schema import UsrDtlResponse


class UsrDtlService:

    @staticmethod
    def get_usr_detail(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
    ) -> UsrDtlResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_DTL
                 @CHNL_CD = :chnl_cd,
                 @USR_ID  = :usr_id
        """)

        row = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "usr_id": usr_id,
            }
        ).fetchone()

        if not row:
            return UsrDtlResponse(
                rtnCd="FAIL",
                rtnMsg="사용자를 찾을 수 없습니다.",
                data={}
            )

        return UsrDtlResponse(
            rtnCd="OK",
            rtnMsg="조회 성공",
            data=dict(row._mapping)
        )
