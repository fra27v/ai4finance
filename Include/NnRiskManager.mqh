#ifndef __NNRISKMANAGER_MQH__
#define __NNRISKMANAGER_MQH__
//+------------------------------------------------------------------+
//| NnRiskManager.mqh                                                |
//+------------------------------------------------------------------+

#include <Trade/DealInfo.mqh>

//-----------------------------------------------------------
// Structure for keeping recent trades
struct TradeRecord {
   datetime closeTime;
   double profit;
   string symbol;
   long     magic;
   bool     closedBySL;
};

class NnRiskManager {
private:
   double       m_riskPercent;   
   string       m_symbol;
   long         m_magic; 
   
   // --- Free fall detection
   TradeRecord m_trades[];
   int          m_maxTrades;     // max number of trades to keep to calculate the fall
   int          m_minTrades;     // min number of trades to keep to calculate the fall
   int          m_maxMinutes;    // Y: max age in minutes
   int          m_freeFallCooldownMinutes; // minutes cooldown after free fall
   double       m_fallRateDetection;
   datetime     m_lastFreeFallRelease;   // free fall release timer
   
   // --- Sequence loss detection
   int       m_consecutiveLosses;           // current streak
   int       m_maxConsecutiveLosses;        // threshold
   int       m_lossCooldownMinutes;         // lock period
   int       m_lossDecayMinutes;            // minutes to let decay one loss from the bucket
   datetime  m_lossRelease;                 // cooldown timer
   datetime  m_lastLossUpdate;              // for decay hybrid
   
   // --- Cooldown after any single SL hit
   datetime     m_lastLossTime;    // Time of the most recent losing trade
   int          m_slCooldownMinutes; // SL cooldown duration

   //--- clean expired trades
   void Cleanup() {
      datetime now = TimeCurrent();
      int size = ArraySize(m_trades);
      int j=0;
      for(int i=0; i<size; i++) {
         if((now - m_trades[i].closeTime) <= m_maxMinutes*60) {
            m_trades[j] = m_trades[i];
            j++;
         }
      }
      ArrayResize(m_trades, j);
      // also enforce X trades max
      if(j > m_maxTrades) {
         ArrayResize(m_trades, m_maxTrades);
      }
   }
   
   // decay consecutive losses over time
   void DecayLosses() {
      if(m_consecutiveLosses <= 0) return;
      datetime now = TimeCurrent();
      int minutesPassed = (int)((now - m_lastLossUpdate) / 60);
      if(minutesPassed > 0) {
         // simple hybrid decay: reduce losses every X minutes
         int decaySteps = minutesPassed / m_lossDecayMinutes; // 1 step per unit
         m_consecutiveLosses = MathMax(0, m_consecutiveLosses - decaySteps);
         m_lastLossUpdate = now;
      }
   }
   
public:
   //--- constructor
   NnRiskManager(long magic,
                  double riskPercent=0.2, 
                  int maxTrades=10, 
                  int minTrades=5, 
                  int maxMinutes=60, 
                  int freeFallCooldown=900, 
                  double fallRateDetection=0.7,
                  int maxConsecLosses=5,
                  int lossCooldownMinutes=720,
                  int lossDecayMinutes=361,
                  int slCooldownMinutes=0) 
   {
      m_magic = magic;
      m_riskPercent = riskPercent;
      m_maxTrades   = maxTrades;
      m_minTrades   = minTrades;
      m_maxMinutes  = maxMinutes;
      m_freeFallCooldownMinutes = freeFallCooldown;
      m_fallRateDetection = fallRateDetection;
      m_lastFreeFallRelease = 0;
      m_symbol      = _Symbol;
      
      m_maxConsecutiveLosses = maxConsecLosses;
      m_lossCooldownMinutes  = lossCooldownMinutes;
      m_lossDecayMinutes     = lossDecayMinutes;
      
      m_lastLossTime = 0; // Initialize to zero (or any time before the EA started)
      m_slCooldownMinutes = slCooldownMinutes; // Set cooldown duration
      
      ArrayResize(m_trades, 0);
   }
   
   long Magic(){
      return m_magic;
   }

    //--- Add a new closed trade (called by GlobalHistoryManager)
    void AddTrade(const TradeRecord &rec) {
        int size = ArraySize(m_trades);
        ArrayResize(m_trades, size + 1);
        
        // shift right
        for(int i=size; i>0; i--) {
            m_trades[i] = m_trades[i-1];
        }
        
        // insert at front
        m_trades[0] = rec;
        
        Cleanup();
    }

    //--- Update safety nets based on the new profit
    void UpdateSafetyNets(double profit, bool closedBySL) {
       // Single Loss Cooldown Logic ---
       if (closedBySL) {
           // Rely on TimeCurrent() as it is executed immediately after the deal close is logged.
           // During OnTradeTransaction, TimeCurrent() is the correct time of the deal execution.
           m_lastLossTime = TimeCurrent(); 
       }
       else {
           // Profitable trade: Clear the loss time. This optimizes the check in InSLCooldown()
           // and acts as a soft-reset of the strategy's penalty status.
           m_lastLossTime = 0;
       }
    
        InFreeFall(); // check for free fall
        
        // consecutive loss check
        if(m_maxConsecutiveLosses>=0){
           DecayLosses();
           if(closedBySL) {
               m_consecutiveLosses++;
               if(m_consecutiveLosses >= m_maxConsecutiveLosses) {
                   m_lossRelease = TimeCurrent() + m_lossCooldownMinutes*60;
               }
           } else {
               // reset on a win
               m_consecutiveLosses = 0;
           }
           m_lastLossUpdate = TimeCurrent();
        }
    }

   //--- detect free fall
   bool InFreeFall() {
      if(m_fallRateDetection<0){
         return false;
      }
 
      int size = ArraySize(m_trades);
      if(size < m_minTrades) return false; // wait until we have N trades
   
      // count losses
      int losses = 0;
      double sumProfit=0.0;
      for(int i=0; i<size; i++) {
         if(m_trades[i].profit < 0) losses++;
      }
   
      double lossRatio = (double)losses / size;
   
      // trigger
      if(lossRatio >= m_fallRateDetection) {
         m_lastFreeFallRelease = TimeCurrent() + m_freeFallCooldownMinutes * 60;
         return true;
      }
      return false;
   }

   //Cooldown after any SL in the strategy
   bool InSLCooldown() {
       // Cooldown is not active if no loss has been recorded.
       if (m_lastLossTime == 0) {
           return false;
       }
       
       // Calculate the time when the cooldown officially ends.
       // Convert minutes to seconds (60 seconds/minute).
       datetime lockReleaseTime = m_lastLossTime + m_slCooldownMinutes * 60; 
       
       // Check if the current simulated time is still within the cooldown window.
       if (TimeCurrent() < lockReleaseTime) {
           return true;
       }
       
       return false;
   }

   //--- check if currently locked
   bool IsLocked() {
      return (IsFreeFallLocked() || InLossLock() || InSLCooldown());
   }
   
   //--- check if currently locked in free fall
   bool IsFreeFallLocked() {
      return (TimeCurrent() < m_lastFreeFallRelease);
   }
   
   // check if locked by loss sequence
   bool InLossLock() {
      return (TimeCurrent() < m_lossRelease);
   }


   //--- Confidence weight (sigmoid around 0.5)
   double ConfidenceWeight(double nnValue) {
      double k = 10.0; // steepness
      return 1.0 / (1.0 + MathExp(-k * (nnValue - 0.5)));
   }

   //--- Lots as % of equity
   double AccountRiskedLots(double nnWeight, double baseLots) {
      double equity = AccountInfoDouble(ACCOUNT_EQUITY);
      double riskLot = (equity * m_riskPercent / 1000.0); // 0.01 lot per 1000 per 1%
      return baseLots * nnWeight * riskLot;
   }



   //--- Final lot calculation
   double CalculateLots(double nnValue, double baseLots) {
      double nnWeight   = ConfidenceWeight(nnValue);
      double dynLots    = AccountRiskedLots(nnWeight,baseLots);
      double finalLots  = NormalizeDouble(dynLots,1);
      return finalLots;
   }

   //--- Order wrappers
   ulong OrderBuy(double nnValue,double baseLots,double STP, double TKP){
      double finalLots  = CalculateLots(nnValue, baseLots);
      
   	MqlTick latest_price; // Structure to get the latest prices      
   	SymbolInfoTick(Symbol(),latest_price); // Assign current prices to structure 
      MqlTradeRequest mrequest;  // To be used for sending our trade requests
      MqlTradeResult mresult;    // To be used to get our trade results
      ZeroMemory(mrequest);     // Initialization of mrequest structure
      
      int FillingMode=(int)SymbolInfoInteger(_Symbol,SYMBOL_FILLING_MODE);
      
    
      mrequest.action = TRADE_ACTION_DEAL;                                // immediate order execution
      double sl=latest_price.ask - STP*_Point;
      mrequest.sl = NormalizeDouble(sl,_Digits); // Stop Loss
      double tp=latest_price.ask + TKP*_Point;
      mrequest.tp = NormalizeDouble(tp,_Digits); // Take Profit
      mrequest.symbol = _Symbol;                                         // currency pair
      mrequest.volume = finalLots;                    // number of lots to trade
      mrequest.magic = m_magic;                                        // Order Magic Number
      mrequest.type = ORDER_TYPE_BUY;                                     // Buy Order
      mrequest.type_filling = ORDER_FILLING_IOC;
      mrequest.deviation=100;                                            // Deviation from current price
      //--- send order
      //Print("BUY: Price: ",latest_price.ask," - tp=",tp," - sl=",sl);
      ulong newTicket=-1;
      if(OrderSend(mrequest,mresult))
      {    
         if(mresult.retcode==TRADE_RETCODE_DONE)
         {
            newTicket=mresult.deal;
         }
         Print(__FUNCTION__,": ",mresult.comment," reply code ",mresult.retcode);
      }
      return newTicket;   
   }

   ulong OrderSell(double nnValue,double baseLots,double STP, double TKP){
      double finalLots  = CalculateLots(nnValue, baseLots);
   
   	MqlTick latest_price; // Structure to get the latest prices      
   	SymbolInfoTick(Symbol(),latest_price); // Assign current prices to structure 
      MqlTradeRequest mrequest;  // To be used for sending our trade requests
      MqlTradeResult mresult;    // To be used to get our trade results
      ZeroMemory(mrequest);     // Initialization of mrequest structure
      
      int FillingMode=(int)SymbolInfoInteger(_Symbol,SYMBOL_FILLING_MODE);
      
    
      mrequest.action = TRADE_ACTION_DEAL;                                // immediate order execution
      double sl=latest_price.bid + STP*_Point;
      mrequest.sl = NormalizeDouble(sl,_Digits); // Stop Loss
      double tp=latest_price.bid - TKP*_Point;
      mrequest.tp = NormalizeDouble(tp,_Digits); // Take Profit
      mrequest.symbol = _Symbol;                                         // currency pair
      mrequest.volume = finalLots;                    // number of lots to trade
      mrequest.magic = m_magic;                                        // Order Magic Number
      mrequest.type = ORDER_TYPE_SELL;                                     // Buy Order
      mrequest.type_filling = ORDER_FILLING_IOC;
      mrequest.deviation=100;                                             // Deviation from current price
      //--- send order
      ulong newTicket=-1;
      if(OrderSend(mrequest,mresult))
      {
         if(mresult.retcode==TRADE_RETCODE_DONE)
         {
            newTicket=mresult.deal;
         }
         Print(__FUNCTION__,": ",mresult.comment," reply code ",mresult.retcode);
      }
      return newTicket;
   }

};

#endif