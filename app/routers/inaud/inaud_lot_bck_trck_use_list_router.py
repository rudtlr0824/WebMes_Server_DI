from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_lot_bck_trck_use_list_schema import (
    InaudLotBckTrckUseListResponse,
)
from app.services.inaud.inaud_lot_bck_trck_use_list_service import (
    InaudLotBckTrckUseListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_LOT 역추적"],
)


@router.get(
    "/lot/back-track/use/list",
    response_model=InaudLotBckTrckUseListResponse,
    summary="LOT 역추적 사용 작업지시 실적 조회",
    description=(
        "LOT 역추적 메뉴에서 선택한 품목코드와 LOT번호를 기준으로 해당 LOT가 "
        "사용된 작업지시의 거래처, 수주번호, 작업지시번호, 생산품 정보 및 "
        "생산수량을 조회합니다."
    ),
)
def get_inaud_lot_bck_trck_use_list(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=50,
        description="역추적할 품목코드",
    ),
    lot_no: str = Query(
        ...,
        alias="lotNo",
        min_length=1,
        max_length=50,
        description="역추적할 LOT번호",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudLotBckTrckUseListResponse:
    """
    LOT 역추적 사용 작업지시 실적 조회
    """

    try:
        return InaudLotBckTrckUseListService.get_list(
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
                "LOT 역추적 사용 작업지시 실적 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
