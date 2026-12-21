from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_bck_trck_lot_list_schema import (
    InaudLotBckTrckLotListResponse,
)
from app.services.inaud.inaud_lot_bck_trck_lot_list_service import (
    InaudLotBckTrckLotListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 역추적"],
)


@router.get(
    "/lot/back-track/lot/list",
    response_model=InaudLotBckTrckLotListResponse,
    summary="LOT 역추적 보유 LOT 조회",
    description=(
        "LOT 역추적 메뉴에서 선택한 품목코드를 기준으로 TB_INVT_LOTSTK에 "
        "등록된 LOT별 입고수량, 출고수량, 현재잔량 및 입고일자를 조회합니다. "
        "현재잔량은 IN_QTY - OUT_QTY이며 입고일자는 YYYY-MM-DD 문자열로 반환합니다."
    ),
)
def get_inaud_lot_bck_trck_lot_list(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=20,
        description="LOT 목록을 조회할 품목코드",
        examples=["MAT001"],
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotBckTrckLotListResponse:
    """
    LOT 역추적 보유 LOT 조회
    """

    try:
        return InaudLotBckTrckLotListService.get_list(
            db=db,
            itm_cd=itm_cd,
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "LOT 역추적 보유 LOT 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
