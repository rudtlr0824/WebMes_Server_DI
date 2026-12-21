from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Path,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igf_list_schema import (
    InaudIgfListResponse,
)
from app.services.inaud.inaud_igf_list_service import (
    InaudIgfListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_생산 불출"],
)


@router.get(
    "/igf/list/{lot_div_no}",
    response_model=InaudIgfListResponse,
    summary="생산불출 내역 조회",
    description=(
        "작업지시번호를 기준으로 생산불출 등록 내역을 조회합니다. "
        "채널코드는 로그인 정보에서 가져옵니다."
    ),
)
def get_inaud_igf_list(
    lot_div_no: str = Path(
        ...,
        min_length=1,
        max_length=50,
        description="작업지시번호",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgfListResponse:
    """
    작업지시별 생산불출 내역 조회
    """

    try:
        return InaudIgfListService.get_list(
            db=db,
            chnl_cd=current_user["chnlCd"],
            lot_div_no=lot_div_no,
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
                "생산불출 내역 조회 중 "
                f"오류가 발생했습니다. {str(exc)}"
            ),
        ) from exc
