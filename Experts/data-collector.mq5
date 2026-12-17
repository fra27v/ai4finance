//+------------------------------------------------------------------+
//|                                               data-collector.mq5 |
//|                                                               fv |
//|                                             https://www.mql5.com |
//+------------------------------------------------------------------+
#property copyright "fv"
#property link      "https://www.mql5.com"
#property version   "1.00"

//--- include
#include <tracer_v1.mqh>
#include <Zmq/Zmq.mqh>
//#include <Logger.mqh>
//--- input parameters

input double Lot=0.1;

int EA_Magic=10000;


// To be used for Stop Loss & Take Profit values
int STP=150, TKP=150;
int maxSpread=15;


Tracer* tracer;

bool waited=false;

ulong lastTicketDeal=-2;
bool lastDealChecked=true;

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
  {
//---
   ENUM_TIMEFRAMES periods[] = {PERIOD_M5, PERIOD_M15,PERIOD_M30,PERIOD_H1,PERIOD_H4,PERIOD_D1,PERIOD_W1};
   int shifts[] = {0,1,2,3,5,8,13};
 
   tracer=new Tracer("nn-data.csv",periods,shifts);
   
   //tracer.logHeaderPeriods("Res,timestamp");
   tracer.logHeaderPeriods("Res");
   
//---
   return(INIT_SUCCEEDED);
  }
//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
  {
//---
   delete(tracer);
  }
void OnTesterDeinit()
  {
//---
   delete(tracer);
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
     
//--- Define some MQL5 Structures we will use for our trade


   //MqlRates mrate[];         // To be used to store the prices, volumes and spread of each bar

   //int Mybars=Bars(_Symbol,_Period);
   
   // the rates arrays
   //ArraySetAsSeries(mrate,true);
   

	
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

   int spread=SymbolInfoInteger(Symbol(),SYMBOL_SPREAD);
   if(spread>maxSpread)
   {
      return;
   }
   
    if(!lastDealChecked)
    {
      lastDealChecked=true;
      HistorySelect(0,TimeCurrent()); 
      double lastResult=HistoryDealGetDouble(lastTicketDeal+1,DEAL_PROFIT);
      //Print("GOT CLOSED: "+lastTicketDeal+" with PROFIT: "+lastResult);
      int nnResult=lastResult>0?1:0;
      tracer.prependToLastRow(nnResult+"");
      lastTicketDeal=-2;
    }

   if(goAhead())
   {
      MqlTick Latest_Price; // Structure to get the latest prices      
      SymbolInfoTick(Symbol() ,Latest_Price); // Assign current prices to structure 
      orderBuy(Latest_Price);
   }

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
   if(mresult.retcode==TRADE_RETCODE_DONE)
   {
      datetime tm=TimeCurrent();
      lastTicketDeal=mresult.deal;
      lastDealChecked=false;
      //tracer.logRoundPeriods(","+tm);
      tracer.logRoundPeriods("");
   }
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
   if(mresult.retcode==TRADE_RETCODE_DONE)
   {
      datetime tm=TimeCurrent();
      lastTicketDeal=mresult.deal;
      lastDealChecked=false;
      //tracer.logRoundPeriods(","+tm);
      tracer.logRoundPeriods("");
   }
}


bool goAhead(){
   return(checkConditions());//to comment if we want to wait
   if(waited){
      if(checkConditions())
      {
         waited=false;
         return(true);
      }
      return(false);
   }
   if(checkConditions()){
      int waitMinutes=60*32;
      int waitSeconds=60*waitMinutes;
      int wait=waitSeconds*1000;
      Sleep(wait);
      waited=true;
      return(false);
   }
   return false;
}

bool checkConditions(){
   return true;
}