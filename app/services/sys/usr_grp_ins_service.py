from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.usr_grp_ins_schema import (
    UsrGrpInsRequest,
    UsrGrpInsResponse,
)


class UsrGrpInsService:

    @staticmethod
    def insert_group(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: UsrGrpInsRequest,
    ) -> UsrGrpInsResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_GRP_INS
                 @PRNT_GRP_ID   = :prnt_grp_id,
                 @GRP_NM        = :grp_nm,
                 @GRP_DESC      = :grp_desc,
                 @GRP_TP_CD     = :grp_tp_cd,
                 @GRP_ROLL_ID   = :grp_roll_id,
                 @LOGIN_USR_ID  = :login_usr_id,
                 @CHNL_CD       = :chnl_cd
        """)

        db.execute(
            sql,
            {
                "prnt_grp_id": payload.prntGrpId,
                "grp_nm": payload.grpNm,
                "grp_desc": payload.grpDesc,
                "grp_tp_cd": payload.grpTpCd,
                "grp_roll_id": payload.grpRollId,
                "login_usr_id": login_usr_id,
                "chnl_cd": chnl_cd,
            }
        )

        db.commit()

        return UsrGrpInsResponse(
            rtnCd="OK",
            rtnMsg="그룹 추가 성공"
        )
