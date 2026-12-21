from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.cd.itm_grp_upd_schema import (
    ItmGrpUpdateRequest,
    ItmGrpUpdateResponse,
)


class ItmGrpUpdateService:

    @staticmethod
    def update_item_group(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: ItmGrpUpdateRequest,
    ) -> ItmGrpUpdateResponse:

        sql = text("""
            EXEC dbo.SP_CD_ITM_GRP_UPDATE
                 @ITM_GRP_CD = :itm_grp_cd,
                 @ITM_GRP_NM = :itm_grp_nm,
                 @ITM_GRP_CLSS_CD = :itm_grp_clss_cd,
                 @PRNT_ITM_GRP_CD = :prnt_itm_grp_cd,
                 @DELT_FLG = :delt_flg,
                 @LOGIN_USR_ID = :login_usr_id,
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "itm_grp_cd": payload.itmGrpCd,
                "itm_grp_nm": payload.itmGrpNm,
                "itm_grp_clss_cd": payload.itmGrpClssCd,
                "prnt_itm_grp_cd": payload.prntItmGrpCd,
                "delt_flg": payload.deltFlg,
                "login_usr_id": login_usr_id,
                "chnl_cd": chnl_cd,
            },
        )

        row = result.fetchone()
        db.commit()

        return ItmGrpUpdateResponse(
            result=row.RESULT,
            message=row.MESSAGE,
        )