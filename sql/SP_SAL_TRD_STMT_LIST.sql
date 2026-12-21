USE [KSTD];
GO

/*
    거래명세서 목록: IGS 출고 상세 1건당 1행. DB 적용하지 않은 검토용 SQL.
    근거: fix_inaud_c2_c3_inspection_regular_receipt.sql의 수불 컬럼,
          alter_sp_sal_sl_result_list_amt_fix.sql의 수주/품목/거래처 연결 방식.
    수주 상세 연결은 최초 요청에서 제공한 SP_INAUD_IGS_HIST 연결 조건을 잠정 유지한다.
    SP_INAUD_IGS_HIST / SP_INAUD_IGS_INSERT 전체 정의는 저장소에서 확인하지 못했다.

    [적용 전 확인 필수]
    1. 사용자 확인: 판매등록 금액/단가는 TB_SL_RLSE_CMD_DTL.ITM_AMT/ITM_PRC.
       saleRlseYM_LOT의 TB_INAUD_HIS.ORD_NO/ORD_SEQ는 출고지시 키,
       CONN_NO/CONN_SEQ는 수주 키다. HIS INSERT에 등록금액은 전달되지 않는다.
    2. HIS -> DTL 변환 정의가 없어 CMD와 DTL의 유일 연결키는 미확인이다.
       수주번호만으로 CMD를 JOIN하거나 TOP 1로 한 건을 선택하지 않는다.
       따라서 CMD 등록금액 우선 적용은 아직 미구현이다. 아래는 수불 저장값 기준 후보 SQL.
    3. INAUD_PRC/INAUD_AMT의 IGS 저장 경로 및 INAUD_AMT의 세전 여부는 미확인.
       DTL.ORD_NO/ORD_SEQ를 수주 키로 보는 기존 조건도 후속 변환 정의로 확인해야 한다.
       관계/금액 검증 전에는 이 결과를 확정 거래명세서 인쇄에 사용하지 않는다.
    4. 금액 후보: INAUD_AMT 우선, NULL일 때만 INAUD_PRC * INAUD_QTY.
       0원은 유지한다. 수주단가 대체/할인율 재적용은 하지 않는다.
       확정 업무 규칙에 따라 부가세는 ROUND(공급가 * 0.1, 0), 합계는 공급가 + 부가세.
       기존 판매관리의 원 단위 반올림/NUMERIC(18,3) 패턴 사용. IR 면세 예외는 적용하지 않는다.
    5. 실제 키 유일성/PK, 날짜 차이, 건수/금액은 DB 미검증.
       관계 조사: trd_stmt_analysis/inspect_trd_stmt_relation.sql.
       목록 검증: trd_stmt_analysis/validate_trd_stmt_select.sql.
    이 파일은 배포하지 않았으며, 프로시저 본문은 조회만 수행한다.
*/
CREATE OR ALTER PROCEDURE dbo.SP_SAL_TRD_STMT_LIST
(
      @CHNL_CD    VARCHAR(50)
    , @FM_DT      VARCHAR(10)   -- YYYY-MM-DD
    , @TO_DT      VARCHAR(10)   -- YYYY-MM-DD
    , @CO_NO      VARCHAR(50) = NULL
)
AS
BEGIN
    SET NOCOUNT ON;

    SET @CHNL_CD = NULLIF(LTRIM(RTRIM(@CHNL_CD)), '');
    SET @CO_NO = NULLIF(LTRIM(RTRIM(@CO_NO)), '');

    DECLARE @FM_DATE DATE = TRY_CONVERT(DATE, @FM_DT, 23);
    DECLARE @TO_DATE DATE = TRY_CONVERT(DATE, @TO_DT, 23);

    IF @CHNL_CD IS NULL
        THROW 51901, 'CHNL_CD is required.', 1;
    IF @FM_DATE IS NULL OR DATALENGTH(@FM_DT) <> 10 OR CONVERT(VARCHAR(10), @FM_DATE, 23) <> @FM_DT
        THROW 51902, 'FM_DT must be YYYY-MM-DD.', 1;
    IF @TO_DATE IS NULL OR DATALENGTH(@TO_DT) <> 10 OR CONVERT(VARCHAR(10), @TO_DATE, 23) <> @TO_DT
        THROW 51903, 'TO_DT must be YYYY-MM-DD.', 1;
    IF @FM_DATE > @TO_DATE
        THROW 51904, 'FM_DT cannot be greater than TO_DT.', 1;
    IF @TO_DATE = CONVERT(DATE, '99991231', 112)
        THROW 51905, 'TO_DT must be earlier than 9999-12-31.', 1;

    -- 날짜 조건은 업무 출고일자에 적용. 컬럼에 CONVERT를 적용하지 않는다.
    -- 마스터 없는 상세/업무일자 NULL은 기간 조회에 포함되지 않으며 CRE_DT로 대체하지 않는다.
    SELECT ROW_NUMBER() OVER (ORDER BY T2.INAUD_DT DESC, T1.INSRL_NO DESC, T1.INSRL_SEQ) AS RN
         , T1.INSRL_NO
         , T1.INSRL_SEQ
         , T1.ORD_NO AS SL_RLSE_NO -- 잠정 수주 키. HIS -> DTL 변환 확인 필요
         , CONVERT(VARCHAR(10), T4.SL_RLSE_DT, 23) AS SL_RLSE_DT
         , CONVERT(VARCHAR(10), T2.INAUD_DT, 23) AS INAUD_DT
         , T1.CO_NO -- 출고 상세 거래처 기준. 수주 거래처로 임의 대체하지 않는다.
         , ISNULL(T6.ABBR_NM, T6.CO_NM) AS CO_NM
         , T1.ITM_CD
         , T5.ITM_NM
         , T3.SL_ITM_QTY
         , T1.INAUD_QTY
         , T1.INAUD_PRC AS ITM_PRC -- 수불 저장단가. CMD 등록단가 전달 여부 미확인
         , T20.SUPPLY_AMT -- 수불 금액 후보. CMD 등록금액 우선 적용은 관계 확인 후 구현
         , T21.TAX_AMT
         , T20.SUPPLY_AMT + T21.TAX_AMT AS TOTAL_AMT
         , T1.INAUD_RMK
      FROM dbo.TB_INAUD_DTL AS T1
      JOIN dbo.TB_INAUD_MAST AS T2
        ON T2.CHNL_CD = T1.CHNL_CD
       AND T2.INSRL_NO = T1.INSRL_NO
      LEFT JOIN dbo.TB_SL_RLSE_DTL AS T3
        ON T3.CHNL_CD = T1.CHNL_CD
       AND T3.SL_RLSE_NO = T1.ORD_NO
       AND T3.SL_RLSE_SEQ = T1.ORD_SEQ
      LEFT JOIN dbo.TB_SL_RLSE AS T4
        ON T4.CHNL_CD = T1.CHNL_CD
       AND T4.SL_RLSE_NO = T1.ORD_NO
      LEFT JOIN dbo.TB_CD_ITM AS T5
        ON T5.CHNL_CD = T1.CHNL_CD
       AND T5.ITM_CD = T1.ITM_CD
      LEFT JOIN dbo.TB_CD_CO AS T6
        ON T6.CHNL_CD = T1.CHNL_CD
       AND T6.CO_NO = T1.CO_NO
      CROSS APPLY
      (
          SELECT CAST(COALESCE(T1.INAUD_AMT, T1.INAUD_PRC * T1.INAUD_QTY) AS NUMERIC(18, 3)) AS SUPPLY_AMT
      ) AS T20
      CROSS APPLY
      (
          SELECT CAST(ROUND(T20.SUPPLY_AMT * CAST(0.1 AS NUMERIC(2, 1)), 0) AS NUMERIC(18, 3)) AS TAX_AMT
      ) AS T21
     WHERE T1.CHNL_CD = @CHNL_CD
       AND T1.INAUD_CD = 'IGS'
       AND T2.INAUD_DT >= @FM_DATE
       AND T2.INAUD_DT < DATEADD(DAY, 1, @TO_DATE)
       AND (@CO_NO IS NULL OR T1.CO_NO = @CO_NO)
     ORDER BY T2.INAUD_DT DESC, T1.INSRL_NO DESC, T1.INSRL_SEQ
    OPTION (RECOMPILE);
END;
GO

/* 별도 테스트 예시: 현재 DB에 설치되지 않았으므로 실행하지 않음.
   DDL 없이 검증하려면 trd_stmt_analysis/select_trd_stmt_list.sql을 사용한다.
EXEC dbo.SP_SAL_TRD_STMT_LIST
     @CHNL_CD = 'C250915-SY',
     @FM_DT = '2021-01-01',
     @TO_DT = '2030-01-01',
     @CO_NO = NULL;
*/
