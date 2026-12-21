from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igf_upd_schema import (
    InaudIgfUpdateRequest,
    InaudIgfUpdateResponse,
)


class InaudIgfUpdateService:
    """
    생산불출 수정 서비스
    """

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        insrl_no: str,
        insrl_seq: Decimal,
        req: InaudIgfUpdateRequest,
    ) -> InaudIgfUpdateResponse:
        """
        생산불출 마스터와 상세 한 건을 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        insrl_no = insrl_no.strip() if insrl_no else ""
        loc_cd = req.locCd.strip() if req.locCd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not insrl_no:
            raise ValueError("생산불출번호는 필수입니다.")

        if insrl_seq is None:
            raise ValueError("생산불출 상세 순번은 필수입니다.")

        if not loc_cd:
            raise ValueError("재고 위치코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGF_UPDATE
                 @CHNL_CD      = :chnl_cd,
                 @INSRL_NO     = :insrl_no,
                 @INSRL_SEQ    = :insrl_seq,
                 @INAUD_DT     = :inaud_dt,
                 @CO_CD        = :co_cd,
                 @INAUD_CLZ_DT = :inaud_clz_dt,
                 @INAUD_RMK    = :inaud_rmk,
                 @ITM_CD       = :itm_cd,
                 @INAUD_QTY    = :inaud_qty,
                 @LOC_CD       = :loc_cd,
                 @CO_NO        = :co_no,
                 @INAUD_PRC    = :inaud_prc,
                 @INAUD_AMT    = :inaud_amt,
                 @ROUT_CD      = :rout_cd,
                 @ALTR_ITM_CD  = :altr_itm_cd,
                 @CLZ_FLG      = :clz_flg,
                 @INAUD_FLG    = :inaud_flg,
                 @UPD_USR_ID   = :upd_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "insrl_seq": insrl_seq,
                    "inaud_dt": req.inaudDt,
                    "co_cd": req.coCd,
                    "inaud_clz_dt": req.inaudClzDt,
                    "inaud_rmk": req.inaudRmk,
                    "itm_cd": req.itmCd,
                    "inaud_qty": req.inaudQty,
                    "loc_cd": loc_cd,
                    "co_no": req.coNo,
                    "inaud_prc": req.inaudPrc,
                    "inaud_amt": req.inaudAmt,
                    "rout_cd": req.routCd,
                    "altr_itm_cd": req.altrItmCd,
                    "clz_flg": req.clzFlg,
                    "inaud_flg": req.inaudFlg,
                    "upd_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "생산불출 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return InaudIgfUpdateResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
