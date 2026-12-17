//+------------------------------------------------------------------+
//|                                               data-collector.mq5 |
//|                                                               fv |
//|                                             https://www.mql5.com |
//+------------------------------------------------------------------+
#property copyright "fv"
#property link      "https://www.mql5.com"
#property version   "1.00"

//--- include
input int STP=500, TKP=500;

double Lot=0.1;

int EA_Magic=10000;


// To be used for Stop Loss & Take Profit values

int maxSpread=0;

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
  {
//---
   
//---
   return(INIT_SUCCEEDED);
  }
//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
//---

  }
void OnTesterDeinit()
  {
//---

  }
//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick()
  {
  
  
//---
   // Do we have enough bars to work with
   if(Bars(_Symbol,_Period)<60) // if total bars is less than 60 bars
     {
      Alert("We have less than 60 bars, EA will now exit!!");
      return;
     }
     

	
//--- Do we have positions opened already?
    bool isPositionOpen=false;
   //--- number of current pending orders
   int total=PositionsTotal();
   ulong ticket=0;
   double openPrice=0;
   for (int i=0; i<total; i++) 
   {     
      ticket=PositionGetTicket(i);
      if(PositionSelectByTicket(ticket))
      {
         int magic=PositionGetInteger(POSITION_MAGIC);
         if(magic==EA_Magic)
         {
            openPrice=PositionGetDouble(POSITION_PRICE_OPEN);
            isPositionOpen=true;
            break;
         }  
      }
   }
    
    //exit if we've already a position open
    if(isPositionOpen)
    {
      return;
    }

   

   MqlTick Latest_Price; // Structure to get the latest prices      
   SymbolInfoTick(Symbol() ,Latest_Price); // Assign current prices to structure 
   orderBuy(Latest_Price);

}
//+------------------------------------------------------------------+

void orderBuy(MqlTick& latest_price){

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
   mrequest.volume = Lot;                                            // number of lots to trade
   mrequest.magic = EA_Magic;                                        // Order Magic Number
   mrequest.type = ORDER_TYPE_BUY;                                     // Buy Order
   mrequest.type_filling = ORDER_FILLING_IOC;
   mrequest.deviation=100;                                            // Deviation from current price
   //--- send order
   //Print("BUY: Price: ",latest_price.ask," - tp=",tp," - sl=",sl);
   OrderSend(mrequest,mresult);
   Print(__FUNCTION__,": ",mresult.comment," reply code ",mresult.retcode);

}


void orderSell(MqlTick& latest_price){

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
   mrequest.volume = Lot;                                            // number of lots to trade
   mrequest.magic = EA_Magic;                                        // Order Magic Number
   mrequest.type = ORDER_TYPE_SELL;                                     // Buy Order
   mrequest.type_filling = ORDER_FILLING_IOC;
   mrequest.deviation=100;                                            // Deviation from current price
   //--- send order
   OrderSend(mrequest,mresult);
   Print(__FUNCTION__,": ",mresult.comment," reply code ",mresult.retcode);

}
