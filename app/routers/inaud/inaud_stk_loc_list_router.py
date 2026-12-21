from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_stk_loc_list_schema import (
    InaudStkLocListResponse,
)
from app.services.inaud.inaud_stk_loc_list_service import (
    InaudStkLocListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_현재고 현황"],
)


@router.get(
    "/stock/location/list",
    response_model=InaudStkLocListResponse,
    summary="품목별 창고 재고 조회",
    description="현재고현황에서 선택한 품목의 창고별 현재고를 조회합니다.",
)
def get_inaud_stk_loc_list(
    itm_cd: str = Query(
        ...,
        alias="itmCd",
        min_length=1,
        max_length=200,
        description="조회할 품목코드",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudStkLocListResponse:
    """
    품목별 창고 재고 조회
    """

    try:
        return InaudStkLocListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            itm_cd=itm_cd,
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
                "품목별 창고 재고 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
