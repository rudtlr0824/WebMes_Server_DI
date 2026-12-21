# 수금정보 수정 API 구현 결과

작업일: 2026-10-19

## 변경 파일 및 API

- 신규 `app/schemas/sal/clt_bil_upd_schema.py`
- 신규 `app/services/sal/clt_bil_upd_service.py`
- 신규 `app/routers/sal/clt_bil_upd_router.py`
- 신규 `tests/test_clt_bil_upd_api.py`
- 신규 `docs/clt_bil_upd_api_report.md`
- 수정 `app/main.py`: Router import 및 include_router 추가

API는 `PUT /sal/clt/bil/update`, Swagger Tag는 `SAL - 수금관리`, Summary는 `Update Collection`이다. 요청·응답 Example, 한글 설명 및 인증이 OpenAPI에 등록된다. details가 최종 전체 목록이며 빠진 기존 디테일은 삭제된다는 설명을 제공한다. 기존 수금등록과 판매관리 수주 수정 구현을 확인하고 동일한 Schema → Service → Router 및 raw cursor 바인딩 패턴을 적용했다.

## 요청 필드와 프로시저 매핑

| 입력 | Python 타입 | DB 파라미터 |
|---|---|---|
| 로그인 chnlCd | str | @CHNL_CD |
| areaCd | str, 필수, 최대 20자 | @AREA_CD |
| cltBilNo | str, 필수, 최대 20자 | @CLT_BIL_NO |
| cltBilDt | date, 필수 | @CLT_BIL_DT |
| details | list[CltBilUpdDetail], 필수, 최소 1건 | @DETAIL_JSON |
| 로그인 usrId | str | @USR_ID |
| cltCd | str 또는 None, 최대 10자 | @CLT_CD |
| bankAcctCd | str 또는 None, 최대 20자 | @BANK_ACCT_CD |
| bankAcctNm | str 또는 None, 최대 100자 | @BANK_ACCT_NM |
| cltUsrNm | str 또는 None, 최대 50자 | @CLT_USR_NM |
| bilRmk | str 또는 None, 최대 100자 | @BIL_RMK |

각 detail은 `slRlseNo: str`(필수), `cltAmt: Decimal`(필수), `cltRmk: str | None`(선택)이다. 필수 코드 및 수주번호 공백을 제거하고 빈 값과 중복 수주를 거부한다. 디테일 문자열의 DB 최대 길이는 요청서에서 명시하지 않아 임의의 상한을 추가하지 않았다.

인증은 기존 get_current_user를 사용하고 `current_user["chnlCd"]`, `current_user["usrId"]`를 전달한다. 둘 중 누락 시 401이며 Body의 chnlCd, usrId는 422로 거부한다. 거래처 변경 필드 cltCoCd도 요청에 허용하지 않는다. areaCd는 기존 영업지역을 식별하는 입력이며 변경 허용 여부는 프로시저에서 검증한다.

프로시저 `dbo.SP_SAL_CLT_BIL_UPDATE`만 11개 named parameter와 `?` 바인딩으로 호출한다. Body의 기존 cltBilNo를 전달하며 새 번호를 생성하지 않는다. 테이블 직접 DML, FF_NO_FMT 및 TB_SYS_NO_FMT 호출은 없다.

## 응답 필드

| DB 컬럼 | 응답 필드 | Python 타입 |
|---|---|---|
| RTN_CD | rtnCd | str |
| CLT_BIL_NO | cltBilNo | str |
| CHNL_CD | chnlCd | str |
| AREA_CD | areaCd | str |
| CLT_CO_CD | cltCoCd | str |
| CLT_AMT | cltAmt | Decimal |
| DTL_CNT | dtlCnt | int |
| INS_CNT | insCnt | int |
| UPD_CNT | updCnt | int |
| DEL_CNT | delCnt | int |

결과는 DB가 반환한 값을 그대로 매핑한다. 금액은 기존 Pydantic 정책에 따라 JSON 문자열로 응답한다. updCnt는 SQL UPDATE 대상 행 수이며 값이 실제로 달라진 행 수로 재해석하지 않는다.

## 금액 및 디테일 처리

등록 API와 동일한 Decimal 검증을 적용한다. 금액은 0 초과, 전체 유효 자릿수 최대 18자리·정수부 최대 15자리, 소수부 최대 3자리이다. 소수부 4자리 이상은 끝자리가 0이어도 거부하고 반올림하지 않는다. `model_dump(mode="json")` 후 `json.dumps(..., ensure_ascii=False)`를 사용해 디테일 배열 문자열을 만든다. Decimal은 문자열로 직렬화하며 float로 변환하지 않는다.

마스터 비고는 @BIL_RMK, 디테일 비고는 JSON cltRmk로 전달한다. details는 입력된 최종 목록 그대로 전달한다. 새 수주 추가, 기존 디테일 수정 및 누락된 디테일 삭제, 합계 계산과 자기 자신의 이전 수금액을 제외한 잔액 검증은 전부 DB에 위임한다. Python에서 금액 계산이나 기존 목록 병합을 하지 않는다.

## 트랜잭션과 오류

기존 autocommit=False Session을 사용한다. 기존 등록/수정 Service처럼 성공 결과를 매핑·검증하고 남은 결과 메시지까지 소비한 뒤 db.commit()을 호출한다. 프로시저 내부 트랜잭션에 더해 별도 BEGIN TRAN을 추가하지 않는다. 실행·응답 검증·커밋 실패 시 db.rollback() 후 예외를 공통 handler로 전달하며 cursor를 닫는다. 자동 재시도는 없다.

RTN_CD가 OK가 아니거나 결과가 누락된 경우 HTTP 200으로 처리하지 않는다. SQL THROW 업무 오류는 기존 공통 handler를 통해 400(기존 중복코드 오류는 409), 시스템 오류는 민감정보를 숨긴 500으로 응답한다. 형식 검증 실패는 422이다.

## 테스트 및 미검증 사항

전체 자동 테스트 58개 통과: 신규 12개 + 기존 46개. 신규 테스트는 다음을 확인한다.

- 마스터 날짜·비고 및 디테일 금액·비고 입력 매핑, 10개 응답 필드 전달
- 최종 목록의 새 수주 추가 및 기존 수주 제외가 JSON에 반영되고 DB 집계값이 그대로 반환됨
- Decimal 최대값·NULL 선택값, 중복/빈 목록/필수값/날짜/금액 오류 차단
- 인증 및 사용자·채널 위조 차단, 기존 번호 전달과 자동채번 호출 부재
- 존재하지 않는 번호·다른 거래처·다른 영업지역·잔액 초과 Mock 업무 오류 전달
- 성공 커밋, 실행/지연 SQL/커밋 오류 및 응답 실패 시 롤백 호출, 재시도 부재
- row count 메시지 처리, OpenAPI 경로·태그·필드·인증 및 기존 경로 유지

기존 수금등록, 수주 목록, 거래명세서 및 인증/공지 파일 테스트도 통과했다. 기존 수금 API 구현은 수정하지 않았다.

실행 명령 (가상환경에 없는 httpx는 기존 로컬 Anaconda 설치를 테스트 프로세스에서 참조):

```powershell
.\.venv\Scripts\python.exe -c "import sys,unittest; sys.path.append(r'C:\Users\rudtl\anaconda3\Lib\site-packages'); result=unittest.TextTestRunner().run(unittest.defaultTestLoader.discover('tests')); sys.exit(not result.wasSuccessful())"
```

실제 sys.parameters 조회를 위해 기존 DB 설정으로 timeout=5 연결을 시도했으나 SQLSTATE 08001 연결 오류가 발생했다. 따라서 프로시저 파라미터 이름·타입 및 요청서와의 차이, 예시 수금번호 존재 여부를 확인하지 못했다. 구현은 요청서의 11개 입력·10개 출력 계약을 따른다.

공용/운영 DB UPDATE는 실행하지 않았다. 실제 디테일 추가·수정·삭제, DB 총액과 합계 일치, 자기 자신을 제외한 잔액 계산, 채널/지역/거래처 검증, 영구 저장 및 부분 저장 없는 롤백은 실DB 미검증이다. Mock 테스트는 API의 입력 전달·결과 매핑·트랜잭션 메서드 호출만 검증한다. JSON Decimal 문자열의 실제 DB 변환도 확인이 필요하다. 안전한 테스트 환경에서 실제 프로시저 정의와 중첩 트랜잭션 경계를 확인해야 하며, 프로시저가 외부 트랜잭션까지 확정하면 Python rollback으로 이미 확정된 변경을 취소할 수 없다. 기존 SQL 프로시저와 DB 테이블은 변경하지 않았다.
