# 수금관리 등록 API 구현 결과

작업일: 2026-10-19

## 변경 파일 및 API

- 신규 `app/schemas/sal/clt_bil_ins_schema.py`
- 신규 `app/services/sal/clt_bil_ins_service.py`
- 신규 `app/routers/sal/clt_bil_ins_router.py`
- 신규 `tests/test_clt_bil_ins_api.py`
- 신규 `docs/clt_bil_ins_api_report.md`
- 수정 `app/main.py`: 신규 Router import 및 등록

`POST /sal/clt/bil/insert`를 메인 앱에 등록했다. Swagger Tag는 `SAL - 수금관리`, Summary는 `Insert Collection`이다. Request/Response Example 및 한글 필드 설명을 제공하며 기존 `GET /sal/clt/bil/mst/list`는 수정하지 않았다. 기존 수주등록 INSERT의 raw cursor 바인딩 및 Session commit/rollback 패턴을 따른다. 공통 응답 래퍼 없이 DB 결과를 응답 모델로 반환한다.

## 요청 및 프로시저 매핑

| 요청 필드/인증 정보 | Python 타입 | 프로시저 파라미터 | 필수 |
|---|---|---|---|
| 로그인 chnlCd | str | @CHNL_CD | Y |
| areaCd | str, 최대 20자 | @AREA_CD | Y |
| cltBilDt | date | @CLT_BIL_DT | Y |
| cltCoCd | str, 최대 20자 | @CLT_CO_CD | Y |
| details | list[CltBilInsDetail], 최소 1건 | @DETAIL_JSON | Y |
| 로그인 usrId | str | @USR_ID | Y |
| cltCd | str 또는 None, 최대 10자 | @CLT_CD | N |
| bankAcctCd | str 또는 None, 최대 20자 | @BANK_ACCT_CD | N |
| bankAcctNm | str 또는 None, 최대 100자 | @BANK_ACCT_NM | N |
| cltUsrNm | str 또는 None, 최대 50자 | @CLT_USR_NM | N |
| bilRmk | str 또는 None, 최대 100자 | @BIL_RMK | N |

각 detail은 `slRlseNo: str`, `cltAmt: Decimal`, `cltRmk: str | None`을 갖는다. `cltRmk`와 `slRlseNo`의 DB 길이는 요청서에서 제시되지 않았으므로 임의의 최대 길이는 부여하지 않았다. 필수 코드와 수주번호는 공백을 제거하고 빈 값을 거부하며 중복 수주번호를 차단한다.

인증은 기존 `get_current_user`를 사용한다. 반환되는 `current_user["chnlCd"]`, `current_user["usrId"]`를 전달하고 누락 시 401을 반환한다. 기존 인증 결과에는 영업지역이 없으므로 요청의 `areaCd`를 그대로 사용하며 100으로 고정하지 않는다. 요청에 `chnlCd`, `usrId`, `cltBilNo`를 넣으면 422로 거부한다.

디테일은 `model_dump(mode="json")` 후 `json.dumps(..., ensure_ascii=False)`로 JSON 배열 문자열을 만든다. 금액은 Decimal에서 문자열로 직접 변환하므로 float를 거치지 않는다. 예: `"cltAmt": "999999999999999.999"`. 실제 프로시저에서 이 문자열을 NUMERIC으로 변환하는지는 DB 연결 후 확인이 필요하다.

금액은 0 초과, NUMERIC(18,3) 범위(정수 최대 15자리), 소수점 최대 3자리를 검증한다. 소수 4자리 이상은 끝자리가 0인 경우도 거부한다. 반올림하지 않는다. 큰 금액을 보내는 클라이언트는 JSON 문자열을 사용하면 클라이언트의 부동소수점 정밀도 손실을 피할 수 있다.

## 응답 매핑

| DB 컬럼 | 응답 필드 | 타입 |
|---|---|---|
| RTN_CD | rtnCd | str |
| CLT_BIL_NO | cltBilNo | str |
| CHNL_CD | chnlCd | str |
| AREA_CD | areaCd | str |
| CLT_CO_CD | cltCoCd | str |
| CLT_AMT | cltAmt | Decimal (JSON 문자열) |
| DTL_CNT | dtlCnt | int |

총수금액, 디테일 수, 발급번호는 DB 결과 그대로 반환한다. Service는 합계와 번호를 계산하지 않는다. 번호 생성일 및 형식도 DB 프로시저에 위임한다. 마스터 비고는 @BIL_RMK에, 디테일 비고는 JSON 각 항목의 cltRmk에 전달한다.

## 트랜잭션 및 오류

기존 Session은 autocommit=False이고 get_db는 세션을 닫기만 한다. 프로시저 내부 COMMIT이 외부 연결의 트랜잭션까지 확정한다고 가정하지 않고, 기존 판매 INSERT처럼 성공 후 db.commit()을 호출한다. 별도의 BEGIN TRAN이나 자동 재시도는 추가하지 않았다.

raw cursor의 row count 메시지를 건너뛰고 결과를 매핑·검증한 뒤 남은 결과 메시지도 소비한다. RTN_CD가 OK이고 필수 응답이 정상인 경우에만 커밋한다. 실행·결과 검증·커밋 실패 시 db.rollback() 후 예외를 다시 전달하며 cursor를 닫는다. 결과 없음/실패 응답을 HTTP 200으로 변환하지 않는다. SQL THROW 업무 오류는 기존 공통 handler가 400(기존 중복코드 오류는 409), 시스템 오류는 민감 정보를 숨긴 500으로 처리한다.

이 경계는 Mock으로 커밋/롤백 호출을 검증한 것이며 실제 프로시저의 중첩 트랜잭션, 동시성 및 영구 저장 여부는 미검증이다. DB가 실제로 외부 트랜잭션을 확정하는 구조라면 이후 Python 롤백이 이미 확정된 내용을 취소할 수 없으므로 실제 정의 확인이 필요하다.

## 검증 결과와 한계

전체 46개 테스트 통과: 신규 11개 + 기존 35개. 신규 테스트는 다건 입력 바인딩, 비고, Decimal 최대값, DB 응답 전달, 커밋, 빈 목록·중복·필수값·날짜·금액 오류, 인증과 신원 위조 차단, DB 업무/시스템 오류 전달, 결과 누락/실패/잘못된 결과, row count 메시지, 지연 SQL 오류, 커밋 실패, 롤백 및 재시도 부재, OpenAPI 등록을 확인한다. 거래처·영업지역·잔액·수주존재·자동채번 오류 테스트는 Mock DB 오류의 전달을 확인하며 업무 검증 자체의 정확성은 검증하지 않는다.

기존 수금 목록, 거래명세서, 인증, 공지 파일 테스트도 모두 통과했다. 기존 목록 구현 파일은 변경하지 않았고 기존 판매등록 경로의 OpenAPI 유지도 확인했다.

테스트 실행 명령 (가상환경에 없는 httpx는 기존 로컬 Anaconda 설치를 테스트 프로세스에서만 참조):

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

기존 DB 설정으로 sys.parameters 조회를 위해 timeout=5 연결을 시도했으나 SQLSTATE 08001로 실패했다. 따라서 실제 프로시저 파라미터와 요청서의 차이 여부를 확인할 수 없었다. 구현은 요청서의 11개 파라미터 및 7개 출력 컬럼 계약을 기준으로 작성했다. 실제 프로시저 정의, JSON 금액 변환, 비고 DB 길이, 마스터 1건/디테일 2건 영구 저장, 자동채번, 총액 계산, DB 업무 검증과 중간 데이터 롤백은 미검증이다. 운영/공용 DB에는 INSERT를 실행하지 않았다. 안전한 테스트 DB에서 정의 확인 및 실저장 검증이 남아 있다. SQL 프로시저와 테이블 변경은 없다.
