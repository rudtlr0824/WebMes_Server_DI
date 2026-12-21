from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inuad_dtl_list_schema import (
    InaudDtlListResponse,
)
from app.services.inaud.inuad_dtl_list_service import (
    InaudDtlListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_품목 입출고"],
)


@router.get(
    "/dtl/list",
    response_model=InaudDtlListResponse,
    summary="품목입출고 상세 목록 조회",
    description=(
        "선택한 수불번호에 해당하는 품목, 수량, 단가, 금액, "
        "LOT 번호 등의 상세 목록을 조회합니다. "
        "채널코드는 로그인 정보에서 가져옵니다."
    ),
)
def get_inaud_dtl_list(
    insrl_no: str = Query(
        ...,
        alias="insrlNo",
        min_length=1,
        max_length=15,
        description="수불번호",
        examples=["I260803-0001"],
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudDtlListResponse:
    """
    품목입출고 상세 목록 조회
    """

    try:
        return InaudDtlListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            insrl_no=insrl_no,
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
                "품목입출고 상세 목록 조회 중 "
                f"오류가 발생했습니다. {str(exc)}"
            ),
        ) from exc