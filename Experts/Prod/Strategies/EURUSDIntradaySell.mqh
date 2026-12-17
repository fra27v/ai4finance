//+------------------------------------------------------------------+
//|                                             EURUSD INTRADAY SELL |
//+------------------------------------------------------------------+
#ifndef _NN_EURUSDINTRADAYSELL_MQH_
#define _NN_EURUSDINTRADAYSELL_MQH_
#include <NnExperts.mqh>


class EURUSDIntradaySell : public INnStrategy {
private:
   // Strategy-specific members
   double m_threshold;
   
   double CallIndicatorFunction(int functionIndex, ENUM_TIMEFRAMES period, int shift) override {
      switch (functionIndex) {
			case 0: return m_tracer.getiWPR(period,shift);
			case 1: return m_tracer.getiAdx(period,shift);
			case 2: return m_tracer.getOpen(period,shift);
			case 3: return m_tracer.getHigh(period,shift);
			case 4: return m_tracer.getLow(period,shift);
			case 5: return m_tracer.getiSAR(period,shift);
			case 6: return m_tracer.getiMFI(period,shift);
			case 7: return m_tracer.getiMACDSig(period,shift);
			case 8: return m_tracer.get10MA(period,shift);
			case 9: return m_tracer.getOpen(period,shift);
			case 10: return m_tracer.getLow(period,shift);
			case 11: return m_tracer.getiCCI(period,shift);
			case 12: return m_tracer.getiStochA(period,shift);
			case 13: return m_tracer.getHurstExponent(period,shift);
			case 14: return m_tracer.getiATR(period,shift);
			case 15: return m_tracer.getLow(period,shift);
			case 16: return m_tracer.getOpen(period,shift);
			case 17: return m_tracer.getLow(period,shift);
			case 18: return m_tracer.getiSAR(period,shift);
			case 19: return m_tracer.getHurstExponent(period,shift);
			case 20: return m_tracer.getClose(period,shift);
			case 21: return m_tracer.getOpen(period,shift);

         default: return -1;
      }
   }
public:
   EURUSDIntradaySell(Tracer* tracer, Socket* expsocket,int magic, string name = "EURUSDIntradaySell",int nbIndicators=22) : 
         INnStrategy(name, magic, nbIndicators, 
            new AtrRiskModel(DEFAULTATRPERIOD, DEFAULTATRTF, 1.3, 2.5, 150, 500), 
            tracer, expsocket) {
      
      m_threshold=0.51;
   }
   
   void Initialize() override {
		m_indicatorPeriods[0]=15;
		m_indicatorShifts[0]=2;
		m_indicatorPeriods[1]=30;
		m_indicatorShifts[1]=0;
		m_indicatorPeriods[2]=16385;
		m_indicatorShifts[2]=1;
		m_indicatorPeriods[3]=16385;
		m_indicatorShifts[3]=5;
		m_indicatorPeriods[4]=16385;
		m_indicatorShifts[4]=8;
		m_indicatorPeriods[5]=16388;
		m_indicatorShifts[5]=0;
		m_indicatorPeriods[6]=16388;
		m_indicatorShifts[6]=0;
		m_indicatorPeriods[7]=16388;
		m_indicatorShifts[7]=0;
		m_indicatorPeriods[8]=16388;
		m_indicatorShifts[8]=2;
		m_indicatorPeriods[9]=16388;
		m_indicatorShifts[9]=3;
		m_indicatorPeriods[10]=16408;
		m_indicatorShifts[10]=0;
		m_indicatorPeriods[11]=16408;
		m_indicatorShifts[11]=0;
		m_indicatorPeriods[12]=16408;
		m_indicatorShifts[12]=0;
		m_indicatorPeriods[13]=16408;
		m_indicatorShifts[13]=0;
		m_indicatorPeriods[14]=16408;
		m_indicatorShifts[14]=0;
		m_indicatorPeriods[15]=16408;
		m_indicatorShifts[15]=1;
		m_indicatorPeriods[16]=16408;
		m_indicatorShifts[16]=8;
		m_indicatorPeriods[17]=16408;
		m_indicatorShifts[17]=8;
		m_indicatorPeriods[18]=16408;
		m_indicatorShifts[18]=13;
		m_indicatorPeriods[19]=32769;
		m_indicatorShifts[19]=0;
		m_indicatorPeriods[20]=32769;
		m_indicatorShifts[20]=13;
		m_indicatorPeriods[21]=32769;
		m_indicatorShifts[21]=13;

   }
   
   //0: do nothing ; 1: buy ; 2: sell
   int GetAction() override {
      //EVENTUAL FILTERS LIKE SPREAD OR HOURS

      datetime tm=TimeCurrent();
      MqlDateTime now;
      TimeToStruct(tm,now);	  
      if(now.hour<4 || now.hour>=22){
         return EXPERT_ACTION_STAND;
      }

      if(startCalculation()){
         UpdateNnValue();
         double nnValue=GetLastNnValue();
         if(nnValue>=m_threshold)
         {
            return EXPERT_ACTION_SELL; //BUY OR SELL
         }
      }
      
      return EXPERT_ACTION_STAND;
   }
};

#endif