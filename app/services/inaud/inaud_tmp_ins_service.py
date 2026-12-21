from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_tmp_ins_schema import (
    InaudTmpInsertRequest,
    InaudTmpInsertResponse,
)


class InaudTmpInsertService:
    """
    발주 가입고 등록 서비스
    """

    @staticmethod
    def insert(
        *,
        db: Session,
        chnl_cd: str,
        usr_id: str,
        req: InaudTmpInsertRequest,
    ) -> InaudTmpInsertResponse:
        """
        가입고번호와 순번을 생성하여 발주 가입고 한 건을 등록한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        usr_id = usr_id.strip() if usr_id else ""
        area_cd = req.areaCd.strip() if req.areaCd else ""
        pur_ord_no = req.purOrdNo.strip() if req.purOrdNo else ""
        co_cd = req.coCd.strip() if req.coCd else ""
        loc_cd = req.locCd.strip() if req.locCd else ""
        itm_cd = req.itmCd.strip() if req.itmCd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if not usr_id:
            raise ValueError("로그인 사용자 ID를 확인할 수 없습니다.")

        if not area_cd:
            raise ValueError("사업장/영역코드는 필수입니다.")

        if req.inaudDt is None:
            raise ValueError("가입고일자는 필수입니다.")

        if not pur_ord_no:
            raise ValueError("발주번호는 필수입니다.")

        if req.purOrdSeq is None:
            raise ValueError("발주순번은 필수입니다.")

        if not co_cd:
            raise ValueError("거래처코드는 필수입니다.")

        if not loc_cd:
            raise ValueError("창고코드는 필수입니다.")

        if not itm_cd:
            raise ValueError("품목코드는 필수입니다.")

        if req.itmQty is None:
            raise ValueError("가입고 등록수량은 필수입니다.")

        if req.purInQty is None:
            raise ValueError("LOT 생성 함수 전달 수량은 필수입니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_TMP_INS
                 @CHNL_CD     = :chnl_cd,
                 @AREA_CD     = :area_cd,
                 @INAUD_DT    = :inaud_dt,
                 @PUR_ORD_NO  = :pur_ord_no,
                 @PUR_ORD_SEQ = :pur_ord_seq,
                 @CO_CD       = :co_cd,
                 @LOC_CD      = :loc_cd,
                 @ITM_CD      = :itm_cd,
                 @ITM_QTY     = :itm_qty,
                 @PUR_IN_QTY  = :pur_in_qty,
                 @ITM_RMK     = :itm_rmk,
                 @CO_UT_PRC   = :co_ut_prc,
                 @LOT_CD      = :lot_cd,
                 @CRE_USR_ID  = :cre_usr_id,
                 @UPD_USR_ID  = :upd_usr_id
        """)

        try:
            result = db.execute(
                sql,
                {
                    "chnl_cd": chnl_cd,
                    "area_cd": area_cd,
                    "inaud_dt": req.inaudDt.isoformat(),
                    "pur_ord_no": pur_ord_no,
                    "pur_ord_seq": req.purOrdSeq,
                    "co_cd": co_cd,
                    "loc_cd": loc_cd,
                    "itm_cd": itm_cd,
                    "itm_qty": req.itmQty,
                    "pur_in_qty": req.purInQty,
                    "itm_rmk": req.itmRmk,
                    "co_ut_prc": req.coUtPrc,
                    "lot_cd": req.lotCd,
                    "cre_usr_id": usr_id,
                    "upd_usr_id": usr_id,
                },
            )

            row = result.mappings().first()

            if row is None:
                raise RuntimeError("발주 가입고 등록 결과를 확인할 수 없습니다.")

            db.commit()

            return InaudTmpInsertResponse(
                rtnCd=row.get("RTN_CD"),
                rtnMsg=row.get("RTN_MSG"),
                chnlCd=row.get("CHNL_CD"),
                inaudTmpNo=row.get("INAUD_TMP_NO"),
                inaudTmpSeq=row.get("INAUD_TMP_SEQ"),
                lotCd=row.get("LOT_CD"),
                lotResult=row.get("LOT_RESULT"),
            )

        except Exception:
            db.rollback()
            raise
