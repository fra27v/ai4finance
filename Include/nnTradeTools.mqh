//+------------------------------------------------------------------+
//|                                                 nnTradeTools.mqh |
//+------------------------------------------------------------------+
#ifndef _NN_TRADE_TOOLS_MQH_
#define _NN_TRADE_TOOLS_MQH_


#include <Trade\Trade.mqh>
#include <Generic\HashMap.mqh>

class NnTradeTools
  {
private:

public:
                     NnTradeTools();
                     ~NnTradeTools();
                     static void breakHeaven(ulong ticket, double triggerPercTkp, int marginPoints);
                     static void trailingStop(ulong ticket, double stopPoints);
                     static void trailingDistance(ulong ticket);
                     static bool candleChange(ENUM_TIMEFRAMES period, datetime lastcheck);
                     static bool isPositionOpen(long EA_magic);
                     static ulong getOpenPosition(long EA_magic);
                     static ulong orderBuyPonderate(double nnValue,double lots,double STP, double TKP, int EA_Magic);
                     static ulong buyNow(double lots,double STP, double TKP, ulong EA_Magic);
                     static ulong orderSellPonderate(double nnValue,double lots,double STP, double TKP, int EA_Magic);
                     static ulong sellNow(double lots,double STP, double TKP, ulong EA_Magic);
                     static bool isTooLateFriday(int hour,int minute);
                     static bool isTooLate(int hour,int minute);
                     static bool closePosition(ulong ticket);
                     static bool closeIfTooLate(int hour,int minute,int magic);
                     static bool PartialClosePosition(ulong ticket, double lotsToClose);
                     static bool PositionModifyFromCurrentPrice(ulong ticket, int newTPPoints, int newSLPoints);
                     static bool IsInTPZone(ulong positionTicket, int strategyTPPoints, double thresholdPercent);
                     static bool IsTradingDay(const ENUM_DAY_OF_WEEK& daysOfWeek[]);
  };

NnTradeTools::NnTradeTools()
  {
  }

NnTradeTools::~NnTradeTools()
  {
  }
//+------------------------------------------------------------------+

//+------------------------------------------------------------------+
//   Neural Networks trading UTILITY FUNCTIONS
//+------------------------------------------------------------------+


//+------------------------------------------------------------------+
void NnTradeTools::breakHeaven(ulong ticket, double triggerPercTkp, int marginPoints){
   CTrade m_trade; 
   PositionSelectByTicket(ticket);
   double profit=PositionGetDouble(POSITION_PROFIT);
   double positionTP=PositionGetDouble(POSITION_TP);
   double positionSL=PositionGetDouble(POSITION_SL);
   double positionOpen=PositionGetDouble(POSITION_PRICE_OPEN);
   double currentPrice=PositionGetDouble(POSITION_PRICE_CURRENT);
   ENUM_POSITION_TYPE positionType=(ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
   if(profit>0 && MathAbs(currentPrice-positionOpen)>(MathAbs(positionOpen-positionTP)*triggerPercTkp) ){
      if(positionType==POSITION_TYPE_SELL && positionOpen<positionSL){
         m_trade.PositionModify(ticket,positionOpen-marginPoints*_Point,positionTP);
      }
      if(positionType==POSITION_TYPE_BUY && positionOpen>positionSL){
         m_trade.PositionModify(ticket,positionOpen+marginPoints*_Point,positionTP);
      }   
   }
}

void NnTradeTools::trailingStop(ulong ticket, double stopPoints){
   CTrade m_trade; 
   double positionTP=PositionGetDouble(POSITION_TP);
   double positionSL=PositionGetDouble(POSITION_SL);
   double positionOpen=PositionGetDouble(POSITION_PRICE_OPEN);
   double currentPrice=PositionGetDouble(POSITION_PRICE_CURRENT);
   ENUM_POSITION_TYPE positionType=(ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
   if(MathAbs(currentPrice-positionTP)>stopPoints*_Point){
      return;
   }
   if(positionType==POSITION_TYPE_BUY){
      m_trade.PositionModify(ticket,currentPrice-stopPoints*_Point,currentPrice+stopPoints*_Point);
   }
   if(positionType==POSITION_TYPE_SELL){
      m_trade.PositionModify(ticket,currentPrice+stopPoints*_Point ,currentPrice-stopPoints*_Point);
   }
}

bool NnTradeTools::PositionModifyFromCurrentPrice(ulong ticket, int newTPPoints, int newSLPoints){
   if(ticket <= 0) return false;
   if(!PositionSelectByTicket(ticket)) return false;
   long pos_type = (long)PositionGetInteger(POSITION_TYPE);
   
	MqlTick latest_price; // Structure to get the latest prices      
	SymbolInfoTick(Symbol(),latest_price); // Assign current prices to structure 
   MqlTradeRequest mrequest;  // To be used for sending our trade requests
   MqlTradeResult mresult;    // To be used to get our trade results
   ZeroMemory(mrequest);     // Initialization of mrequest structure
   double newTP=-1;
   double newSL=-1;
   if(pos_type == POSITION_TYPE_BUY){
      newTP=NormalizeDouble(latest_price.ask + (newTPPoints * _Point), _Digits);
      newSL=NormalizeDouble(latest_price.ask - (newSLPoints * _Point), _Digits);
   }
   else if(pos_type == POSITION_TYPE_SELL) {
      newTP=NormalizeDouble(latest_price.bid - (newTPPoints * _Point), _Digits);
      newSL=NormalizeDouble(latest_price.bid + (newSLPoints* _Point), _Digits);            
   }   
   CTrade m_trade;
   return m_trade.PositionModify(ticket,newSL,newTP);
}


void NnTradeTools::trailingDistance(ulong ticket){
   CTrade m_trade; 
   double positionTP=PositionGetDouble(POSITION_TP);
   double positionSL=PositionGetDouble(POSITION_SL);
   double positionOpen=PositionGetDouble(POSITION_PRICE_OPEN);
   double currentPrice=PositionGetDouble(POSITION_PRICE_CURRENT);
   ENUM_POSITION_TYPE positionType=(ENUM_POSITION_TYPE)PositionGetInteger(POSITION_TYPE);
   double diff=MathAbs(currentPrice-positionTP);
   if(positionType==POSITION_TYPE_BUY && (currentPrice-positionSL)>diff ){
      m_trade.PositionModify(ticket,currentPrice-diff,positionTP);
   }
   if(positionType==POSITION_TYPE_SELL && (positionSL-currentPrice)>diff){
      m_trade.PositionModify(ticket,currentPrice+diff ,positionTP);
   }
}

bool NnTradeTools::candleChange(ENUM_TIMEFRAMES period, datetime lastcheck){
   datetime newTime = iTime(_Symbol,period,0);
   return(newTime!=lastcheck);
}

bool NnTradeTools::isPositionOpen(long EA_magic){
//--- Do we have positions opened already?
    bool isPositionOpen=false;
    if (PositionSelect(_Symbol) ==true)  // we have an opened position
    {
      long magic=PositionGetInteger(POSITION_MAGIC);
      if(magic==EA_magic)
      {
         isPositionOpen=true;
         return(true);
      }
	}   
   //--- number of current pending orders
   int total=PositionsTotal();
   for (int i=0; i<total; i++) 
   {     
      ulong ticket=PositionGetTicket(i);
      if(PositionSelectByTicket(ticket))
      {
         long magic=PositionGetInteger(POSITION_MAGIC);
         if(magic==EA_magic)
         {
            isPositionOpen=true;
            return(true);
         }  
      }
   }
   return(isPositionOpen);
}

ulong NnTradeTools::getOpenPosition(long EA_magic){
//--- Do we have positions opened already?
   ulong ticketNotFound=0;  
   //--- number of current pending orders
   int total=PositionsTotal();
   for (int i=0; i<total; i++) 
   {     
      ulong positionTicket=PositionGetTicket(i);
      if(PositionSelectByTicket(positionTicket))
      {
         long magic=PositionGetInteger(POSITION_MAGIC);
         if(magic==EA_magic)
         {
            return(positionTicket);
         }  
      }
   }
   return(ticketNotFound);
}

ulong NnTradeTools::orderBuyPonderate(double nnValue,double lots,double STP, double TKP, int EA_Magic){
   double probabilityLots=(nnValue-0.5)*(lots*9)/0.5+lots;
   probabilityLots = NormalizeDouble(probabilityLots,1);                                            // number of lots to trade
   ulong ticket = buyNow(probabilityLots,STP, TKP, EA_Magic);
   #ifdef NN_LOG_TRANSACTION_PB_EVALUATION
   if(ticket>0){
      brierScore.write(ticket+","+nnValue);
   }
   #endif 
   return ticket;
}

ulong NnTradeTools::buyNow(double lots,double STP, double TKP, ulong EA_Magic){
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
   mrequest.volume = lots;                         // number of lots to trade
   mrequest.magic = EA_Magic;                                        // Order Magic Number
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

ulong NnTradeTools::orderSellPonderate(double nnValue,double lots,double STP, double TKP, int EA_Magic){
   double probabilityLots=(nnValue-0.5)*(lots*9)/0.5+lots;
   probabilityLots = NormalizeDouble(probabilityLots,1);                                            // number of lots to trade
   ulong ticket= sellNow(probabilityLots,STP, TKP, EA_Magic);
   #ifdef NN_LOG_TRANSACTION_PB_EVALUATION
   if(ticket>0){
      brierScore.write(ticket+","+nnValue);
   } 
   #endif 
   return ticket;
}

ulong NnTradeTools::sellNow(double lots,double STP, double TKP, ulong EA_Magic){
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
   mrequest.volume = lots;                                            // number of lots to trade
   mrequest.magic = EA_Magic;                                        // Order Magic Number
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

bool NnTradeTools::IsTradingDay(const ENUM_DAY_OF_WEEK& daysOfWeek[]){
   // Get the current day of the week
   datetime tm=TimeCurrent();
   MqlDateTime now;
   TimeToStruct(tm,now);
   ENUM_DAY_OF_WEEK currentDay=(ENUM_DAY_OF_WEEK)now.day_of_week;

   // Loop through the input array to check for a match
   for(int i = 0; i < ArraySize(daysOfWeek); i++)
  {
      // If the current day matches an element in the array, return true
      if(currentDay == daysOfWeek[i])
      {
         return true;
      }
  }
   
   // If no match was found after checking all elements, return false
   return false;
}

bool NnTradeTools::isTooLateFriday(int hour,int minute){
   datetime tm=TimeCurrent();
   MqlDateTime now;
   TimeToStruct(tm,now);

   int hourNow=now.hour;
   int minuteNow=now.min;
   int dow=now.day_of_week;
   
   return (dow==5 && hourNow>=hour && minuteNow>=minute);
}

bool NnTradeTools::isTooLate(int hour,int minute){
   datetime tm=TimeCurrent();
   MqlDateTime now;
   TimeToStruct(tm,now);

   int hourNow=now.hour;
   int minuteNow=now.min;
   return (hourNow>hour || (hourNow==hour && minuteNow>=minute) );
}

bool NnTradeTools::closePosition(ulong ticket){
   CTrade m_trade; 
   return m_trade.PositionClose(ticket);
}

bool NnTradeTools::closeIfTooLate(int hour,int minute,int magic){
   //if too late to keep open
   if(NnTradeTools::isTooLateFriday(hour,minute))
   {
      ulong ticketToClose=0;
      ticketToClose=NnTradeTools::getOpenPosition(magic);
      if(ticketToClose>0)
      {
         return NnTradeTools::closePosition(ticketToClose);
      }
      return false;
   }
   return false;
}

bool NnTradeTools::PartialClosePosition(ulong ticket, double lotsToClose) {
    CTrade trade;
    MqlTradeRequest request;
    MqlTradeResult result;

    trade.PositionClosePartial(ticket, lotsToClose);
    
    // Check for success
    if (trade.ResultRetcode() == TRADE_RETCODE_DONE) {
        return true;
    } else {
        Print("Partial close failed. Error code: " + (string)trade.ResultRetcode());
        return false;
    }
}

bool NnTradeTools::IsInTPZone(ulong positionTicket, int strategyTPPoints, double thresholdPercent)
{
    if (!PositionSelectByTicket(positionTicket)) {
        return false;
    }

    // fetch position details
    long pos_type = (long)PositionGetInteger(POSITION_TYPE);
    string sym = PositionGetString(POSITION_SYMBOL);
    double currentTP = PositionGetDouble(POSITION_TP);
    double currentPrice = (pos_type == POSITION_TYPE_BUY) ? SymbolInfoDouble(sym, SYMBOL_BID) : SymbolInfoDouble(sym, SYMBOL_ASK);

    if(currentTP == 0) return false; // no TP set

    // Convert strategy TP (points) into price distance and threshold
    double tpDistancePrice = strategyTPPoints * SymbolInfoDouble(sym, SYMBOL_POINT);
    double thresholdPrice = tpDistancePrice * thresholdPercent;

    double distanceToTP = MathAbs(currentTP - currentPrice);

    return distanceToTP <= thresholdPrice;
}

//+------------------------------------------------------------------+
//|     CircularBufferCache                                          |
//+------------------------------------------------------------------+
// In the top section
class CircularBufferCache
{
private:
    struct CacheItem
    {
        string key;
        double value;
    };
    
    CacheItem entries[];           // Fixed array to store entries
    CHashMap<string, int> indexMap; // Map keys to indices in the array
    int maxSize;
    int nextIndex;                // Next position to write to
    
public:
    CircularBufferCache(int size)
    {
        maxSize = size;
        nextIndex = 0;
        
        // Create fixed size array
        ArrayResize(entries, size);

        
        // Initialize entries
        for(int i = 0; i < size; i++)
        {
            entries[i].key = "";
            entries[i].value = 0.0;
        }
        
        indexMap.Clear();
    }
    
    bool TryGetValue(string key, double &outValue)
    {
        int index;
        if(indexMap.TryGetValue(key, index))
        {
            outValue = entries[index].value;
            return true;
        }
        return false;
    }
    
    void SetValue(string key, double value)
    {
        int index;
        if(indexMap.TryGetValue(key, index))
        {
            // Update existing entry
            entries[index].value = value;
        }
        else
        {
            // If current slot has an existing key, remove it from the map
            if(entries[nextIndex].key != "")
            {
                indexMap.Remove(entries[nextIndex].key);
            }
            
            // Insert new entry
            entries[nextIndex].key = key;
            entries[nextIndex].value = value;
            indexMap.TrySetValue(key, nextIndex);
            
            // Move to next position
            nextIndex = (nextIndex + 1) % maxSize;
        }
    }
    
    void ClearCache()
    {
        // Reset all entries
        for(int i = 0; i < maxSize; i++)
        {
            entries[i].key = "";
            entries[i].value = 0.0;
        }
        
        indexMap.Clear();
        nextIndex = 0;
    }
    
    ~CircularBufferCache()
    {
        ZeroMemory(entries);
    }
};



#endif // _NN_TRADE_TOOLS_MQH_