USE [KSTD];

SET NOCOUNT ON;
SET XACT_ABORT ON;

/*
    자동차/산업용 프레스 가공업체 시연 데이터
    - 채널: C250915-SY 고정
    - 거래처: 20건
    - 완제품: 20건
    - 수주마스터: 30건 (2026-10-01 ~ 2026-10-30, 평일)
    - 수주디테일: 225건 (마스터별 5~10건)

    안전장치:
    - 기본값 @APPLY = 0: 모든 프로시저를 실행한 뒤 전체 ROLLBACK
    - 실제 반영 시에만 @APPLY = 1로 변경
    - 기존 데이터 UPDATE/DELETE 없음
    - 기존 프로시저만 호출

    주의:
    - FF_NO_FMT가 GETDATE()로 수주번호 날짜를 생성하므로 2026년 10월에만 실행 가능하다.
    - SP_SAL_SL_DTL_INS는 수량/단가는 저장하지만 SL_ITM_AMT를 입력하거나 계산하지 않는다.
      마지막 검증 결과의 CALC_AMT는 수량 * 단가 참고값이다.
*/

DECLARE @APPLY BIT = 0;  -- 검토/리허설: 0(ROLLBACK), 실제 반영: 1(COMMIT)
DECLARE @CHNL_CD VARCHAR(10) = 'C250915-SY';
DECLARE @AREA_CD VARCHAR(10) = '001';
DECLARE @USR_ID VARCHAR(20) = 'SY';

IF DB_NAME() <> 'KSTD'
    THROW 51000, 'KSTD 데이터베이스에서만 실행할 수 있습니다.', 1;

IF @CHNL_CD <> 'C250915-SY'
    THROW 51001, 'CHNL_CD는 C250915-SY로 고정해야 합니다.', 1;

IF CONVERT(CHAR(6), GETDATE(), 112) <> '202610'
    THROW 51002, 'FF_NO_FMT가 현재 일자를 사용하므로 2026년 10월에만 실행할 수 있습니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_USR
     WHERE CHNL_CD = @CHNL_CD
       AND USR_ID = @USR_ID
       AND ISNULL(DELT_FLG, 'N') <> 'Y'
)
    THROW 51003, '등록 사용자 SY를 확인할 수 없습니다.', 1;

IF NOT EXISTS
(
    SELECT 1
      FROM dbo.TB_SYS_NO_FMT
     WHERE CHNL_CD = @CHNL_CD
       AND TBL_ID = 'SOP'
       AND AREA_CD = @AREA_CD
       AND DELT_FLG = 'N'
)
    THROW 51004, 'SOP/001 수주번호 채번 설정을 확인할 수 없습니다.', 1;

CREATE TABLE #CoSeed
(
      CO_IDX INT NOT NULL PRIMARY KEY
    , CO_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , CO_NM NVARCHAR(200) COLLATE DATABASE_DEFAULT NOT NULL
    , BIZ_TYPE NVARCHAR(100) COLLATE DATABASE_DEFAULT NOT NULL
    , PRSD_NM NVARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , CO_RGST_NO VARCHAR(20) COLLATE DATABASE_DEFAULT NOT NULL
    , CNTC_MAN_NM NVARCHAR(20) COLLATE DATABASE_DEFAULT NOT NULL
    , CNTC_MAN_PSN_NM NVARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , CNTC_MAN_PHN_NO VARCHAR(40) COLLATE DATABASE_DEFAULT NOT NULL
    , CNTC_MAN_EML VARCHAR(200) COLLATE DATABASE_DEFAULT NOT NULL
    , HDQTR_ADDR NVARCHAR(300) COLLATE DATABASE_DEFAULT NOT NULL
    , PRODUCT_GROUP TINYINT NOT NULL
);

INSERT INTO #CoSeed
(
    CO_IDX, CO_NO, CO_NM, BIZ_TYPE, PRSD_NM, CO_RGST_NO,
    CNTC_MAN_NM, CNTC_MAN_PSN_NM, CNTC_MAN_PHN_NO, CNTC_MAN_EML,
    HDQTR_ADDR, PRODUCT_GROUP
)
VALUES
 ( 1, 'PRS-C001', N'세림오토모텍',       N'자동차 차체부품 제조',       N'김도현', '999-91-00001', N'이민수', N'구매팀 과장', '010-0001-1001', 'buyer01@example.test', N'경기도 테스트시 산업로 101', 1)
,( 2, 'PRS-C002', N'한빛프레스테크',     N'자동차 2차 협력업체',       N'박정호', '999-91-00002', N'최유진', N'자재팀 대리', '010-0001-1002', 'buyer02@example.test', N'경기도 테스트시 산업로 102', 1)
,( 3, 'PRS-C003', N'대성모빌리티솔루션', N'자동차 모듈 제조',           N'이승현', '999-91-00003', N'정수빈', N'구매팀 차장', '010-0001-1003', 'buyer03@example.test', N'충청남도 테스트시 모빌리티로 203', 4)
,( 4, 'PRS-C004', N'유진정공',           N'정밀 금속부품 제조',         N'최성호', '999-91-00004', N'한지훈', N'생산관리 과장', '010-0001-1004', 'buyer04@example.test', N'경상북도 테스트시 정공로 44', 2)
,( 5, 'PRS-C005', N'태광오토텍',         N'자동차 시트부품 제조',       N'윤태석', '999-91-00005', N'박하늘', N'구매팀 대리', '010-0001-1005', 'buyer05@example.test', N'울산광역시 테스트구 자동차로 55', 1)
,( 6, 'PRS-C006', N'미래전장시스템',     N'자동차 전장부품 제조',       N'서민재', '999-91-00006', N'오지은', N'자재팀 과장', '010-0001-1006', 'buyer06@example.test', N'경기도 테스트시 전장로 66', 3)
,( 7, 'PRS-C007', N'동아구동부품',       N'모터 및 구동부품 제조',      N'임재훈', '999-91-00007', N'조현우', N'구매팀 대리', '010-0001-1007', 'buyer07@example.test', N'인천광역시 테스트구 구동로 77', 2)
,( 8, 'PRS-C008', N'신성산업기계',       N'산업기계 제조',              N'장성민', '999-91-00008', N'김예린', N'조달팀 과장', '010-0001-1008', 'buyer08@example.test', N'경기도 테스트시 기계산업로 88', 4)
,( 9, 'PRS-C009', N'제일금속어셈블리',   N'금속 조립품 제조',           N'신동욱', '999-91-00009', N'배서준', N'구매팀 차장', '010-0001-1009', 'buyer09@example.test', N'충청북도 테스트시 금속로 99', 4)
,(10, 'PRS-C010', N'우림공조테크',       N'산업용 공조기기 제조',       N'고영진', '999-91-00010', N'문채원', N'자재팀 대리', '010-0001-1010', 'buyer10@example.test', N'경기도 테스트시 공조로 110', 3)
,(11, 'PRS-C011', N'케이원정밀',         N'정밀 프레스 조립품 제조',    N'노진우', '999-91-00011', N'이주원', N'구매팀 과장', '010-0001-1011', 'buyer11@example.test', N'경상남도 테스트시 정밀로 121', 1)
,(12, 'PRS-C012', N'삼우이엔지',         N'산업설비 제조',              N'권혁민', '999-91-00012', N'서다은', N'조달팀 대리', '010-0001-1012', 'buyer12@example.test', N'부산광역시 테스트구 설비로 132', 4)
,(13, 'PRS-C013', N'에이스모터파트',     N'모터 브라켓 제조',           N'남기현', '999-91-00013', N'강민호', N'구매팀 과장', '010-0001-1013', 'buyer13@example.test', N'대구광역시 테스트구 모터로 143', 1)
,(14, 'PRS-C014', N'네오프레임산업',     N'산업용 프레임 제조',         N'홍석준', '999-91-00014', N'유소영', N'자재팀 차장', '010-0001-1014', 'buyer14@example.test', N'경기도 테스트시 프레임로 154', 4)
,(15, 'PRS-C015', N'다온전자부품',       N'전기전자 금속부품 제조',     N'백승우', '999-91-00015', N'전예진', N'구매팀 대리', '010-0001-1015', 'buyer15@example.test', N'경기도 테스트시 전자로 165', 3)
,(16, 'PRS-C016', N'성진농기계',         N'농기계 부품 제조',           N'류성진', '999-91-00016', N'김태윤', N'조달팀 과장', '010-0001-1016', 'buyer16@example.test', N'전라북도 테스트시 농공로 176', 2)
,(17, 'PRS-C017', N'하나브레이크시스템', N'자동차 제동부품 제조',       N'송재원', '999-91-00017', N'박서연', N'구매팀 차장', '010-0001-1017', 'buyer17@example.test', N'충청남도 테스트시 브레이크로 187', 1)
,(18, 'PRS-C018', N'진명산업장비',       N'산업장비 제조',              N'황진명', '999-91-00018', N'윤도경', N'자재팀 과장', '010-0001-1018', 'buyer18@example.test', N'경기도 테스트시 장비로 198', 4)
,(19, 'PRS-C019', N'코어메탈테크',       N'금속 성형부품 제조',         N'안재성', '999-91-00019', N'임수아', N'구매팀 대리', '010-0001-1019', 'buyer19@example.test', N'경상남도 테스트시 메탈로 209', 2)
,(20, 'PRS-C020', N'새론모듈시스템',     N'자동차 ASSY 모듈 제조',      N'엄태현', '999-91-00020', N'김시우', N'구매팀 과장', '010-0001-1020', 'buyer20@example.test', N'광주광역시 테스트구 모듈로 220', 3);

CREATE TABLE #ItemSeed
(
      ITEM_IDX INT NOT NULL PRIMARY KEY
    , ITM_CD VARCHAR(35) COLLATE DATABASE_DEFAULT NOT NULL
    , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , ITM_SZ_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , PRODUCT_FAMILY NVARCHAR(100) COLLATE DATABASE_DEFAULT NOT NULL
    , PRODUCT_GROUP TINYINT NOT NULL
    , BASE_PRICE DECIMAL(12,2) NOT NULL
    , UOM_WGT DECIMAL(9,3) NOT NULL
    , LEAD_DAYS DECIMAL(8,2) NOT NULL
);

INSERT INTO #ItemSeed
(
    ITEM_IDX, ITM_CD, ITM_NM, ITM_SZ_NM, PRODUCT_FAMILY,
    PRODUCT_GROUP, BASE_PRICE, UOM_WGT, LEAD_DAYS
)
VALUES
 ( 1, 'PRD-PRS-001', N'프론트 브라켓 LH',       N'1.6T × 120 × 180', N'BRACKET', 1, 1250, 0.420,  7)
,( 2, 'PRD-PRS-002', N'프론트 브라켓 RH',       N'1.6T × 120 × 180', N'BRACKET', 1, 1250, 0.420,  7)
,( 3, 'PRD-PRS-003', N'리어 마운팅 브라켓',     N'2.0T × 150 × 220', N'BRACKET', 1, 1680, 0.730, 10)
,( 4, 'PRD-PRS-004', N'사이드 고정 브라켓',     N'1.2T × 80 × 120',  N'BRACKET', 1,  890, 0.210,  7)
,( 5, 'PRD-PRS-005', N'서포트 브라켓',          N'2.3T × 200 × 300', N'BRACKET', 1, 2450, 1.380, 14)
,( 6, 'PRD-PRS-006', N'베이스 플레이트 소형',   N'1.6T × 150 × 200', N'PLATE',   2, 1350, 0.610,  7)
,( 7, 'PRD-PRS-007', N'마운팅 플레이트',        N'2.0T × 200 × 280', N'PLATE',   2, 2200, 1.240, 10)
,( 8, 'PRD-PRS-008', N'보강 플레이트',          N'2.3T × 220 × 320', N'PLATE',   2, 2850, 1.730, 14)
,( 9, 'PRD-PRS-009', N'가이드 플레이트',        N'1.2T × 100 × 160', N'PLATE',   2,  980, 0.360,  7)
,(10, 'PRD-PRS-010', N'모터 베이스 플레이트',   N'3.0T × 250 × 350', N'PLATE',   2, 4200, 3.150, 21)
,(11, 'PRD-PRS-011', N'어퍼 커버',               N'1.0T × 180 × 260', N'COVER',   3, 1450, 0.520,  7)
,(12, 'PRD-PRS-012', N'로어 커버',               N'1.2T × 200 × 300', N'COVER',   3, 1780, 0.780, 10)
,(13, 'PRD-PRS-013', N'사이드 커버 LH',          N'1.0T × 220 × 320', N'COVER',   3, 1950, 0.690, 10)
,(14, 'PRD-PRS-014', N'프론트 아우터 패널',      N'1.2T × 400 × 600', N'PANEL',   3, 5600, 2.650, 21)
,(15, 'PRD-PRS-015', N'이너 보강 패널',          N'1.6T × 450 × 650', N'PANEL',   3, 7200, 4.100, 21)
,(16, 'PRD-PRS-016', N'리테이너 클립',           N'0.8T × 40 × 65',   N'RETAINER',4,  420, 0.045,  7)
,(17, 'PRD-PRS-017', N'서포트 프레임',           N'2.0T × 300 × 450', N'FRAME',   4, 4800, 3.820, 14)
,(18, 'PRD-PRS-018', N'하우징 커버',             N'1.6T × 280 × 400', N'HOUSING', 4, 3650, 2.340, 14)
,(19, 'PRD-PRS-019', N'리인포스먼트 프레임',     N'2.3T × 350 × 500', N'FRAME',   4, 6500, 5.460, 21)
,(20, 'PRD-PRS-020', N'배터리 트레이 패널',      N'2.0T × 500 × 750', N'PANEL',   4, 9800, 8.500, 30);

CREATE TABLE #MasterPlan
(
      PLAN_NO INT NOT NULL PRIMARY KEY
    , ORDER_DT DATE NOT NULL
    , CO_IDX INT NOT NULL
    , DETAIL_CNT INT NOT NULL
    , DUE_DAYS INT NOT NULL
);

INSERT INTO #MasterPlan (PLAN_NO, ORDER_DT, CO_IDX, DETAIL_CNT, DUE_DAYS)
VALUES
 ( 1, '2026-10-01',  1,  8, 14)
,( 2, '2026-10-01',  2,  7, 10)
,( 3, '2026-10-02',  3,  6, 21)
,( 4, '2026-10-05',  4,  9, 14)
,( 5, '2026-10-05',  5,  5,  7)
,( 6, '2026-10-06',  6, 10, 30)
,( 7, '2026-10-07',  7,  8, 14)
,( 8, '2026-10-07',  8,  7, 21)
,( 9, '2026-10-08',  9,  6, 10)
,(10, '2026-10-09', 10,  9, 14)
,(11, '2026-10-12',  1,  5,  7)
,(12, '2026-10-13',  2, 10, 21)
,(13, '2026-10-13',  3,  8, 14)
,(14, '2026-10-14',  4,  7, 10)
,(15, '2026-10-15',  5,  6, 30)
,(16, '2026-10-16', 11,  9, 14)
,(17, '2026-10-19', 12,  5,  7)
,(18, '2026-10-19', 13, 10, 21)
,(19, '2026-10-20', 14,  8, 10)
,(20, '2026-10-21', 15,  7, 14)
,(21, '2026-10-22',  1,  6, 21)
,(22, '2026-10-23',  2,  9, 10)
,(23, '2026-10-23',  3,  5,  7)
,(24, '2026-10-26',  4, 10, 30)
,(25, '2026-10-27',  5,  8, 14)
,(26, '2026-10-28', 16,  7, 21)
,(27, '2026-10-28', 17,  6, 10)
,(28, '2026-10-29', 18,  9, 14)
,(29, '2026-10-30', 19,  5, 21)
,(30, '2026-10-30', 20, 10, 30);

IF (SELECT COUNT(*) FROM #CoSeed) <> 20
    THROW 51005, '거래처 계획 건수는 20건이어야 합니다.', 1;

IF (SELECT COUNT(*) FROM #ItemSeed) <> 20
    THROW 51006, '품목 계획 건수는 20건이어야 합니다.', 1;

IF (SELECT COUNT(*) FROM #MasterPlan) <> 30
    THROW 51007, '수주마스터 계획 건수는 30건이어야 합니다.', 1;

IF (SELECT SUM(DETAIL_CNT) FROM #MasterPlan) <> 225
    THROW 51008, '수주디테일 계획 건수는 225건이어야 합니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_CD_CO T
      JOIN #CoSeed S ON S.CO_NO = T.CO_NO
     WHERE T.CHNL_CD = @CHNL_CD
)
    THROW 51009, '생성 예정 거래처 코드가 이미 존재합니다.', 1;

IF EXISTS
(
    SELECT 1
      FROM dbo.TB_CD_ITM T
      JOIN #ItemSeed S ON S.ITM_CD = T.ITM_CD
     WHERE T.CHNL_CD = @CHNL_CD
)
    THROW 51010, '생성 예정 품목 코드가 이미 존재합니다.', 1;

CREATE TABLE #CreatedOrders
(
      PLAN_NO INT NOT NULL PRIMARY KEY
    , SL_RLSE_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , ORDER_DT DATE NOT NULL
    , DUE_DT DATE NOT NULL
    , CO_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , CO_NM NVARCHAR(200) COLLATE DATABASE_DEFAULT NOT NULL
    , PRODUCT_GROUP TINYINT NOT NULL
    , DETAIL_CNT INT NOT NULL
);

CREATE TABLE #CreatedDetails
(
      SL_RLSE_NO VARCHAR(50) COLLATE DATABASE_DEFAULT NOT NULL
    , SL_RLSE_SEQ INT NOT NULL
    , ITM_CD VARCHAR(35) COLLATE DATABASE_DEFAULT NOT NULL
    , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
    , SL_ITM_QTY DECIMAL(18,3) NOT NULL
    , SL_ITM_PRC_VAL DECIMAL(18,2) NOT NULL
    , CALC_AMT DECIMAL(18,3) NOT NULL
    , IN_REQ_DT DATE NOT NULL
    , PRIMARY KEY (SL_RLSE_NO, SL_RLSE_SEQ)
);

BEGIN TRY
    BEGIN TRAN;

    /* 1. 거래처 20건 */
    DECLARE
          @CO_NO VARCHAR(50)
        , @CO_NM NVARCHAR(200)
        , @BIZ_TYPE NVARCHAR(100)
        , @PRSD_NM NVARCHAR(50)
        , @CO_RGST_NO VARCHAR(20)
        , @CNTC_MAN_NM NVARCHAR(20)
        , @CNTC_MAN_PSN_NM NVARCHAR(50)
        , @CNTC_MAN_PHN_NO VARCHAR(40)
        , @CNTC_MAN_EML VARCHAR(200)
        , @HDQTR_ADDR NVARCHAR(300)
        , @CO_RMK NVARCHAR(500);

    DECLARE co_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT CO_NO, CO_NM, BIZ_TYPE, PRSD_NM, CO_RGST_NO,
               CNTC_MAN_NM, CNTC_MAN_PSN_NM, CNTC_MAN_PHN_NO,
               CNTC_MAN_EML, HDQTR_ADDR
          FROM #CoSeed
         ORDER BY CO_IDX;

    OPEN co_cursor;
    FETCH NEXT FROM co_cursor INTO
        @CO_NO, @CO_NM, @BIZ_TYPE, @PRSD_NM, @CO_RGST_NO,
        @CNTC_MAN_NM, @CNTC_MAN_PSN_NM, @CNTC_MAN_PHN_NO,
        @CNTC_MAN_EML, @HDQTR_ADDR;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @CO_RMK = N'프레스 수주 테스트데이터 | ' + @BIZ_TYPE;

        EXEC dbo.SP_CD_CO_INSERT
             @CHNL_CD = @CHNL_CD
           , @CO_NO = @CO_NO
           , @CO_NM = @CO_NM
           , @CO_RGST_NO = @CO_RGST_NO
           , @PRSD_NM = @PRSD_NM
           , @INTERRLT_CO_CD = NULL
           , @CO_CLSS_CD = '001'
           , @CO_TP_CD = '1'
           , @N1ST_BIZ_COND_CD = NULL
           , @N1ST_BZTP_CD = NULL
           , @N2ND_BIZ_COND_CD = NULL
           , @N2ND_BZTP_CD = NULL
           , @BSE_CURR_CD = 'KRW'
           , @DUE_DT_PRD_DY = '30'
           , @CNTC_MAN_NM = @CNTC_MAN_NM
           , @CNTC_MAN_PSN_NM = @CNTC_MAN_PSN_NM
           , @CNTC_MAN_PHN_NO = @CNTC_MAN_PHN_NO
           , @CNTC_MAN_EML = @CNTC_MAN_EML
           , @TAX_MAN_NM = NULL
           , @TAX_MAN_PSN_NM = NULL
           , @TAX_MAN_PHN_NO = NULL
           , @TAX_MAN_EML = NULL
           , @HDQTR_ADDR = @HDQTR_ADDR
           , @HDQTR_PHN_NO = '031-000-0000'
           , @HDQTR_FAX_NO = NULL
           , @DELT_FLG = 'N'
           , @PUR_CLZ_CD = NULL
           , @CO_RMK = @CO_RMK
           , @TRD_CATE_CD = '1'
           , @ACCT_HLD_NM = NULL
           , @ACCT_NO = NULL
           , @BILL_CD = NULL
           , @BANK_CD = NULL
           , @HMPG_ADDR = NULL
           , @CRE_USR_ID = @USR_ID
           , @UPD_USR_ID = @USR_ID
           , @CORP_CD = NULL;

        FETCH NEXT FROM co_cursor INTO
            @CO_NO, @CO_NM, @BIZ_TYPE, @PRSD_NM, @CO_RGST_NO,
            @CNTC_MAN_NM, @CNTC_MAN_PSN_NM, @CNTC_MAN_PHN_NO,
            @CNTC_MAN_EML, @HDQTR_ADDR;
    END;

    CLOSE co_cursor;
    DEALLOCATE co_cursor;

    /* 2. 완제품 20건 */
    DECLARE
          @ITM_CD VARCHAR(35)
        , @ITM_NM NVARCHAR(500)
        , @ITM_SZ_NM NVARCHAR(500)
        , @PRODUCT_FAMILY NVARCHAR(100)
        , @UOM_WGT DECIMAL(9,3)
        , @LEAD_DAYS DECIMAL(8,2)
        , @ITM_DESC VARCHAR(500);

    DECLARE item_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT ITM_CD, ITM_NM, ITM_SZ_NM, PRODUCT_FAMILY, UOM_WGT, LEAD_DAYS
          FROM #ItemSeed
         ORDER BY ITEM_IDX;

    OPEN item_cursor;
    FETCH NEXT FROM item_cursor INTO
        @ITM_CD, @ITM_NM, @ITM_SZ_NM, @PRODUCT_FAMILY, @UOM_WGT, @LEAD_DAYS;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @ITM_DESC = N'프레스 수주 테스트데이터 | ' + @PRODUCT_FAMILY;

        EXEC dbo.SP_CD_ITM_INSERT
             @CHNL_CD = @CHNL_CD
           , @ITM_CD = @ITM_CD
           , @ITM_NM = @ITM_NM
           , @CAR_ITM_NM = NULL
           , @PROD_LOC_CD = '400'
           , @ITM_GRP_CLSS_CD = 'G'
           , @N1ST_ITM_GRP_CD = NULL
           , @N2ND_ITM_GRP_CD = NULL
           , @ITM_SZ_NM = @ITM_SZ_NM
           , @ITM_LOC_CD = '1'
           , @SUB_ITM_CD = NULL
           , @UOM_CD = '001'
           , @ITM_ORD_CD = '100'
           , @UOM_WGT = @UOM_WGT
           , @SFSTK_QTY = 0
           , @LD_TM_VAL = @LEAD_DAYS
           , @LOT_VAL = 100
           , @STO_TM_VAL = NULL
           , @TACT_TM_VAL = NULL
           , @CYC_TM_VAL = NULL
           , @MOQ_QTY = 100
           , @ABC_CD = NULL
           , @ACT_INSP_CD = NULL
           , @QLTY_INSP_CD = '001'
           , @ITM_DESC = @ITM_DESC
           , @ACT_INSP_FLG = 'Y'
           , @DELT_FLG = 'N'
           , @ITM_PLSTE_NO = NULL
           , @ITM_PLSTE_FILE_NM = NULL
           , @ITM_PLSTE_FILE = NULL
           , @ITM_STD_FILE = NULL
           , @ITM_STD_FILE_NM = NULL
           , @MTRL_NM_CD = NULL
           , @BOD_LEN_VAL = NULL
           , @SCRW_LEN_CD = NULL
           , @MD_PER_QTY = NULL
           , @PK_PER_QTY = NULL
           , @MAX_TOR_VAL = NULL
           , @MIN_TOR_VAL = NULL
           , @INSP_ITM_GRP_CD = NULL
           , @UOM_RUN_WGT = NULL
           , @PROD_RGST_DT = '2026-10-01'
           , @HD_LEN_CD = NULL
           , @SCRW_BOD_LEN_VAL = NULL
           , @SKIN_HDL_CD = NULL
           , @ITM_LEN = NULL
           , @LOGIN_USR_ID = @USR_ID;

        FETCH NEXT FROM item_cursor INTO
            @ITM_CD, @ITM_NM, @ITM_SZ_NM, @PRODUCT_FAMILY, @UOM_WGT, @LEAD_DAYS;
    END;

    CLOSE item_cursor;
    DEALLOCATE item_cursor;

    /* 3. 수주마스터 30건 + 디테일 225건 */
    DECLARE @MstResult TABLE
    (
          RTN_CD VARCHAR(20) COLLATE DATABASE_DEFAULT
        , RTN_MSG NVARCHAR(4000) COLLATE DATABASE_DEFAULT
        , SL_RLSE_NO VARCHAR(50) COLLATE DATABASE_DEFAULT
    );

    DECLARE @DtlResult TABLE
    (
          RTN_CD VARCHAR(20) COLLATE DATABASE_DEFAULT
        , RTN_MSG NVARCHAR(4000) COLLATE DATABASE_DEFAULT
    );

    CREATE TABLE #SelectedItems
    (
          SL_RLSE_SEQ INT IDENTITY(1,1) NOT NULL PRIMARY KEY
        , ITM_CD VARCHAR(35) COLLATE DATABASE_DEFAULT NOT NULL
        , ITM_NM NVARCHAR(500) COLLATE DATABASE_DEFAULT NOT NULL
        , PRODUCT_FAMILY NVARCHAR(100) COLLATE DATABASE_DEFAULT NOT NULL
        , BASE_PRICE DECIMAL(12,2) NOT NULL
    );

    DECLARE
          @PLAN_NO INT
        , @ORDER_DT DATE
        , @CO_IDX INT
        , @DETAIL_CNT INT
        , @DUE_DAYS INT
        , @DUE_DT DATE
        , @PRODUCT_GROUP TINYINT
        , @SL_RLSE_NO VARCHAR(50)
        , @RTN_CD VARCHAR(20)
        , @RTN_MSG NVARCHAR(4000)
        , @SL_RLSE_SEQ INT
        , @SL_ITM_QTY DECIMAL(18,3)
        , @SL_ITM_PRC_VAL DECIMAL(18,2)
        , @IN_REQ_DT DATE
        , @HS_ORD_NO VARCHAR(50)
        , @SL_RMK NVARCHAR(MAX)
        , @SL_ITM_RMK NVARCHAR(200)
        , @ERROR_MESSAGE NVARCHAR(2048);

    DECLARE master_cursor CURSOR LOCAL FAST_FORWARD FOR
        SELECT P.PLAN_NO, P.ORDER_DT, P.CO_IDX, P.DETAIL_CNT, P.DUE_DAYS,
               C.CO_NO, C.CO_NM, C.PRODUCT_GROUP
          FROM #MasterPlan P
          JOIN #CoSeed C ON C.CO_IDX = P.CO_IDX
         ORDER BY P.PLAN_NO;

    OPEN master_cursor;
    FETCH NEXT FROM master_cursor INTO
        @PLAN_NO, @ORDER_DT, @CO_IDX, @DETAIL_CNT, @DUE_DAYS,
        @CO_NO, @CO_NM, @PRODUCT_GROUP;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SET @DUE_DT = DATEADD(DAY, @DUE_DAYS, @ORDER_DT);
        SET @SL_RMK = N'프레스 수주 테스트데이터 | 2026-10 | 계획번호 '
                    + RIGHT('00' + CONVERT(VARCHAR(2), @PLAN_NO), 2);
        DELETE FROM @MstResult;

        INSERT INTO @MstResult (RTN_CD, RTN_MSG, SL_RLSE_NO)
        EXEC dbo.SP_SAL_SL_MST_INS
             @CHNL_CD = @CHNL_CD
           , @SL_AREA_CD = @AREA_CD
           , @SL_RLSE_DT = @ORDER_DT
           , @SL_CO_CD = @CO_NO
           , @SL_TRSP_CD = NULL
           , @SL_TRSP_VEH_CD = NULL
           , @SL_RMK = @SL_RMK
           , @DUE_DT = @DUE_DT
           , @SL_DOC_FILE_NM = NULL
           , @SL_DOC_FILE = NULL
           , @SL_CTRT_NM = N'2026년 10월 프레스 부품 양산계약'
           , @SL_PUR_NM = N'월간 생산계획'
           , @SL_N1ST_CD = NULL
           , @SL_N2ND_CD = NULL
           , @SL_CLSS_CD = NULL
           , @DUE_FX_DT = @DUE_DT
           , @USR_ID = @USR_ID;

        SELECT TOP (1)
               @RTN_CD = RTN_CD,
               @RTN_MSG = RTN_MSG,
               @SL_RLSE_NO = SL_RLSE_NO
          FROM @MstResult;

        IF ISNULL(@RTN_CD, '') <> 'OK' OR @SL_RLSE_NO IS NULL
        BEGIN
            SET @ERROR_MESSAGE = N'수주마스터 등록 실패: ' + ISNULL(@RTN_MSG, N'응답 없음');
            THROW 51020, @ERROR_MESSAGE, 1;
        END;

        INSERT INTO #CreatedOrders
        (
            PLAN_NO, SL_RLSE_NO, ORDER_DT, DUE_DT,
            CO_NO, CO_NM, PRODUCT_GROUP, DETAIL_CNT
        )
        VALUES
        (
            @PLAN_NO, @SL_RLSE_NO, @ORDER_DT, @DUE_DT,
            @CO_NO, @CO_NM, @PRODUCT_GROUP, @DETAIL_CNT
        );

        TRUNCATE TABLE #SelectedItems;

        INSERT INTO #SelectedItems (ITM_CD, ITM_NM, PRODUCT_FAMILY, BASE_PRICE)
        SELECT TOP (@DETAIL_CNT)
               I.ITM_CD, I.ITM_NM, I.PRODUCT_FAMILY, I.BASE_PRICE
          FROM #ItemSeed I
         ORDER BY
               CASE WHEN I.PRODUCT_GROUP = @PRODUCT_GROUP THEN 0 ELSE 1 END
             , (I.ITEM_IDX + (@PLAN_NO * 7)) % 20
             , I.ITEM_IDX;

        SET @SL_RLSE_SEQ = 1;

        WHILE @SL_RLSE_SEQ <= @DETAIL_CNT
        BEGIN
            SELECT
                  @ITM_CD = ITM_CD
                , @ITM_NM = ITM_NM
                , @PRODUCT_FAMILY = PRODUCT_FAMILY
                , @SL_ITM_PRC_VAL = ROUND
                  (
                      BASE_PRICE *
                      CASE @PLAN_NO % 3
                          WHEN 0 THEN 0.98
                          WHEN 1 THEN 1.00
                          ELSE 1.02
                      END
                  , 2)
              FROM #SelectedItems
             WHERE SL_RLSE_SEQ = @SL_RLSE_SEQ;

            SELECT @SL_ITM_QTY = QTY
              FROM
              (
                  VALUES
                    (1, CONVERT(DECIMAL(18,3),  100))
                   ,(2, CONVERT(DECIMAL(18,3),  200))
                   ,(3, CONVERT(DECIMAL(18,3),  300))
                   ,(4, CONVERT(DECIMAL(18,3),  500))
                   ,(5, CONVERT(DECIMAL(18,3),  800))
                   ,(6, CONVERT(DECIMAL(18,3), 1000))
                   ,(7, CONVERT(DECIMAL(18,3), 1500))
                   ,(8, CONVERT(DECIMAL(18,3), 2000))
                   ,(9, CONVERT(DECIMAL(18,3), 3000))
                   ,(10,CONVERT(DECIMAL(18,3), 5000))
              ) Q(QTY_NO, QTY)
             WHERE QTY_NO = ((@PLAN_NO * 3 + @SL_RLSE_SEQ * 2 - 2) % 10) + 1;

            SET @IN_REQ_DT = DATEADD
            (
                DAY,
                CASE @SL_RLSE_SEQ % 3 WHEN 0 THEN 0 WHEN 1 THEN -2 ELSE 2 END,
                @DUE_DT
            );
            SET @HS_ORD_NO = 'TST2610-'
                           + RIGHT('00' + CONVERT(VARCHAR(2), @PLAN_NO), 2);
            SET @SL_ITM_RMK = N'프레스 수주 테스트데이터 | ' + @PRODUCT_FAMILY;

            DELETE FROM @DtlResult;

            INSERT INTO @DtlResult (RTN_CD, RTN_MSG)
            EXEC dbo.SP_SAL_SL_DTL_INS
                 @CHNL_CD = @CHNL_CD
               , @SL_RLSE_NO = @SL_RLSE_NO
               , @SL_RLSE_SEQ = @SL_RLSE_SEQ
               , @SL_ITM_CD = @ITM_CD
               , @HS_ORD_NO = @HS_ORD_NO
               , @SL_ITM_PRC_VAL = @SL_ITM_PRC_VAL
               , @SL_ITM_QTY = @SL_ITM_QTY
               , @SL_ITM_RMK = @SL_ITM_RMK
               , @IN_REQ_DT = @IN_REQ_DT
               , @LOGIN_USR_ID = @USR_ID;

            SELECT TOP (1)
                   @RTN_CD = RTN_CD,
                   @RTN_MSG = RTN_MSG
              FROM @DtlResult;

            IF ISNULL(@RTN_CD, '') <> 'OK'
            BEGIN
                SET @ERROR_MESSAGE = N'수주디테일 등록 실패: ' + ISNULL(@RTN_MSG, N'응답 없음');
                THROW 51021, @ERROR_MESSAGE, 1;
            END;

            INSERT INTO #CreatedDetails
            (
                SL_RLSE_NO, SL_RLSE_SEQ, ITM_CD, ITM_NM,
                SL_ITM_QTY, SL_ITM_PRC_VAL, CALC_AMT, IN_REQ_DT
            )
            VALUES
            (
                @SL_RLSE_NO, @SL_RLSE_SEQ, @ITM_CD, @ITM_NM,
                @SL_ITM_QTY, @SL_ITM_PRC_VAL,
                @SL_ITM_QTY * @SL_ITM_PRC_VAL, @IN_REQ_DT
            );

            SET @SL_RLSE_SEQ += 1;
        END;

        FETCH NEXT FROM master_cursor INTO
            @PLAN_NO, @ORDER_DT, @CO_IDX, @DETAIL_CNT, @DUE_DAYS,
            @CO_NO, @CO_NM, @PRODUCT_GROUP;
    END;

    CLOSE master_cursor;
    DEALLOCATE master_cursor;

    /* 4. 반영 전 검증 */
    IF (SELECT COUNT(*) FROM #CreatedOrders) <> 30
        THROW 51030, '생성된 수주마스터 건수가 30건이 아닙니다.', 1;

    IF (SELECT COUNT(*) FROM #CreatedDetails) <> 225
        THROW 51031, '생성된 수주디테일 건수가 225건이 아닙니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM #CreatedOrders O
         WHERE O.ORDER_DT < '2026-10-01'
            OR O.ORDER_DT > '2026-10-31'
            OR O.DUE_DT <= O.ORDER_DT
    )
        THROW 51032, '수주일자 또는 납기일 검증에 실패했습니다.', 1;

    IF EXISTS
    (
        SELECT 1
          FROM #CreatedOrders O
          JOIN #CreatedDetails D ON D.SL_RLSE_NO = O.SL_RLSE_NO
         GROUP BY O.SL_RLSE_NO, O.DETAIL_CNT
        HAVING COUNT(*) <> O.DETAIL_CNT
            OR COUNT(*) < 5
            OR COUNT(*) > 10
            OR COUNT(DISTINCT D.ITM_CD) <> COUNT(*)
    )
        THROW 51033, '수주별 디테일 건수 또는 품목 중복 검증에 실패했습니다.', 1;

    IF (SELECT COUNT(*) FROM dbo.TB_CD_CO WHERE CHNL_CD = @CHNL_CD AND CO_NO LIKE 'PRS-C%') <> 20
        THROW 51034, '거래처 DB 저장 건수 검증에 실패했습니다.', 1;

    IF (SELECT COUNT(*) FROM dbo.TB_CD_ITM WHERE CHNL_CD = @CHNL_CD AND ITM_CD LIKE 'PRD-PRS-%') <> 20
        THROW 51035, '품목 DB 저장 건수 검증에 실패했습니다.', 1;

    SELECT
          O.PLAN_NO
        , O.SL_RLSE_NO
        , O.ORDER_DT
        , O.CO_NO
        , O.CO_NM
        , O.DETAIL_CNT
        , O.DUE_DT
      FROM #CreatedOrders O
     ORDER BY O.PLAN_NO;

    SELECT
          D.SL_RLSE_NO
        , D.SL_RLSE_SEQ
        , D.ITM_CD
        , D.ITM_NM
        , D.SL_ITM_QTY
        , D.SL_ITM_PRC_VAL
        , D.CALC_AMT
        , D.IN_REQ_DT
      FROM #CreatedDetails D
     ORDER BY D.SL_RLSE_NO, D.SL_RLSE_SEQ;

    SELECT
          (SELECT COUNT(*) FROM #CreatedOrders) AS MASTER_CNT
        , COUNT(*) AS DETAIL_CNT
        , SUM(D.CALC_AMT) AS TOTAL_CALC_AMT
      FROM #CreatedDetails D;

    IF @APPLY = 1
    BEGIN
        COMMIT;
        SELECT 'COMMIT' AS EXECUTION_RESULT,
               'C250915-SY 테스트 데이터가 반영되었습니다.' AS RESULT_MESSAGE;
    END
    ELSE
    BEGIN
        ROLLBACK;
        SELECT 'ROLLBACK' AS EXECUTION_RESULT,
               '@APPLY=0이므로 모든 생성 데이터가 롤백되었습니다.' AS RESULT_MESSAGE;
    END;
END TRY
BEGIN CATCH
    SELECT
          ERROR_NUMBER()    AS ERROR_NUMBER
        , ERROR_MESSAGE()   AS ERROR_MESSAGE
        , ERROR_PROCEDURE() AS ERROR_PROCEDURE
        , ERROR_LINE()      AS ERROR_LINE;

    IF CURSOR_STATUS('local', 'co_cursor') >= 0
        CLOSE co_cursor;

    IF CURSOR_STATUS('local', 'co_cursor') > -3
        DEALLOCATE co_cursor;

    IF CURSOR_STATUS('local', 'item_cursor') >= 0
        CLOSE item_cursor;

    IF CURSOR_STATUS('local', 'item_cursor') > -3
        DEALLOCATE item_cursor;

    IF CURSOR_STATUS('local', 'master_cursor') >= 0
        CLOSE master_cursor;

    IF CURSOR_STATUS('local', 'master_cursor') > -3
        DEALLOCATE master_cursor;

    IF @@TRANCOUNT > 0
        ROLLBACK;

    THROW;
END CATCH;
