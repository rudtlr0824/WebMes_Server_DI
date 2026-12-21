from datetime import datetime

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_pre_trck_schema import (
    InaudLotPreTrckItem,
    InaudLotPreTrckResponse,
)


class InaudLotPreTrckService:
    """
    LOT 정추적 수주정보 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
        prod_pln_dt: str,
    ) -> InaudLotPreTrckResponse:
        """
        작업지시 기준일자 이후의 LOT에 연결된 수주정보를 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""
        prod_pln_dt = prod_pln_dt.strip() if prod_pln_dt else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        if len(prod_pln_dt) != 8 or not prod_pln_dt.isdigit():
            raise ValueError("작업지시 기준일자는 YYYYMMDD 형식이어야 합니다.")

        try:
            datetime.strptime(prod_pln_dt, "%Y%m%d")
        except ValueError as exc:
            raise ValueError("유효한 작업지시 기준일자를 입력해 주세요.") from exc

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_PRE_TRCK
                 @CHNL_CD     = :chnl_cd,
                 @PROD_PLN_DT = :prod_pln_dt
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
                "prod_pln_dt": prod_pln_dt,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotPreTrckItem(
                slRlseNo=row.get("SL_RLSE_NO"),
                coNm=row.get("CO_NM"),
            )
            for row in rows
        ]

        return InaudLotPreTrckResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
