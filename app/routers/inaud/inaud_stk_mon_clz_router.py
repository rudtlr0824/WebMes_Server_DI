from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_stk_mon_clz_schema import (
    InaudStkMonClzRequest,
    InaudStkMonClzResponse,
)
from app.services.inaud.inaud_stk_mon_clz_service import (
    InaudStkMonClzService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_월재고마감"],
)


@router.post(
    "/stock/month-closing",
    response_model=InaudStkMonClzResponse,
    summary="월재고 마감처리",
    description=(
        "선택한 년월을 기준으로 월재고 마감처리를 수행합니다. "
        "기존 dbo.SP_SUBULCLOSE_KSTD 프로시저를 호출하여 해당 월의 "
        "수불 데이터를 집계하고 TB_STK_MON 월재고 데이터를 생성합니다."
    ),
)
def close_inaud_stk_mon(
    req: InaudStkMonClzRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudStkMonClzResponse:
    """
    월재고 마감처리
    """

    try:
        return InaudStkMonClzService.close(
            db=db,
            chnl_cd=current_user["chnlCd"],
            req=req,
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
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "월재고 마감처리 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
