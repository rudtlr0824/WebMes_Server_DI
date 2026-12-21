from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inuad_dtl_upd_schema import (
    InaudDtlUpdateRequest,
    InaudDtlUpdateResponse,
)


class InaudDtlUpdateService:
    """
    품목입출고 상세 수정 서비스
    """

    @staticmethod
    def _empty_to_none(value: str | None) -> str | None:
        """
        빈 문자열과 문자열 형태의 null을 Python None으로 변환한다.
        """

        if value is None:
            return None

        value = value.strip()

        if (
            value == ""
            or value.lower() in (
                "null",
                "none",
                "undefined",
            )
        ):
            return None

        return value


    @staticmethod
    def update(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudDtlUpdateRequest,
    ) -> InaudDtlUpdateResponse:
        """
        품목입출고 상세 한 건을 수정한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        insrl_no = req.insrlNo.strip() if req.insrlNo else ""
        itm_cd = req.itmCd.strip() if req.itmCd else ""
        loc_cd = req.locCd.strip() if req.locCd else ""

        if not chnl_cd:
            raise ValueError(
                "로그인 채널코드를 확인할 수 없습니다."
            )

        if not usr_id:
            raise ValueError(
                "로그인 사용자 ID를 확인할 수 없습니다."
            )

        if not insrl_no:
            raise ValueError("수불번호는 필수입니다.")

        if req.insrlSeq is None:
            raise ValueError("수불 상세 순번은 필수입니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        if req.inaudQty is None:
            raise ValueError("입출고 수량은 필수입니다.")

        if not loc_cd:
            raise ValueError("재고 위치코드는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_DTL_UPDATE
                 @CHNL_CD        = :chnl_cd,
                 @INSRL_NO       = :insrl_no,
                 @INSRL_SEQ      = :insrl_seq,

                 @INAUD_CD       = :inaud_cd,
                 @ITM_CD         = :itm_cd,
                 @INAUD_QTY      = :inaud_qty,
                 @ORD_NO         = :ord_no,
                 @ORD_SEQ        = :ord_seq,
                 @INAUD_RMK      = :inaud_rmk,
                 @LOC_CD         = :loc_cd,
                 @CO_NO          = :co_no,
                 @INAUD_PRC      = :inaud_prc,
                 @INAUD_AMT      = :inaud_amt,
                 @ROUT_CD        = :rout_cd,
                 @ALTR_ITM_CD    = :altr_itm_cd,
                 @CLZ_FLG        = :clz_flg,
                 @SL_ORD_NO      = :sl_ord_no,
                 @SL_ORD_SEQ     = :sl_ord_seq,
                 @INAUD_RMN_QTY  = :inaud_rmn_qty,
                 @INAUD_FLG      = :inaud_flg,
                 @LOT_NO         = :lot_no,
                 @INSP_NO        = :insp_no,
                 @INP_LOT_NO     = :inp_lot_no,
                 @PRV_ORD_NO     = :prv_ord_no,
                 @PRV_ORD_SEQ    = :prv_ord_seq,
                 @USE_ITM_QTY    = :use_itm_qty,
                 @LOT_DIV_NO     = :lot_div_no,
                 @N1ST_ITM_SZ_NM = :n1st_itm_sz_nm,
                 @N2ND_ITM_SZ_NM = :n2nd_itm_sz_nm,

                 @LOGIN_USR_ID   = :login_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "insrl_no": insrl_no,
                    "insrl_seq": req.insrlSeq,

                    "inaud_cd": (
                        InaudDtlUpdateService._empty_to_none(
                            req.inaudCd
                        )
                    ),

                    "itm_cd": itm_cd,
                    "inaud_qty": req.inaudQty,

                    "ord_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.ordNo
                        )
                    ),

                    "ord_seq": req.ordSeq,

                    "inaud_rmk": (
                        InaudDtlUpdateService._empty_to_none(
                            req.inaudRmk
                        )
                    ),

                    "loc_cd": loc_cd,

                    "co_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.coNo
                        )
                    ),

                    "inaud_prc": req.inaudPrc,
                    "inaud_amt": req.inaudAmt,

                    "rout_cd": (
                        InaudDtlUpdateService._empty_to_none(
                            req.routCd
                        )
                    ),

                    "altr_itm_cd": (
                        InaudDtlUpdateService._empty_to_none(
                            req.altrItmCd
                        )
                    ),

                    "clz_flg": (
                        InaudDtlUpdateService._empty_to_none(
                            req.clzFlg
                        )
                    ),

                    "sl_ord_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.slOrdNo
                        )
                    ),

                    "sl_ord_seq": req.slOrdSeq,
                    "inaud_rmn_qty": req.inaudRmnQty,

                    "inaud_flg": (
                        InaudDtlUpdateService._empty_to_none(
                            req.inaudFlg
                        )
                    ),

                    "lot_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.lotNo
                        )
                    ),

                    "insp_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.inspNo
                        )
                    ),

                    "inp_lot_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.inpLotNo
                        )
                    ),

                    "prv_ord_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.prvOrdNo
                        )
                    ),

                    "prv_ord_seq": req.prvOrdSeq,
                    "use_itm_qty": req.useItmQty,

                    "lot_div_no": (
                        InaudDtlUpdateService._empty_to_none(
                            req.lotDivNo
                        )
                    ),

                    "n1st_itm_sz_nm": (
                        InaudDtlUpdateService._empty_to_none(
                            req.n1stItmSzNm
                        )
                    ),

                    "n2nd_itm_sz_nm": (
                        InaudDtlUpdateService._empty_to_none(
                            req.n2ndItmSzNm
                        )
                    ),

                    "login_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError(
                    "품목입출고 상세 수정 결과를 확인할 수 없습니다."
                )

            db.commit()

            return InaudDtlUpdateResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                insrlNo=row.get("INSRL_NO"),
                insrlSeq=row.get("INSRL_SEQ"),
                itmCd=row.get("ITM_CD"),
                inaudQty=row.get("INAUD_QTY"),
                inaudAmt=row.get("INAUD_AMT"),
            )

        except Exception:
            db.rollback()
            raise