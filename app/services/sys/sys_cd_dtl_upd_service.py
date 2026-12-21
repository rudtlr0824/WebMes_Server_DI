from sqlalchemy.orm import Session
from sqlalchemy import text
from app.schemas.sys.sys_cd_dtl_upd_schema import (
    SysCdDtlUpdateRequest,
    SysCdDtlUpdateResponse,
)


class SysCdDtlUpdateService:

    @staticmethod
    def update_sys_cd_detail(
        *,
        db: Session,
        chnl_cd: str,
        login_usr_id: str,
        payload: SysCdDtlUpdateRequest,
    ) -> SysCdDtlUpdateResponse:

        sql = text("""
            EXEC dbo.SP_SYS_CD_DTL_UPDATE
                 @CLSS_TP_CD   = :clss_tp_cd,
                 @CLSS_CD      = :clss_cd,
                 @CLSS_DESC    = :clss_desc,
                 @USE_END_DT   = :use_end_dt,
                 @CLSS_ORD_SEQ = :clss_ord_seq,
                 @DELT_FLG     = :delt_flg,
                 @USR_ID       = :usr_id,
                 @CHNL_CD      = :chnl_cd
        """)

        db.execute(
            sql,
            {
                "clss_tp_cd": payload.clssTpCd,
                "clss_cd": payload.clssCd,
                "clss_desc": payload.clssDesc,
                "use_end_dt": payload.useEndDt,
                "clss_ord_seq": payload.clssOrdSeq,
                "delt_flg": payload.deltFlg,
                "usr_id": login_usr_id,
                "chnl_cd": chnl_cd,
            },
        )

        db.commit()

        return SysCdDtlUpdateResponse(message="시스템분류코드 디테일이 수정되었습니다.")