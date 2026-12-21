from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.inaud.inaud_lot_bck_trck_schema import (
    InaudLotBckTrckItem,
    InaudLotBckTrckResponse,
)


class InaudLotBckTrckService:
    """
    LOT 역추적 품목 조회 서비스
    """

    @staticmethod
    def get_list(
        *,
        db: Session,
        chnl_cd: str,
    ) -> InaudLotBckTrckResponse:
        """
        로그인 채널의 품목 중 LOT 재고 이력이 존재하는 품목을 조회한다.
        """

        chnl_cd = chnl_cd.strip() if chnl_cd else ""

        if not chnl_cd:
            raise ValueError("로그인 채널코드를 확인할 수 없습니다.")

        sql = text("""
            EXEC dbo.SP_INAUD_LOT_BCK_TRCK
                 @CHNL_CD = :chnl_cd
        """)

        result = db.execute(
            sql,
            {
                "chnl_cd": chnl_cd,
            },
        )

        rows = result.mappings().all()

        data = [
            InaudLotBckTrckItem(
                itmCd=row.get("ITM_CD"),
                itmNm=row.get("ITM_NM"),
                itmSzNm=row.get("ITM_SZ_NM"),
            )
            for row in rows
        ]

        return InaudLotBckTrckResponse(
            rtnCd="OK",
            rtnMsg="조회 완료",
            data=data,
        )
