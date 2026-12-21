from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_sl_out_insp_upd_schema import (
    QltSlOutInspUpdRequest,
    QltSlOutInspUpdResponse,
)


class QltSlOutInspUpdService:
    """
    출하검사 품질검사 결과 수정 서비스
    """

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltSlOutInspUpdRequest,
    ) -> QltSlOutInspUpdResponse:
        """
        출하번호와 순번을 기준으로 출하검사 품질검사 결과를 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        sl_rlse_no = req.slRlseNo.strip() if req.slRlseNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not sl_rlse_no:
            raise ValueError("출하번호는 필수입니다.")

        if req.slRlseSeq is None or req.slRlseSeq <= 0:
            raise ValueError("출하순번은 1 이상이어야 합니다.")

        if req.inspFlg is not None and req.inspFlg not in ("Y", "N"):
            raise ValueError("검사결과는 Y 또는 N만 입력할 수 있습니다.")

        sql = text("""
            EXEC dbo.SP_QLT_SL_OUT_INSP_UPD
                 @CHNL_CD     = :chnl_cd,
                 @SL_RLSE_NO  = :sl_rlse_no,
                 @SL_RLSE_SEQ = :sl_rlse_seq,
                 @INSP_DT     = :insp_dt,
                 @INSP_FLG    = :insp_flg,
                 @INSP_QTY    = :insp_qty,
                 @ITM_RMK     = :itm_rmk,
                 @UPD_USR_ID  = :upd_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "sl_rlse_no": sl_rlse_no,
                    "sl_rlse_seq": req.slRlseSeq,
                    "insp_dt": req.inspDt,
                    "insp_flg": req.inspFlg,
                    "insp_qty": req.inspQty,
                    "itm_rmk": req.itmRmk,
                    "upd_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "출하검사 품질검사 결과 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return QltSlOutInspUpdResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                slRlseNo=row.get("SL_RLSE_NO"),
                slRlseSeq=row.get("SL_RLSE_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
