from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_tmp_bad_upd_schema import (
    QltTmpBadUpdRequest,
    QltTmpBadUpdResponse,
)


class QltTmpBadUpdService:
    """
    수입검사 불량유형 수정 서비스
    """

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltTmpBadUpdRequest,
    ) -> QltTmpBadUpdResponse:
        """
        검사번호, 순번, 불량코드, 구분을 기준으로 수입검사 불량유형을 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        insp_no = req.inspNo.strip() if req.inspNo else ""
        bad_cd = req.badCd.strip() if req.badCd else ""
        gbn = req.gbn.strip() if req.gbn else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not insp_no:
            raise ValueError("검사번호는 필수입니다.")

        if req.inspSeq is None or req.inspSeq <= 0:
            raise ValueError("검사순번은 1 이상이어야 합니다.")

        if not bad_cd:
            raise ValueError("불량코드는 필수입니다.")

        if not gbn:
            raise ValueError("구분은 필수입니다.")

        if req.itmQty is None:
            raise ValueError("불량수량은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_QLT_TMP_BAD_UPDATE
                 @CHNL_CD     = :chnl_cd,
                 @INSP_NO     = :insp_no,
                 @INSP_SEQ    = :insp_seq,
                 @BAD_CD      = :bad_cd,
                 @ITM_QTY     = :itm_qty,
                 @UPD_USR_ID  = :upd_usr_id,
                 @ITM_BAD_RMK = :itm_bad_rmk,
                 @GBN         = :gbn
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insp_no": insp_no,
                    "insp_seq": req.inspSeq,
                    "bad_cd": bad_cd,
                    "itm_qty": req.itmQty,
                    "upd_usr_id": usr_id,
                    "itm_bad_rmk": req.itmBadRmk,
                    "gbn": gbn,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "수입검사 불량유형 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return QltTmpBadUpdResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                inspNo=row.get("INSP_NO"),
                inspSeq=row.get("INSP_SEQ"),
                badCd=row.get("BAD_CD"),
                gbn=row.get("GBN"),
            )

        except Exception:
            db.rollback()
            raise
