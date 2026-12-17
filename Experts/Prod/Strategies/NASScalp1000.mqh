#include <NnExperts.mqh>

class NASScalp1000 : public INnStrategy {
private:
   // Strategy-specific members
   double m_threshold;
   
   double CallIndicatorFunction(int functionIndex, ENUM_TIMEFRAMES period, int shift) override {
      switch (functionIndex) {
         case 0: return m_tracer.getiSAR(period,shift);
         case 1: return m_tracer.get14MA(period,shift);
         case 2: return m_tracer.get14MA(period,shift);
         case 3: return m_tracer.getiSAR(period,shift);
         case 4: return m_tracer.get14MA(period,shift);
         case 5: return m_tracer.get14MA(period,shift);
         case 6: return m_tracer.getiSAR(period,shift);
         case 7: return m_tracer.getiSAR(period,shift);
         case 8: return m_tracer.getiDeMarker(period,shift);
         case 9: return m_tracer.getiRSI(period,shift);
         default: return -1;
      }
   }
public:
   NASScalp1000(Tracer* tracer, Socket* pointGlobalSocket,int magic, string name = "NASScalp1000",int nbIndicators=10) : 
         INnStrategy(name, magic, nbIndicators, new FixedRiskModel(1000, 1000), tracer, pointGlobalSocket) {
      
      m_threshold=0.51;
   }
   
   void Initialize() override {
      m_indicatorPeriods[0]=16388;
      m_indicatorPeriods[1]=16408;
      m_indicatorPeriods[2]=16408;
      m_indicatorPeriods[3]=16408;
      m_indicatorPeriods[4]=16408;
      m_indicatorPeriods[5]=16408;
      m_indicatorPeriods[6]=16408;
      m_indicatorPeriods[7]=16408;
      m_indicatorPeriods[8]=16408;
      m_indicatorPeriods[9]=32769;
      
      m_indicatorShifts[0]=3;
      m_indicatorShifts[1]=0;
      m_indicatorShifts[2]=1;
      m_indicatorShifts[3]=1;
      m_indicatorShifts[4]=2;
      m_indicatorShifts[5]=3;
      m_indicatorShifts[6]=3;
      m_indicatorShifts[7]=8;
      m_indicatorShifts[8]=8;
      m_indicatorShifts[9]=8;
   }
   
   //0: do nothing ; 1: buy ; 2: sell
   int GetAction() override {
      //if too late to open
      if(NnTradeTools::isTooLate(22,00))
      {
         if(NnTradeTools::getOpenPosition(m_magic)>0)
         {
            return EXPERT_ACTION_CLOSE;
         }
         return EXPERT_ACTION_STAND;
      }
      
      //check if we open a new position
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