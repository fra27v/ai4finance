//+------------------------------------------------------------------+
//|                                                     SARLevel.mq5 |
//|                                                               fv |
//|                                             https://www.mql5.com |
//+------------------------------------------------------------------+
#property copyright "fv"
#property link      "https://www.mql5.com"
#property version   "1.00"
#property indicator_separate_window
#property indicator_buffers 1
#property indicator_plots   1
//--- plot Level
#property indicator_label1  "Level"
#property indicator_type1   DRAW_LINE
#property indicator_color1  clrRed
#property indicator_style1  STYLE_SOLID
#property indicator_width1  1
//--- input parameters
input int      SARShift=0;
input int      SARSamples=15;
input ENUM_TIMEFRAMES    SARTimeframe=PERIOD_CURRENT;
input ENUM_APPLIED_PRICE appliedProce=PRICE_CLOSE;
//--- indicator buffers
double         LevelBuffer[];
//--- Handle of the Custom Moving Average.mq5 custom indicator
int SAR_handle;
//+------------------------------------------------------------------+
//| Custom indicator initialization function                         |
//+------------------------------------------------------------------+
int OnInit()
  {
//--- indicator buffers mapping
   SetIndexBuffer(0,LevelBuffer,INDICATOR_DATA);
   PlotIndexSetInteger(0,PLOT_DRAW_BEGIN,1);
   ResetLastError();
   SAR_handle=iCustom(NULL,0,"SAR",
                     SARShift,
                     SARSamples,
                     SARTimeframe
                     );
//---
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
//---
   int i,pos;
   double resistance[],support[];
   int start_pos,count=1;
   //---
   if(rates_total<=SARSamples || SARSamples<=0)
      return(0);
   //--- counting from 0 to rates_total
   ArraySetAsSeries(LevelBuffer,false);
   //--- initial zero
   if(prev_calculated<1)
     {
      for(i=0; i<SARSamples; i++)
        {
         LevelBuffer[i]=EMPTY_VALUE;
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
      start_pos=i;
      if(!iGetArray(SAR_handle,0,rates_total-i-1,1,resistance) ||
         !iGetArray(SAR_handle,1,rates_total-i-1,1,support))
        {
         LevelBuffer[i]=-1;
         return(prev_calculated+1);
        }
      double ref=close[i];
      if(appliedProce==PRICE_HIGH)
      {
         ref=high[i];
      }
      else if(appliedProce==PRICE_LOW)
      {
         ref=low[i];
      }
      else if(appliedProce==PRICE_OPEN)
      {
         ref=open[i];
      }
      else if(appliedProce==PRICE_MEDIAN)
      {
         ref=(high[i] + low[i])/2;
      }
      else if(appliedProce==PRICE_TYPICAL)
      {
         ref=(high[i] + low[i] + close[i])/3;
      }
      else if(appliedProce==PRICE_WEIGHTED)
      {
         ref=(high[i] + low[i] + close[i] + close[i])/4;
      }
      
           
      double res=resistance[0];
      double sup=support[0];
      if(res==0 || sup==0)
        {
         LevelBuffer[i]=-1;
         return(prev_calculated+1);
        }
      LevelBuffer[i]=(ref-sup)/(res-sup);
     }
//--- return value of prev_calculated for next call
   return(rates_total);
  }
//+------------------------------------------------------------------+


//+------------------------------------------------------------------+
//| Get value of buffers                                             |
//+------------------------------------------------------------------+
bool iGetArray(const int handle,const int buffer,const int start_pos,
               const int count,double &arr_buffer[])
  {
   bool result=true;
   if(!ArrayIsDynamic(arr_buffer))
     {
      PrintFormat("ERROR! EA: %s, FUNCTION: %s, this a no dynamic array!",__FILE__,__FUNCTION__);
      return(false);
     }
   ArrayFree(arr_buffer);
//--- reset error code
   ResetLastError();
//--- fill a part of the iBands array with values from the indicator buffer
   int copied=CopyBuffer(handle,buffer,start_pos,count,arr_buffer);
   if(copied!=count)
     {
      //--- if the copying fails, tell the error code
      PrintFormat("ERROR! EA: %s, FUNCTION: %s, amount to copy: %d, copied: %d, error code %d",
                  __FILE__,__FUNCTION__,count,copied,GetLastError());
      //--- quit with zero result - it means that the indicator is considered as not calculated
      return(false);
     }
   return(result);
  }
//+------------------------------------------------------------------+