USE [KSTD];
GO
-- DDL 없이 프로시저 본문을 검증하는 SELECT 스크립트. DB 미실행.
-- 수불 저장금액 기반 후보 계산. CMD 연결 미확정 사항은 SP_SAL_TRD_STMT_LIST.sql 상단 참조.
DECLARE @CHNL_CD VARCHAR(50) = 'C250915-SY';
DECLARE @FM_DT VARCHAR(10) = '2021-01-01';
DECLARE @TO_DT VARCHAR(10) = '2030-01-01';
DECLARE @CO_NO VARCHAR(50) = NULL;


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
