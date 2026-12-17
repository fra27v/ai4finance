//+------------------------------------------------------------------+
//|                                                    utilities.mqh |
//|                                                               fv |
//|                                             https://www.mql5.com |
//+------------------------------------------------------------------+
#property copyright "fv"
#property link      "https://www.mql5.com"
//+------------------------------------------------------------------+
//| defines                                                          |
//+------------------------------------------------------------------+
// #define MacrosHello   "Hello, world!"
// #define MacrosYear    2010
//+------------------------------------------------------------------+
//|includes                                                          |
//+------------------------------------------------------------------+
#include <utilities.mqh>


//+------------------------------------------------------------------+
class Patterns
{
   private:
      int sarHandler;

   public:
      Patterns();
      ~Patterns();
      bool reboundVal(double refValue,ENUM_TIMEFRAMES patternTimeframe,int toleranceLow, int toleranceHigh,int nearSupportPeriod,int maxValPeriod,int minAway,int maxAway);
      bool supportRebound(ENUM_TIMEFRAMES supportTimeframe,ENUM_TIMEFRAMES patternTimeframe,int toleranceLow, int toleranceHigh,int nearSupportPeriod,int maxValPeriod,int minAway,int maxAway);
      int getSARHandler(ENUM_TIMEFRAMES SARTimeframe);

};
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Patterns::Patterns()
{
   sarHandler=-1;
}
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Patterns::~Patterns()
{
}
//+------------------------------------------------------------------+

//get a SAR indicator Handler with default parameters to be used in the SAR related patterns
int Patterns::getSARHandler(ENUM_TIMEFRAMES SARTimeframe){
   return iCustom(NULL,0,"SAR",
                     0,//shift
                     15,//samples number
                     SARTimeframe
                     );
}

bool Patterns::supportRebound(
                  ENUM_TIMEFRAMES supportTimeframe, //timeframe of the support indicator
                  ENUM_TIMEFRAMES patternTimeframe, //timeframe of the rebound pattern
                  int toleranceLow,// Define a tolerance level for price proximity below the support level
                  int toleranceHigh,// Define a tolerance level for price proximity abovethe support level
                  int nearSupportPeriod, //Define the previous candles used to look for the support touch
                  int maxValPeriod, //Define the period to look for a max in, to define we're moving away
                  int minAway, //define the minimum value to move away from support 
                  int maxAway //define the maximum value from support to be still in a rebound
               )
{
   double supports[];
   int currentCandle=0;
   if(sarHandler==-1)
   {
      sarHandler=getSARHandler(supportTimeframe);
   }
   if(Utilities::iGetArray(sarHandler,1,currentCandle,currentCandle+1,supports)){
      // Retrieve the support level
      double supportLevel = supports[currentCandle];
      
      return reboundVal(supportLevel,patternTimeframe,toleranceLow,toleranceHigh,nearSupportPeriod,maxValPeriod,minAway,maxAway);


   }
   return false;
}

bool Patterns::reboundVal(
                  double refValue, //reference value for the rebound
                  ENUM_TIMEFRAMES patternTimeframe, //timeframe of the rebound pattern
                  int toleranceLow,// Define a tolerance level for price proximity below the support level
                  int toleranceHigh,// Define a tolerance level for price proximity abovethe support level
                  int nearSupportPeriod, //Define the previous candles used to look for the support touch
                  int maxValPeriod, //Define the period to look for a max in, to define we're moving away
                  int minAway, //define the minimum value to move away from support 
                  int maxAway //define the maximum value from support to be still in a rebound
               )
{

   // Check if the current close is moving away upwards from the support level
   double currentClose = iClose(Symbol(), patternTimeframe, 0);
   double lowlevelRebound=refValue+minAway*_Point;
   double highLevelRebound=refValue+maxAway*_Point;
   bool isAway = (lowlevelRebound<currentClose && currentClose<highLevelRebound);

   if(isAway)
   {
      // Get the current and minimum price levels over the last candles      
      int minCandle=iLowest(Symbol(), patternTimeframe, MODE_LOW, nearSupportPeriod, 0);
      double minClose = iLow(Symbol(), patternTimeframe, minCandle);
      
      // Check if the minimum close was near the support level
      double closeLowLimit=refValue - toleranceLow*_Point;
      double closeHighLimit=refValue + toleranceHigh*_Point;
      bool wasNearSupport = ( closeLowLimit <= minClose && minClose <= closeHighLimit);
      //Print("Getting close: "+wasNearSupport+" - checking: "+closeLowLimit+"<"+minClose+"<"+closeHighLimit);
      return wasNearSupport;
      
      //additional checks on the MAX value
      /*if (wasNearSupport)
      {
         //Print("Got close: "+wasNearSupport+" - checking: "+closeLowLimit+"<"+minClose+"<"+closeHighLimit);
         //Print("minCandle: "+minCandle+" - minClose: "+minClose+" - patternTimeframe: "+patternTimeframe);
         // Get the maximum close price over the previous candles
         int candlesMaxSearch=minCandle<maxValPeriod?minCandle:maxValPeriod;
         double maxClose = iHigh(Symbol(), patternTimeframe, iHighest(Symbol(), patternTimeframe, MODE_HIGH, candlesMaxSearch, 1));
         if(currentClose>maxClose)
         {
            Print("ISSUE!!!! "+currentClose+">"+maxClose);
         }
         
   
         datetime tm=TimeCurrent();
         MqlDateTime now;
         TimeToStruct(tm,now);
      
         int hourNow=now.hour;
         if(17<=hourNow && hourNow<=18)
         {
            Print(hourNow);
            Print("Rebounding on "+minClose+ ": "+isRebounding+" - checking: "+lowlevelRebound+"<"+currentClose+"<"+highLevelRebound);
         }
         return isRebounding;
      }
      */
   }

   return false;
}