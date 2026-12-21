from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_pre_trck_prod_list_schema import (
    InaudLotPreTrckProdListResponse,
)
from app.services.inaud.inaud_lot_pre_trck_prod_list_service import (
    InaudLotPreTrckProdListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 정추적"],
)


@router.get(
    "/lot/pre-track/product/list",
    response_model=InaudLotPreTrckProdListResponse,
    summary="LOT 정추적 작업지시 조회",
    description=(
        "LOT 정추적 메뉴에서 선택한 수주번호를 기준으로 해당 수주상세와 "
        "연결된 작업지시 내역을 조회합니다."
    ),
)
def get_inaud_lot_pre_trck_prod_list(
    sl_rlse_no: str = Query(
        ...,
        alias="slRlseNo",
        min_length=1,
        max_length=50,
        description="조회할 수주번호",
        examples=["S260623-0001"],
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotPreTrckProdListResponse:
    """
    LOT 정추적 작업지시 조회
    """

    try:
        return InaudLotPreTrckProdListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            sl_rlse_no=sl_rlse_no,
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
                "LOT 정추적 작업지시 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
