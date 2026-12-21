from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_usr_pgm_ins_schema import (
    SysUsrPgmInsertRequest,
    SysUsrPgmInsertResponse,
)


class SysUsrPgmInsertService:

    @staticmethod
    def insert_user_program(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SysUsrPgmInsertRequest,
    ) -> SysUsrPgmInsertResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_PGM_INS
                 @USR_ID       = :usr_id,
                 @MDL_ID       = :mdl_id,
                 @VIS_FLG      = :vis_flg,
                 @UPD_FLG      = :upd_flg,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "usr_id": payload.usrId,
                "mdl_id": payload.mdlId,
                "vis_flg": payload.visFlg,
                "upd_flg": payload.updFlg,
                "login_usr_id": login_usr_id,
                "chnl_cd": chnl_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return SysUsrPgmInsertResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )