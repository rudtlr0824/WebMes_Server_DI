from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.usr_grp_upd_schema import (
    UsrGrpUpdateRequest,
    UsrGrpUpdateResponse,
)


class UsrGrpUpdateService:

    @staticmethod
    def update_group(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: UsrGrpUpdateRequest,
    ) -> UsrGrpUpdateResponse:

        sql = text("""
            EXEC dbo.SP_SYS_USR_GRP_UPDATE
                 @GRP_ID       = :grp_id,
                 @PRNT_GRP_ID  = :prnt_grp_id,
                 @GRP_NM       = :grp_nm,
                 @GRP_DESC     = :grp_desc,
                 @GRP_TP_CD    = :grp_tp_cd,
                 @GRP_ROLL_ID  = :grp_roll_id,
                 @UPD_USR_ID   = :upd_usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        db.execute(
            sql,
            {
                "grp_id": payload.grpId,
                "prnt_grp_id": payload.prntGrpId,
                "grp_nm": payload.grpNm,
                "grp_desc": payload.grpDesc,
                "grp_tp_cd": payload.grpTpCd,
                "grp_roll_id": payload.grpRollId,
                "upd_usr_id": login_usr_id,
                "chnl_cd": chnl_cd,
            },
        )

        db.commit()

        return UsrGrpUpdateResponse(message="그룹이 수정되었습니다.")