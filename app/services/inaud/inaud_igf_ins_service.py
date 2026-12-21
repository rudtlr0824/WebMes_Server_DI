from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igf_ins_schema import (
    InaudIgfInsertRequest,
    InaudIgfInsertResponse,
)


class InaudIgfInsertService:
    """
    생산불출 추가 서비스
    """

    @staticmethod
    def insert(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudIgfInsertRequest,
    ) -> InaudIgfInsertResponse:
        """
        생산불출번호 채번 후 마스터와 상세 한 건을 등록한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        area_cd = req.areaCd.strip() if req.areaCd else ""
        loc_cd = req.locCd.strip() if req.locCd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not area_cd:
            raise ValueError("창고 또는 사업장 코드는 필수입니다.")

        if req.inaudDt is None:
            raise ValueError("생산불출일자는 필수입니다.")

        if not loc_cd:
            raise ValueError("재고 위치코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGF_INSERT
                 @CHNL_CD      = :chnl_cd,
                 @AREA_CD      = :area_cd,
                 @INAUD_DT     = :inaud_dt,
                 @RQST_EMPE_ID = :rqst_empe_id,
                 @INAUD_RMK    = :inaud_rmk,
                 @CO_NO        = :co_no,
                 @LOC_CD       = :loc_cd,
                 @ITM_CD       = :itm_cd,
                 @INAUD_QTY    = :inaud_qty,
                 @ORD_NO       = :ord_no,
                 @ORD_SEQ      = :ord_seq,
                 @IMP_ITM_PRC  = :imp_itm_prc,
                 @IMP_ITM_AMT  = :imp_itm_amt,
                 @ROUT_CD      = :rout_cd,
                 @ALTR_ITM_CD  = :altr_itm_cd,
                 @LOT_NO       = :lot_no,
                 @INSP_NO      = :insp_no,
                 @LOT_DIV_NO   = :lot_div_no,
                 @CRE_USR_ID   = :cre_usr_id,
                 @UPD_USR_ID   = :upd_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "area_cd": area_cd,
                    "inaud_dt": req.inaudDt,
                    "rqst_empe_id": req.rqstEmpeId,
                    "inaud_rmk": req.inaudRmk,
                    "co_no": req.coNo,
                    "loc_cd": loc_cd,
                    "itm_cd": req.itmCd,
                    "inaud_qty": req.inaudQty,
                    "ord_no": req.ordNo,
                    "ord_seq": req.ordSeq,
                    "imp_itm_prc": req.impItmPrc,
                    "imp_itm_amt": req.impItmAmt,
                    "rout_cd": req.routCd,
                    "altr_itm_cd": req.altrItmCd,
                    "lot_no": req.lotNo,
                    "insp_no": req.inspNo,
                    "lot_div_no": req.lotDivNo,
                    "cre_usr_id": usr_id,
                    "upd_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "생산불출 등록 결과를 확인할 수 없습니다."
                )

            db.commit()

            return InaudIgfInsertResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
