from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_pre_trck_lot_list_schema import (
    InaudLotPreTrckLotListResponse,
)
from app.services.inaud.inaud_lot_pre_trck_lot_list_service import (
    InaudLotPreTrckLotListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 정추적"],
)


@router.get(
    "/lot/pre-track/lot/list",
    response_model=InaudLotPreTrckLotListResponse,
    summary="LOT 정추적 사용 LOT 조회",
    description=(
        "LOT 정추적 메뉴에서 선택한 작업지시의 ORD_NO와 ORD_SEQ를 기준으로 "
        "해당 작업지시에 실제 사용된 LOT 내역을 조회합니다."
    ),
)
def get_inaud_lot_pre_trck_lot_list(
    ord_no: str = Query(
        ...,
        alias="ordNo",
        min_length=1,
        max_length=50,
        description="주문/수주번호",
    ),
    ord_seq: int = Query(
        ...,
        alias="ordSeq",
        description="주문/수주순번",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotPreTrckLotListResponse:
    """
    LOT 정추적 사용 LOT 조회
    """

    try:
        return InaudLotPreTrckLotListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            ord_no=ord_no,
            ord_seq=ord_seq,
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
                "LOT 정추적 사용 LOT 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
