from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_stk_list_schema import (
    InaudLotStkListResponse,
)
from app.services.inaud.inaud_lot_stk_list_service import (
    InaudLotStkListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT재고"],
)


@router.get(
    "/lot/stock/list",
    response_model=InaudLotStkListResponse,
    summary="LOT재고 상세 조회",
    description=(
        "LOT재고 메뉴에서 마스터 품목을 선택했을 때 해당 품목의 LOT별 "
        "입고수량, 출고수량, 현재재고수량 및 입고일자를 조회합니다. "
        "현재재고수량은 IN_QTY - OUT_QTY이며 IN_DT는 원본값으로 반환합니다."
    ),
)
def get_inaud_lot_stk_list(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=20,
        description="LOT 재고내역을 조회할 품목코드",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotStkListResponse:
    """
    LOT재고 상세 조회
    """

    try:
        return InaudLotStkListService.get_list(
            db=db,
            itm_cd=itm_cd,
        )

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "LOT재고 상세 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
