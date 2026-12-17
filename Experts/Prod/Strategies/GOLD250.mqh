#include <NnExperts.mqh>

class Gold250 : public INnStrategy {
private:
   // Strategy-specific members
   double m_threshold;
   
   double CallIndicatorFunction(int functionIndex, ENUM_TIMEFRAMES period, int shift) override {
      switch (functionIndex) {
         case 0: return m_tracer.getLow(period,shift);
         case 1: return m_tracer.getiWPR(period,shift);
         case 2: return m_tracer.getOpen(period,shift);
         case 3: return m_tracer.getOpen(period,shift);
         case 4: return m_tracer.get10MA(period,shift);
         case 5: return m_tracer.get10MA(period,shift);
         case 6: return m_tracer.getOpen(period,shift);
         case 7: return m_tracer.getOpen(period,shift);
         case 8: return m_tracer.getClose(period,shift);
         case 9: return m_tracer.getLow(period,shift);
         case 10: return m_tracer.getiRSI(period,shift);
         default: return -1;
      }
   }
public:
   Gold250(Tracer* tracer, Socket* pointGlobalSocket,int magic, string name = "GOLD250",int nbIndicators=11) : 
         INnStrategy(name, magic, nbIndicators, new FixedRiskModel(250, 250), tracer, pointGlobalSocket) {
      
      m_threshold=0.51;
   }
   
   void Initialize() override {
      m_indicatorPeriods[0]=16388;
      m_indicatorPeriods[1]=16388;
      m_indicatorPeriods[2]=16408;
      m_indicatorPeriods[3]=16408;
      m_indicatorPeriods[4]=16408;
      m_indicatorPeriods[5]=16408;
      m_indicatorPeriods[6]=16408;
      m_indicatorPeriods[7]=16408;
      m_indicatorPeriods[8]=16408;
      m_indicatorPeriods[9]=32769;
      m_indicatorPeriods[10]=32769;
      
      m_indicatorShifts[0]=0;
      m_indicatorShifts[1]=3;
      m_indicatorShifts[2]=0;
      m_indicatorShifts[3]=1;
      m_indicatorShifts[4]=1;
      m_indicatorShifts[5]=2;
      m_indicatorShifts[6]=3;
      m_indicatorShifts[7]=5;
      m_indicatorShifts[8]=13;
      m_indicatorShifts[9]=0;
      m_indicatorShifts[10]=8;
   }
   
   //0: do nothing ; 1: buy ; 2: sell
   int GetAction() override {
      if(NnTradeTools::isTooLate(22,00))
      {
         if(NnTradeTools::getOpenPosition(m_magic)>0)
         {
            return EXPERT_ACTION_CLOSE;
         }
         return EXPERT_ACTION_STAND;
      }
   
      if(startCalculation()){
         UpdateNnValue();
         double nnValue=GetLastNnValue();
         if(nnValue>=m_threshold)
         {
            return EXPERT_ACTION_BUY;
         }
      }
      
      //check if we modify an existing position
      if(CandidateExtendWinningPosition())
      {
         UpdateNnValue();
         double nnValue=GetLastNnValue();
         if(nnValue>=m_threshold)
         {
            return EXPERT_ACTION_EXTEND_POSITION;
         }
      }
      
      //Default: do nothing
      return EXPERT_ACTION_STAND;
   }
   
   // Other strategy-specific methods
};