//+------------------------------------------------------------------+
//|                                                    RiskModel.mqh |
//|                                       Risk models for strategies |
//+------------------------------------------------------------------+
#ifndef _RISK_MODEL_MQH_
#define _RISK_MODEL_MQH_

class IRiskModel {
public:
   virtual int GetTakeProfit() = 0;
   virtual int GetStopLoss() = 0;
};

class FixedRiskModel : public IRiskModel {
   private:
      int m_tp;
      int m_sl;
   
   public:
      FixedRiskModel(int tp, int sl) {
         m_tp = tp;
         m_sl = sl;
      }
   
      int GetTakeProfit() override { return m_tp; }
      int GetStopLoss() override { return m_sl; }
};

class AtrRiskModel : public IRiskModel {
   private:
      int m_atrHandle;
      int m_atrPeriod;
      ENUM_TIMEFRAMES m_tf;
      double m_slMult;
      double m_tpMult;
      double m_minAtr;
      double m_maxAtr;
   
      double calcAtrPoints() {
         double buffer[];
         if(CopyBuffer(m_atrHandle, 0, 0, 1, buffer) <= 0)
            return 250; // fallback
         double atr = buffer[0] / _Point;
         atr = MathMax(atr, m_minAtr);
         atr = MathMin(atr, m_maxAtr);
         return atr;
      }
   
   public:
      AtrRiskModel(int atrPeriod, ENUM_TIMEFRAMES tf,
                   double slMult, double tpMult,
                   double minAtr, double maxAtr) 
      {
         m_atrPeriod = atrPeriod;
         m_tf = tf;
         m_slMult = slMult;
         m_tpMult = tpMult;
         m_minAtr = minAtr;
         m_maxAtr = maxAtr;
         m_atrHandle = iATR(_Symbol, tf, atrPeriod);
      }
   
      int GetTakeProfit() override { return int(calcAtrPoints() * m_tpMult); }
      int GetStopLoss() override { return int(calcAtrPoints() * m_slMult); }
};
#endif