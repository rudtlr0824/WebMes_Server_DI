from sqlalchemy import text
from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_aprv_list_schema import SalRtnAprvListItem


class SalRtnAprvListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, **filters) -> list[SalRtnAprvListItem]:
        params = {"chnl_cd": chnl_cd, **filters}
        rows = db.execute(text('EXEC dbo.SP_SAL_RTN_APRV_LIST @CHNL_CD = :chnl_cd, @FM_DT = :fm_dt, @TO_DT = :to_dt, @AREA_CD = :area_cd, @CO_NO = :co_no, @RTN_ST = :rtn_st'), params).mappings().all()
        return [SalRtnAprvListItem(**{
            "orgLotNo": row.get("ORG_LOT_NO"),
            "aprvPossFlg": row.get("APRV_POSS_FLG"),
            "undoPossFlg": row.get("UNDO_POSS_FLG"),
            "rtnInaudDt": row.get("RTN_INAUD_DT"),
            "rn": row.get("RN"),
            "rtnNo": row.get("RTN_NO"),
            "rtnSeq": row.get("RTN_SEQ"),
            "rtnDt": row.get("RTN_DT"),
            "areaCd": row.get("AREA_CD"),
            "coNo": row.get("CO_NO"),
            "coNm": row.get("CO_NM"),
            "rtnUsrId": row.get("RTN_USR_ID"),
            "mastRtnRmk": row.get("MAST_RTN_RMK"),
            "orgInsrlNo": row.get("ORG_INSRL_NO"),
            "orgInsrlSeq": row.get("ORG_INSRL_SEQ"),
            "orgInaudDt": row.get("ORG_INAUD_DT"),
            "orgOutQty": row.get("ORG_OUT_QTY"),
            "orgLocCd": row.get("ORG_LOC_CD"),
            "slRlseNo": row.get("SL_RLSE_NO"),
            "slRlseSeq": row.get("SL_RLSE_SEQ"),
            "itmCd": row.get("ITM_CD"),
            "itmNm": row.get("ITM_NM"),
            "itmSzNm": row.get("ITM_SZ_NM"),
            "rtnQty": row.get("RTN_QTY"),
            "rtnPrc": row.get("RTN_PRC"),
            "rtnSupplyAmt": row.get("RTN_SUPPLY_AMT"),
            "rtnTaxAmt": row.get("RTN_TAX_AMT"),
            "rtnAmt": row.get("RTN_AMT"),
            "rtnRsnCd": row.get("RTN_RSN_CD"),
            "rtnRsn": row.get("RTN_RSN"),
            "rtnRmk": row.get("RTN_RMK"),
            "rtnSt": row.get("RTN_ST"),
            "rtnStNm": row.get("RTN_ST_NM"),
            "rtnLocCd": row.get("RTN_LOC_CD"),
            "rtnInaudNo": row.get("RTN_INAUD_NO"),
            "rtnInaudSeq": row.get("RTN_INAUD_SEQ"),
            "aprvUsrId": row.get("APRV_USR_ID"),
            "aprvDt": row.get("APRV_DT"),
            "creUsrId": row.get("CRE_USR_ID"),
            "creDt": row.get("CRE_DT"),
            "updUsrId": row.get("UPD_USR_ID"),
            "updDt": row.get("UPD_DT"),
        }) for row in rows]
