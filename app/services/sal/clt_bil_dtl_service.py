from decimal import Decimal
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.sal.clt_bil_dtl_schema import CltBilDtlItem, CltBilDtlResponse


class CltBilDtlService:
    @staticmethod
    def get_detail(*, db: Session, chnl_cd: str, area_cd: str, clt_bil_no: str) -> CltBilDtlResponse | None:
        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        area_cd = area_cd.strip() if area_cd else ""
        clt_bil_no = clt_bil_no.strip() if clt_bil_no else ""
        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")
        if not area_cd or not clt_bil_no:
            raise ValueError("영업지역코드와 수금번호는 필수입니다.")

        sql = text("""
            EXEC dbo.SP_SAL_CLT_BIL_DTL_LIST
                 @CHNL_CD = :chnl_cd,
                 @AREA_CD = :area_cd,
                 @CLT_BIL_NO = :clt_bil_no
        """)
        rows = db.execute(sql, {"chnl_cd": chnl_cd, "area_cd": area_cd, "clt_bil_no": clt_bil_no}).mappings().all()
        if not rows:
            return None

        master = rows[0]
        details = [
            CltBilDtlItem(
                cltDcAmt=row.get("CLT_DC_AMT") if row.get("CLT_DC_AMT") is not None else Decimal("0"),
                settleAmt=row.get("SETTLE_AMT"),
                totalDcAmt=row.get("TOTAL_DC_AMT") if row.get("TOTAL_DC_AMT") is not None else Decimal("0"),
                otherDcAmt=row.get("OTHER_DC_AMT") if row.get("OTHER_DC_AMT") is not None else Decimal("0"),
                totalSettleAmt=row.get("TOTAL_SETTLE_AMT"),
                rn=row.get("RN"), cltBilSeq=row.get("CLT_BIL_SEQ"),
                slRlseNo=row.get("SL_RLSE_NO"), slRlseDt=row.get("SL_RLSE_DT"),
                supplyAmt=row.get("SUPPLY_AMT"), taxAmt=row.get("TAX_AMT"), slAmt=row.get("SL_AMT"),
                cltAmt=row.get("CLT_AMT"), cltRmk=row.get("CLT_RMK"),
                totalCltAmt=row.get("TOTAL_CLT_AMT"), otherCltAmt=row.get("OTHER_CLT_AMT"),
                rmnAmt=row.get("RMN_AMT"), maxEditAmt=row.get("MAX_EDIT_AMT"),
            )
            for row in rows
            if row.get("CLT_BIL_SEQ") is not None and row.get("SL_RLSE_NO") is not None
        ]
        return CltBilDtlResponse(
            cltBilCd=master.get("CLT_BIL_CD"),
            cltDcRt=master.get("CLT_DC_RT"),
            mstCltDcAmt=master.get("MST_CLT_DC_AMT") if master.get("MST_CLT_DC_AMT") is not None else Decimal("0"),
            lossFlg=master.get("LOSS_FLG"),
            mstSettleAmt=master.get("MST_SETTLE_AMT"),
            cltBilNo=master.get("CLT_BIL_NO"), cltBilDt=master.get("CLT_BIL_DT"),
            areaCd=master.get("AREA_CD"), coNo=master.get("CO_NO"), coNm=master.get("CO_NM"),
            cltCd=master.get("CLT_CD"), bankAcctCd=master.get("BANK_ACCT_CD"),
            bankAcctNm=master.get("BANK_ACCT_NM"), cltUsrNm=master.get("CLT_USR_NM"),
            mstCltAmt=master.get("MST_CLT_AMT"), bilRmk=master.get("BIL_RMK"),
            creUsrId=master.get("CRE_USR_ID"), creDt=master.get("CRE_DT"),
            updUsrId=master.get("UPD_USR_ID"), updDt=master.get("UPD_DT"), details=details,
        )
