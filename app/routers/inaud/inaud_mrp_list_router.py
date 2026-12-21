from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_mrp_list_schema import (
    InaudMrpListResponse,
)
from app.services.inaud.inaud_mrp_list_service import (
    InaudMrpListService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_생산 불출"],
)


@router.get(
    "/mrp/list",
    response_model=InaudMrpListResponse,
    summary="생산불출 BOM 소요량 조회",
    description=(
        "작업지시번호와 순번을 기준으로 BOM 자품목의 필요수량, "
        "불출수량, 잔여수량 및 재고수량을 조회합니다."
    ),
)
def get_inaud_mrp_list(
    ord_no: str = Query(
        ...,
        alias="ordNo",
        min_length=1,
        max_length=50,
        description="작업지시번호",
    ),
    ord_seq: int = Query(
        ...,
        alias="ordSeq",
        description="작업지시순번",
    ),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudMrpListResponse:
    """
    작업지시별 BOM 소요량 조회
    """

    try:
        return InaudMrpListService.get_list(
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
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=(
                "생산불출 BOM 소요량 조회 중 "
                f"오류가 발생했습니다. {str(exc)}"
            ),
        ) from exc
