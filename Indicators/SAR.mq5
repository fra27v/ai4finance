//+------------------------------------------------------------------+
//|                                                          SAR.mq5 |
//|                                                               fv |
//|                                             https://www.mql5.com |
//+------------------------------------------------------------------+
#property copyright "fv"
#property link      "https://www.mql5.com"
#property version   "1.00"
#property indicator_chart_window
#property indicator_buffers 2
#property indicator_plots   2
//--- plot Resistance
#property indicator_label1  "Resistance"
#property indicator_type1   DRAW_LINE
#property indicator_color1  clrRed
#property indicator_style1  STYLE_SOLID
#property indicator_width1  1
//--- plot Support
#property indicator_label2  "Support"
#property indicator_type2   DRAW_LINE
#property indicator_color2  clrGreen
#property indicator_style2  STYLE_SOLID
#property indicator_width2  1
//--- input parameters
input int      SARShift=0;
input int      SARSamples=15;
input ENUM_TIMEFRAMES    SARTimeframe=PERIOD_CURRENT;
//--- indicator buffers
double         ResistanceBuffer[];
double         SupportBuffer[];
//+------------------------------------------------------------------+
//| Custom indicator initialization function                         |
//+------------------------------------------------------------------+
int OnInit()
  {
//--- indicator buffers mapping
   SetIndexBuffer(0,ResistanceBuffer,INDICATOR_DATA);
   SetIndexBuffer(1,SupportBuffer,INDICATOR_DATA);
   
   PlotIndexSetInteger(0,PLOT_SHIFT,SARShift);
   PlotIndexSetInteger(1,PLOT_SHIFT,SARShift);
//---
   if(SARSamples<=0)
   {
      Print("Wrong input parameter SAR Samples=",SARSamples);
      return(INIT_FAILED);
   }
   return(INIT_SUCCEEDED);
  }
//+------------------------------------------------------------------+
//| Custom indicator iteration function                              |
//+------------------------------------------------------------------+
int OnCalculate(const int rates_total,
                const int prev_calculated,
                const datetime &time[],
                const double &open[],
                const double &high[],
                const double &low[],
                const double &close[],
                const long &tick_volume[],
                const long &volume[],
                const int &spread[])
  {
   int i,pos;
   //---
   if(rates_total<=SARSamples || SARSamples<=0)
      return(0);
   //--- counting from 0 to rates_total
   ArraySetAsSeries(ResistanceBuffer,false);
   ArraySetAsSeries(SupportBuffer,false);
   ArraySetAsSeries(close,false);
   //--- initial zero
   if(prev_calculated<1)
     {
      for(i=0; i<SARSamples; i++)
        {
         ResistanceBuffer[i]=EMPTY_VALUE;
         SupportBuffer[i]=EMPTY_VALUE;
        }
     }
   //--- starting calculation
   if(prev_calculated>1)
      pos=prev_calculated-1;
   else
      pos=0;
      
   //--- main cycle
   for(i=pos; i<rates_total && !IsStopped(); i++)
     {
     datetime barTime=iTime(NULL, 0, rates_total-i-1 );
     int barNum=iBarShift(NULL,SARTimeframe,barTime,false);

      //--- upper line
      int highestIndex=iHighest(NULL,SARTimeframe,MODE_HIGH,SARSamples,barNum+1);
      double highest;
      highest=iHigh(NULL,SARTimeframe,highestIndex);
      ResistanceBuffer[i]=highest;

      //--- lower SARSamples
      int lowestIndex=iLowest(NULL,SARTimeframe,MODE_LOW,SARSamples,barNum+1);
      double lowest;
      lowest=iLow(NULL,SARTimeframe,lowestIndex);
      SupportBuffer[i]=lowest;
      //---
     }
   //---- OnCalculate done. Return new prev_calculated.
   return(rates_total);
  }
//+------------------------------------------------------------------+
