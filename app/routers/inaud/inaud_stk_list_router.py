from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_stk_list_schema import (
    InaudStkListResponse,
)
from app.services.inaud.inaud_stk_list_service import (
    InaudStkListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_현재고 현황"],
)


@router.get(
    "/stock/list",
    response_model=InaudStkListResponse,
    summary="현재고현황 조회",
    description=(
        "로그인 사용자의 채널을 기준으로 품목별 현재고를 조회합니다. "
        "창고/위치코드와 품목분류코드를 입력하지 않으면 전체 대상으로 "
        "조회하며, chk 값으로 0재고 포함 여부를 선택할 수 있습니다."
    ),
)
def get_inaud_stk_list(
    loc_cd: str | None = Query(
        default=None,
        alias="locCd",
        max_length=20,
        description="창고/위치코드 (미입력 시 전체)",
    ),
    itm_grp_clss_cd: str | None = Query(
        default=None,
        alias="itmGrpClssCd",
        max_length=10,
        description="품목분류코드 (미입력 시 전체)",
    ),
    chk: Literal["N", "Y"] = Query(
        default="N",
        description="0재고 포함 여부 (N: 제외, Y: 포함)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudStkListResponse:
    """
    현재고현황 조회
    """

    try:
        return InaudStkListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            loc_cd=loc_cd,
            itm_grp_clss_cd=itm_grp_clss_cd,
            chk=chk,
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
                "현재고현황 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
