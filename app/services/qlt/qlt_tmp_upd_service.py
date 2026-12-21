from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_tmp_upd_schema import (
    QltTmpUpdRequest,
    QltTmpUpdResponse,
)


class QltTmpUpdService:
    """
    수입검사 품질검사 결과 수정 서비스
    """

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        req: QltTmpUpdRequest,
    ) -> QltTmpUpdResponse:
        """
        가입고번호와 순번을 기준으로 수입검사 품질검사 결과를 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        inaud_tmp_no = req.inaudTmpNo.strip() if req.inaudTmpNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not inaud_tmp_no:
            raise ValueError("가입고번호는 필수입니다.")

        if req.inaudTmpSeq is None or req.inaudTmpSeq <= 0:
            raise ValueError("가입고순번은 1 이상이어야 합니다.")

        sql = text("""
            EXEC dbo.SP_QLT_TMP_UPD
                 @CHNL_CD       = :chnl_cd,
                 @INAUD_TMP_NO  = :inaud_tmp_no,
                 @INAUD_TMP_SEQ = :inaud_tmp_seq,
                 @MTRL_MAKE_DT  = :mtrl_make_dt,
                 @SZ_CD         = :sz_cd,
                 @SZ_VAL        = :sz_val,
                 @SZ_CD_2       = :sz_cd_2,
                 @SZ_CD_3       = :sz_cd_3,
                 @SZ_CD_4       = :sz_cd_4,
                 @SZ_CD_5       = :sz_cd_5,
                 @SZ_VAL_2      = :sz_val_2,
                 @SZ_VAL_3      = :sz_val_3,
                 @SZ_VAL_4      = :sz_val_4,
                 @SZ_VAL_5      = :sz_val_5,
                 @SZ_INSP_FLG   = :sz_insp_flg,
                 @PAINT_THCK    = :paint_thck,
                 @INSP_DT       = :insp_dt,
                 @INSP_FLG      = :insp_flg,
                 @ITM_RMK       = :itm_rmk,
                 @BAD_QTY       = :bad_qty,
                 @GD_QTY        = :gd_qty,
                 @BAD_CD        = :bad_cd,
                 @INSP_CD       = :insp_cd
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "inaud_tmp_no": inaud_tmp_no,
                    "inaud_tmp_seq": req.inaudTmpSeq,
                    "mtrl_make_dt": req.mtrlMakeDt,
                    "sz_cd": req.szCd,
                    "sz_val": req.szVal,
                    "sz_cd_2": req.szCd2,
                    "sz_cd_3": req.szCd3,
                    "sz_cd_4": req.szCd4,
                    "sz_cd_5": req.szCd5,
                    "sz_val_2": req.szVal2,
                    "sz_val_3": req.szVal3,
                    "sz_val_4": req.szVal4,
                    "sz_val_5": req.szVal5,
                    "sz_insp_flg": req.szInspFlg,
                    "paint_thck": req.paintThck,
                    "insp_dt": req.inspDt,
                    "insp_flg": req.inspFlg,
                    "itm_rmk": req.itmRmk,
                    "bad_qty": req.badQty,
                    "gd_qty": req.gdQty,
                    "bad_cd": req.badCd,
                    "insp_cd": req.inspCd,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "수입검사 품질검사 결과 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return QltTmpUpdResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
