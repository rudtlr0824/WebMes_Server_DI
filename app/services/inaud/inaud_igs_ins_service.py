from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_igs_ins_schema import (
    InaudIgsInsertRequest,
    InaudIgsInsertResponse,
)


class InaudIgsInsertService:
    """
    판매등록 실행 서비스
    """

    @staticmethod
    def insert(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudIgsInsertRequest,
    ) -> InaudIgsInsertResponse:
        """
        판매등록 상세와 판매출고 수불이력을 하나의 업무로 등록한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        sl_rlse_no = req.slRlseNo.strip() if req.slRlseNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not sl_rlse_no:
            raise ValueError("수주번호는 필수입니다.")

        if req.slRlseSeq is None:
            raise ValueError("수주순번은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_IGS_INSERT
                 @CHNL_CD        = :chnl_cd,
                 @SL_RLSE_DT     = :sl_rlse_dt,
                 @SL_RLSE_NO     = :sl_rlse_no,
                 @SL_RLSE_SEQ    = :sl_rlse_seq,
                 @ITM_QTY        = :itm_qty,
                 @SL_ITM_PRC_VAL = :sl_itm_prc_val,
                 @ITM_AMT        = :itm_amt,
                 @SL_ITM_RMK     = :sl_itm_rmk,
                 @CRE_USR_ID     = :cre_usr_id,
                 @UPD_USR_ID     = :upd_usr_id,
                 @LOT_NO         = :lot_no
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "sl_rlse_dt": req.slRlseDt,
                    "sl_rlse_no": sl_rlse_no,
                    "sl_rlse_seq": req.slRlseSeq,
                    "itm_qty": req.itmQty,
                    "sl_itm_prc_val": req.slItmPrcVal,
                    "itm_amt": req.itmAmt,
                    "sl_itm_rmk": req.slItmRmk,
                    "cre_usr_id": usr_id,
                    "upd_usr_id": usr_id,
                    "lot_no": req.lotNo,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("판매등록 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudIgsInsertResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                chnlCd=row.get("CHNL_CD"),
                rlseCmdNo=row.get("RLSE_CMD_NO"),
                rlseCmdSeq=row.get("RLSE_CMD_SEQ"),
                rValue=row.get("R_VALUE"),
            )

        except Exception:
            db.rollback()
            raise
