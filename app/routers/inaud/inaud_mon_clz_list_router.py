from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_mon_clz_list_schema import (
    InaudMonClzListResponse,
)
from app.services.inaud.inaud_mon_clz_list_service import (
    InaudMonClzListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_월재고마감"],
)


@router.get(
    "/month-closing/list",
    response_model=InaudMonClzListResponse,
    summary="월재고마감 조회",
    description=(
        "선택한 월을 기준으로 품목별 전월이월, 입고, 입고기타, "
        "출고, 출고기타 및 현재고 수량/단가/금액을 조회합니다."
    ),
)
def get_inaud_mon_clz_list(
    fm_dt: str = Query(
        ...,
        alias="fmDt",
        min_length=6,
        max_length=6,
        pattern=r"^\d{6}$",
        description="조회월 (YYYYMM, 예: 202608)",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudMonClzListResponse:
    """
    월재고마감 조회
    """

    try:
        return InaudMonClzListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            fm_dt=fm_dt,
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
                "월재고마감 조회 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
