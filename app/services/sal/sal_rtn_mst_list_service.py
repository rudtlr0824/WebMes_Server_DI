from sqlalchemy import text
from sqlalchemy.orm import Session
from app.schemas.sal.sal_rtn_mst_list_schema import SalRtnMstListItem


class SalRtnMstListService:
    @staticmethod
    def get_list(*, db: Session, chnl_cd: str, **filters) -> list[SalRtnMstListItem]:
        params = {"chnl_cd": chnl_cd, **filters}
        rows = db.execute(text('EXEC dbo.SP_SAL_RTN_MST_LIST @CHNL_CD = :chnl_cd, @FM_DT = :fm_dt, @TO_DT = :to_dt, @AREA_CD = :area_cd, @CO_NO = :co_no, @RTN_NO = :rtn_no, @RTN_ST = :rtn_st'), params).mappings().all()
        return [SalRtnMstListItem(**{
            "rn": row.get("RN"),
            "rtnNo": row.get("RTN_NO"),
            "rtnDt": row.get("RTN_DT"),
            "areaCd": row.get("AREA_CD"),
            "coNo": row.get("CO_NO"),
            "coNm": row.get("CO_NM"),
            "rtnUsrId": row.get("RTN_USR_ID"),
            "rtnRmk": row.get("RTN_RMK"),
            "dtlCnt": row.get("DTL_CNT"),
            "waitCnt": row.get("WAIT_CNT"),
            "aprvCnt": row.get("APRV_CNT"),
            "cancelCnt": row.get("CANCEL_CNT"),
            "rtnQty": row.get("RTN_QTY"),
            "waitQty": row.get("WAIT_QTY"),
            "aprvQty": row.get("APRV_QTY"),
            "rtnSupplyAmt": row.get("RTN_SUPPLY_AMT"),
            "rtnTaxAmt": row.get("RTN_TAX_AMT"),
            "rtnAmt": row.get("RTN_AMT"),
            "rtnSt": row.get("RTN_ST"),
            "rtnStNm": row.get("RTN_ST_NM"),
            "creUsrId": row.get("CRE_USR_ID"),
            "creDt": row.get("CRE_DT"),
            "updUsrId": row.get("UPD_USR_ID"),
            "updDt": row.get("UPD_DT"),
        }) for row in rows]
