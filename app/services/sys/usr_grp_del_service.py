from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.usr_grp_del_schema import (
    UsrGrpDeleteRequest,
    UsrGrpDeleteResponse,
)


class UsrGrpDeleteService:

    @staticmethod
    def delete_group(
        *,
        db: Session,
        chnl_cd: str,
        payload: UsrGrpDeleteRequest,
    ) -> UsrGrpDeleteResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_GRP_DEL
                 @GRP_ID  = :grp_id,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "grp_id": payload.grpId,
                "chnl_cd": chnl_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return UsrGrpDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )