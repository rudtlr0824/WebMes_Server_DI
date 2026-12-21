from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_mon_clz_list_schema import (
    InaudMonClzListItem,
    InaudMonClzListResponse,
)


class InaudMonClzListService:
    """
    월재고마감 리스트 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        fm_dt: str,
    ) -> InaudMonClzListResponse:
        """
        로그인 채널과 조회월을 기준으로 품목별 월재고를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        fm_dt = fm_dt.strip() if fm_dt else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if len(fm_dt) != 6 or not fm_dt.isdigit():
            raise ValueError("조회월은 YYYYMM 형식이어야 합니다.")

        try:
            datetime.strptime(fm_dt, "%Y%m")
        except ValueError as exc:
            raise ValueError("유효한 조회월을 입력해 주세요.") from exc

        sql = text("""
            EXEC dbo.SP_INAUD_MON_CLZ_LIST
                 @CHNL_CD = :chnl_cd,
                 @FM_DT   = :fm_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "fm_dt": fm_dt,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudMonClzListItem(
                rn=row.get("RN"),
                areaCd=row.get("AREA_CD"),
                itmGrpClssNm=row.get("ITM_GRP_CLSS_NM"),
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
                befQty=row.get("BEF_QTY"),
                befPrc=row.get("BEF_PRC"),
                befAmt=row.get("BEF_AMT"),
                inQty=row.get("IN_QTY"),
                inPrc=row.get("IN_PRC"),
                inAmt=row.get("IN_AMT"),
                ieQty=row.get("IE_QTY"),
                iePrc=row.get("IE_PRC"),
                ieAmt=row.get("IE_AMT"),
                outQty=row.get("OUT_QTY"),
                outPrc=row.get("OUT_PRC"),
                outAmt=row.get("OUT_AMT"),
                oeQty=row.get("OE_QTY"),
                oePrc=row.get("OE_PRC"),
                oeAmt=row.get("OE_AMT"),
                stkQty=row.get("STK_QTY"),
                stkPrc=row.get("STK_PRC"),
                stkAmt=row.get("STK_AMT"),
            )
            for row in rows
        ]

        return InaudMonClzListResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
