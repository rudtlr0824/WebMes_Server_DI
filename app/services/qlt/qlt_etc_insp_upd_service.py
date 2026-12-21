from sqlalchemy.orm import Session

from app.schemas.qlt.qlt_etc_insp_upd_schema import (
    QltEtcInspUpdRequest,
    QltEtcInspUpdResponse,
)


class QltEtcInspUpdService:
    """
    기타작업검사 품질검사 결과 수정 서비스
    """

    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: QltEtcInspUpdRequest,
    ) -> QltEtcInspUpdResponse:
        """
        LOT 분할번호와 순번을 기준으로 기타작업검사 품질검사 결과를 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        lot_div_no = req.lotDivNo.strip() if req.lotDivNo else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not lot_div_no:
            raise ValueError("LOT 분할번호는 필수입니다.")

        if req.lotDivSeq is None or req.lotDivSeq <= 0:
            raise ValueError("LOT 분할순번은 1 이상이어야 합니다.")

        # TB_PROD_LOT_DIV 트리거(INSP_FLG_UPD 2)가 UPDATE 시 자체 SELECT 결과셋을
        # 먼저 반환하므로, 결과셋을 순회하며 RTN_CD가 있는 결과를 찾는다.
        sql = """
            EXEC dbo.SP_QLT_ETC_INSP_UPD
                 @CHNL_CD       = ?,
                 @LOT_DIV_NO    = ?,
                 @LOT_DIV_SEQ   = ?,
                 @MTRL_MAKE_DT  = ?,
                 @INSP_DT       = ?,
                 @INSP_FLG      = ?,
                 @INSP_DESC     = ?,
                 @UPD_USR_ID    = ?,
                 @PRSS_INSP_FLG = ?,
                 @BAD_QTY       = ?,
                 @GD_QTY        = ?,
                 @BAD_CD        = ?,
                 @LOT_NO        = ?
        """

        try:
            cur = db.connection().connection.cursor()
            cur.execute(
                sql,
                (
                    chnl_cd,
                    lot_div_no,
                    req.lotDivSeq,
                    req.mtrlMakeDt,
                    req.inspDt,
                    req.inspFlg,
                    req.inspDesc,
                    usr_id,
                    req.prssInspFlg,
                    req.badQty,
                    req.gdQty,
                    req.badCd,
                    req.lotNo,
                ),
            )

            row = None
            while True:
                if cur.description:
                    cols = [desc[0].upper() for desc in cur.description]
                    rows = cur.fetchall()
                    if row is None and rows and "RTN_CD" in cols:
                        row = dict(zip(cols, rows[0]))
                if not cur.nextset():
                    break

            cur.close()

            if row is None:
                raise RuntimeError(
                    "기타작업검사 품질검사 결과 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return QltEtcInspUpdResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                lotDivNo=row.get("LOT_DIV_NO"),
                lotDivSeq=row.get("LOT_DIV_SEQ"),
            )

        except Exception:
            db.rollback()
            raise
