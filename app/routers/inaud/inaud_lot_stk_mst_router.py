from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_stk_mst_schema import (
    InaudLotStkMstResponse,
)
from app.services.inaud.inaud_lot_stk_mst_service import (
    InaudLotStkMstService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT재고"],
)


@router.get(
    "/lot/stock/mast",
    response_model=InaudLotStkMstResponse,
    summary="LOT재고 품목별 현황 조회",
    description=(
        "LOT재고 메뉴의 마스터 화면에서 TB_INVT_LOTSTK의 LOT별 입고수량과 "
        "출고수량 차이를 품목별로 합산하여 현재 LOT 재고수량을 조회합니다. "
        "재고 계산식은 SUM(IN_QTY - OUT_QTY)입니다."
    ),
)
def get_inaud_lot_stk_mst(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotStkMstResponse:
    """
    LOT재고 품목별 현황 조회
    """

    try:
        return InaudLotStkMstService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드를 확인할 수 없습니다. "
                "다시 로그인해 주세요."
            ),
        ) from exc

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "LOT재고 품목별 현황 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
