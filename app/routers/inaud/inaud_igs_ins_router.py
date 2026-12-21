from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user
from app.db.session import get_db

from app.schemas.inaud.inaud_igs_ins_schema import (
    InaudIgsInsertRequest,
    InaudIgsInsertResponse,
)
from app.services.inaud.inaud_igs_ins_service import (
    InaudIgsInsertService,
)


router = APIRouter(
    prefix="/inaud",
    tags=["INAUD_판매 등록"],
)


@router.post(
    "/igs",
    response_model=InaudIgsInsertResponse,
    summary="판매등록 실행",
    description="판매등록 대상 품목을 등록하고 판매출고 수불이력을 생성합니다.",
)
def insert_inaud_igs(
    req: InaudIgsInsertRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
) -> InaudIgsInsertResponse:
    """
    판매등록 실행
    """

    try:
        return InaudIgsInsertService.insert(
            db=db,
            chnl_cd=current_user["chnlCd"],
            usr_id=current_user["usrId"],
            req=req,
        )

    except KeyError as exc:
        raise HTTPException(
            status_code=401,
            detail=(
                "로그인 정보에서 채널코드 또는 사용자 ID를 "
                "확인할 수 없습니다. 다시 로그인해 주세요."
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
                "판매등록 실행 중 오류가 발생했습니다. "
                f"{str(exc)}"
            ),
        ) from exc
