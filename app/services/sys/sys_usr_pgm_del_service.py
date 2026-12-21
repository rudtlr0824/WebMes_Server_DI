from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_usr_pgm_del_schema import (
    SysUsrPgmDeleteRequest,
    SysUsrPgmDeleteResponse,
)


class SysUsrPgmDeleteService:

    @staticmethod
    def delete_user_program(
        *,
        db: Session,
        chnl_cd: str,
        payload: SysUsrPgmDeleteRequest,
    ) -> SysUsrPgmDeleteResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_PGM_DEL
                 @USR_ID  = :usr_id,
                 @MDL_ID  = :mdl_id,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "usr_id": payload.usrId,
                "mdl_id": payload.mdlId,
                "chnl_cd": chnl_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return SysUsrPgmDeleteResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )