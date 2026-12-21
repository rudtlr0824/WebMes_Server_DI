from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_rgu_ins_schema import (
    InaudRguInsertRequest,
    InaudRguInsertResponse,
)


class InaudRguInsertService:
    """
    발주 정입고 등록 서비스
    """

    @staticmethod
    def insert(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudRguInsertRequest,
    ) -> InaudRguInsertResponse:
        """
        정입고번호 채번 후 마스터와 상세 한 건을 등록한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        co_no = req.coNo.strip() if req.coNo else ""
        loc_cd = req.locCd.strip() if req.locCd else ""
        itm_cd = req.itmCd.strip() if req.itmCd else ""
        ord_no = req.ordNo.strip() if req.ordNo else ""
        prv_ord_no = req.prvOrdNo.strip() if req.prvOrdNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if req.inaudDt is None:
            raise ValueError("정입고일자는 필수입니다.")

        if not co_no:
            raise ValueError("거래처코드는 필수입니다.")

        if not loc_cd:
            raise ValueError("입고 창고코드는 필수입니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        if req.inaudQty is None:
            raise ValueError("정입고수량은 필수입니다.")

        if not ord_no:
            raise ValueError("발주번호는 필수입니다.")

        if req.ordSeq is None:
            raise ValueError("발주순번은 필수입니다.")

        if not prv_ord_no:
            raise ValueError("원본 가입고번호는 필수입니다.")

        if req.prvOrdSeq is None:
            raise ValueError("원본 가입고순번은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_RGU_INS
                 @CHNL_CD     = :chnl_cd,
                 @INAUD_DT    = :inaud_dt,
                 @INAUD_RMK   = :inaud_rmk,
                 @CO_NO       = :co_no,
                 @ORD_TP_CD   = :ord_tp_cd,
                 @LOC_CD      = :loc_cd,
                 @ITM_CD      = :itm_cd,
                 @INAUD_QTY   = :inaud_qty,
                 @ORD_NO      = :ord_no,
                 @ORD_SEQ     = :ord_seq,
                 @INAUD_PRC   = :inaud_prc,
                 @INAUD_AMT   = :inaud_amt,
                 @PRV_ORD_NO  = :prv_ord_no,
                 @PRV_ORD_SEQ = :prv_ord_seq,
                 @CRE_USR_ID  = :cre_usr_id,
                 @UPD_USR_ID  = :upd_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "inaud_dt": req.inaudDt,
                    "inaud_rmk": req.inaudRmk,
                    "co_no": co_no,
                    "ord_tp_cd": req.ordTpCd,
                    "loc_cd": loc_cd,
                    "itm_cd": itm_cd,
                    "inaud_qty": req.inaudQty,
                    "ord_no": ord_no,
                    "ord_seq": req.ordSeq,
                    "inaud_prc": req.inaudPrc,
                    "inaud_amt": req.inaudAmt,
                    "prv_ord_no": prv_ord_no,
                    "prv_ord_seq": req.prvOrdSeq,
                    "cre_usr_id": usr_id,
                    "upd_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("발주 정입고 등록 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudRguInsertResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                chnlCd=row.get("CHNL_CD"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
