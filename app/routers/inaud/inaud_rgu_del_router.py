from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_rgu_del_schema import (
    InaudRguDeleteRequest,
    InaudRguDeleteResponse,
)
from app.services.inaud.inaud_rgu_del_service import (
    InaudRguDeleteService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_발주 정입고"],
)


@router.delete(
    "/rgu",
    response_model=InaudRguDeleteResponse,
    summary="발주 정입고 삭제",
    description="등록된 발주 정입고 상세 내역을 삭제합니다.",
)
def delete_inaud_rgu(
    req: InaudRguDeleteRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudRguDeleteResponse:
    """
    발주 정입고 삭제
    """

    try:
        return InaudRguDeleteService.delete(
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
                "발주 정입고 내역 삭제 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
