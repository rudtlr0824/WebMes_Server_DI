from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_stk_list_dtl_schema import (
    InaudLotStkListDtlResponse,
)
from app.services.inaud.inaud_lot_stk_list_dtl_service import (
    InaudLotStkListDtlService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT재고"],
)


@router.get(
    "/lot/stock/list/detail",
    response_model=InaudLotStkListDtlResponse,
    summary="LOT재고 수불내역 조회",
    description=(
        "LOT재고 메뉴에서 선택한 품목과 LOT번호를 기준으로 해당 LOT의 수불일자, "
        "입고수량, 출고수량, 재고수량 및 거래처명을 조회합니다. INAUD_CD가 R로 "
        "시작하면 입고, I로 시작하면 출고이며 STK_QTY는 기존 SQL대로 0입니다."
    ),
)
def get_inaud_lot_stk_list_dtl(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=50,
        description="수불내역을 조회할 품목코드",
    ),
    lot_no: str = Query(
        ...,
        alias="lotNo",
        min_length=1,
        max_length=50,
        description="수불내역을 조회할 LOT번호",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotStkListDtlResponse:
    """
    LOT재고 수불내역 조회
    """

    try:
        return InaudLotStkListDtlService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            itm_cd=itm_cd,
            lot_no=lot_no,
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
                "LOT재고 수불내역 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
