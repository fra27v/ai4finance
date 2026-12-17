//+------------------------------------------------------------------+
//|                                                    tracer_v2.mqh |
//+------------------------------------------------------------------+
#ifndef _NN_TRACER_MQH_
#define _NN_TRACER_MQH_
//+------------------------------------------------------------------+
//| Reminder of timeframe values                                     |
//+------------------------------------------------------------------+
/*
    M1    1
    M5    5
    M15  15
    M30  30
    H1    16385
    H4    16388
    D1    16408
    W1   32769
    MN1  49153
*/
//+------------------------------------------------------------------+
#include <Logger.mqh>
#include <utilities.mqh>
#include <Generic\HashMap.mqh>

typedef int (*HandlerFunction)(ENUM_TIMEFRAMES);

class Tracer
  {
private:
   //attributes
   Logger* logger;
   ENUM_TIMEFRAMES periods[];
   int shifts[];
   CHashMap<string, int>  handlers;
   
   //functions
   bool checkHeaderRecord(string key);
   
public:
   Tracer(string filename,ENUM_TIMEFRAMES& periodsArray[],int& shiftsArray[]);
   Tracer();
   ~Tracer();
   void getRoundSelectionFormattedIndicatorsPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift);
   void getSelectionIndicatorHeaderPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift);
   void logRoundPeriods(string initialString="");
   void logHeaderPeriods(string intialString="ticket");
   void appendToLastRow(string toAppend);
   void prependToLastRow(string toPrepend);
   void splitFile(string prefix,int size);
   
   //indicators call
   int getHandler(string key, HandlerFunction handlerRetrieval, int period);
   double get10MA(ENUM_TIMEFRAMES period, int shift);
   double get14MA(ENUM_TIMEFRAMES period, int shift);
   double getiSAR(ENUM_TIMEFRAMES period, int shift);
   double getPercSar(ENUM_TIMEFRAMES period, int shift);
   double getPercSarHigh(ENUM_TIMEFRAMES period, int shift);
   double getPercSarLow(ENUM_TIMEFRAMES period, int shift);
   double getiRSI(ENUM_TIMEFRAMES period, int shift);
   double getiDeMarker(ENUM_TIMEFRAMES period, int shift);
   double getiMFI(ENUM_TIMEFRAMES period, int shift);
   double getiCCI(ENUM_TIMEFRAMES period, int shift);
   double getiStochA(ENUM_TIMEFRAMES period, int shift);
   double getiStochB(ENUM_TIMEFRAMES period, int shift);
   double getiBears(ENUM_TIMEFRAMES period, int shift);
   double getiBulls(ENUM_TIMEFRAMES period, int shift);
   double getiRVI(ENUM_TIMEFRAMES period, int shift);
   double getiMACDMain(ENUM_TIMEFRAMES period, int shift);
   double getiMACDSig(ENUM_TIMEFRAMES period, int shift);
   double getiWPR(ENUM_TIMEFRAMES period, int shift);
   double getiAdx(ENUM_TIMEFRAMES period, int shift);
   double getiAdxDiPlus(ENUM_TIMEFRAMES period, int shift);
   double getiAdxDiMinus(ENUM_TIMEFRAMES period, int shift);
   double getMomentum(ENUM_TIMEFRAMES period, int shift);
   double getHurstExponent(ENUM_TIMEFRAMES period, int shift);
   double getNormTime(ENUM_TIMEFRAMES period, int shift);
   double getClose(ENUM_TIMEFRAMES period, int shift);
   double getOpen(ENUM_TIMEFRAMES period, int shift);
   double getHigh(ENUM_TIMEFRAMES period, int shift);
   double getLow(ENUM_TIMEFRAMES period, int shift);
   double getiATR(ENUM_TIMEFRAMES period, int shift);
  };


  //+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Tracer::Tracer(string filename,ENUM_TIMEFRAMES& periodsArray[],int& shiftsArray[])
  {
   Print("create new tracer object");
   logger=new Logger(filename);
   ArrayCopy(periods,periodsArray);
   ArrayCopy(shifts,shiftsArray);
  }
Tracer::Tracer()//to use ONLY if no trace in file is needed
  {
   
  }
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Tracer::~Tracer()
  {
   if(CheckPointer(logger)!=POINTER_INVALID)
   {
      delete(logger);
   }
  }
//+------------------------------------------------------------------+

/*************************************************************************/
/*                         LOGS                                          */
/*************************************************************************/
int Tracer::getHandler(string key, HandlerFunction handlerRetrieval, int period){
   int handler;
   if(!handlers.TryGetValue(key,handler))
   {
      handler=handlerRetrieval(period);
      handlers.TrySetValue(key,handler);
   }
   return handler;
}
void Tracer::splitFile(string prefix,int size)
{
   logger.divideFile(prefix,size);
}


void Tracer::appendToLastRow(string toAppend)
{
   logger.appendToLastRow(toAppend);
}
void Tracer::prependToLastRow(string toPrepend)
{
   logger.prependToLastRow(toPrepend);
}

void Tracer::logHeaderPeriods(string intialString="ticket")
{
   string vlog[];
   ArrayResize(vlog,2);
   vlog[0]=intialString;
   vlog[1]="NormTime_0-0";
   for(int i=0;i<ArraySize(periods);i++)
   {
      for(int j=0;j<ArraySize(shifts);j++)
      {
         getSelectionIndicatorHeaderPeriod(vlog,periods[i],shifts[j]);
      }
   }
   logger.logCsvArray(vlog);
}

void Tracer::logRoundPeriods(string initialString="")
{
   string vlog[];
   ArrayResize(vlog,2);
   vlog[0]=initialString;
   vlog[1]=(string)getNormTimeCalc();
   for(int i=0;i<ArraySize(periods);i++)
   {
      for(int j=0;j<ArraySize(shifts);j++)
      {
         getRoundSelectionFormattedIndicatorsPeriod(vlog,periods[i],shifts[j]);
      }
   }
   logger.logCsvArray(vlog);
}

void Tracer::getSelectionIndicatorHeaderPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift)
{
   array_push(arrayString,"Close_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"Open_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"High_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"Low_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"10MA_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"14MA_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iSAR_"+(string)period+"-"+(string)shift);
   

   //array_push(arrayString,"PercBClose_"+period+"-"+shift);
   //array_push(arrayString,"PercBHigh_"+period+"-"+shift);
   //array_push(arrayString,"PercBLow_"+period+"-"+shift);
   array_push(arrayString,"PercSar_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"PercSarHigh_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"PercSarLow_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iRSI_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iDeMarker_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iMFI_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iCCI_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iStochA_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iStochB_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iBears_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iBulls_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iRVI_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iMACDMain_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iMACDSig_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iWPR_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iAdx_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iAdxDiPlus_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iAdxDiMinus_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"Momentum_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"HurstExponent_"+(string)period+"-"+(string)shift);
   array_push(arrayString,"iATR_"+(string)period+"-"+(string)shift);
}

void Tracer::getRoundSelectionFormattedIndicatorsPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift)
{

   array_push(arrayString,(string)getClose(period,shift));
   array_push(arrayString,(string)getOpen(period,shift));
   array_push(arrayString,(string)getHigh(period,shift));
   array_push(arrayString,(string)getLow(period,shift));
   array_push(arrayString,(string)get10MA(period,shift));
   array_push(arrayString,(string)get14MA(period,shift));
   array_push(arrayString,(string)getiSAR(period,shift)); 
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_CLOSE, 0,shift),1));  
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_HIGH, 0,shift),1));  
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_LOW, 0,shift),1));  
   array_push(arrayString,(string)getPercSar(period,shift));  
   array_push(arrayString,(string)getPercSarHigh(period,shift));
   array_push(arrayString,(string)getPercSarLow(period,shift));
   array_push(arrayString,(string)getiRSI(period,shift));
   array_push(arrayString,(string)getiDeMarker(period,shift));
   array_push(arrayString,(string)getiMFI(period,shift));
   array_push(arrayString,(string)getiCCI(period,shift));
   array_push(arrayString,(string)getiStochA(period,shift));
   array_push(arrayString,(string)getiStochB(period,shift));
   array_push(arrayString,(string)getiBears(period,shift));
   array_push(arrayString,(string)getiBulls(period,shift));  
   array_push(arrayString,(string)getiRVI(period,shift));
   array_push(arrayString,(string)getiMACDMain(period,shift));
   array_push(arrayString,(string)getiMACDSig(period,shift));
   array_push(arrayString,(string)getiWPR(period,shift));
   array_push(arrayString,(string)getiAdx(period,shift));
   array_push(arrayString,(string)getiAdxDiPlus(period,shift));
   array_push(arrayString,(string)getiAdxDiMinus(period,shift));
   array_push(arrayString,(string)getMomentum(period,shift));
   array_push(arrayString,(string)getHurstExponent(period,shift));
   array_push(arrayString,(string)getiATR(period,shift));
}



double formatLog(double value)
{
   double multiplier=1;
   if(value<0)
   {
      multiplier=-1;
   }
   return(multiplier*MathLog(1+MathLog(1+multiplier*value)));
}

double formatDiffPrice(double value, int shift)
{
   if(iClose(NULL,PERIOD_CURRENT,shift)==0){ return(0); }
   return( (value-iClose(NULL,PERIOD_CURRENT,shift))/iClose(NULL,PERIOD_CURRENT,shift) );
}

double formatToPrice(double value, int shift)
{
   if(iClose(NULL,PERIOD_CURRENT,shift)==0){ return(0); }
   return(value/iClose(NULL,PERIOD_CURRENT,shift));
}


double formatDiffRef(double value, double ref)
{
   if(ref==0){ return(0); }
   return( (value-ref)/ref );
}


double getNormTimeCalc()
{
   datetime tm=TimeCurrent();
   MqlDateTime now;
   TimeToStruct(tm,now);
   return( roundMultiple((now.hour*60+now.min)*1.0/1440*1.0,0.05,2) );
}

double sigmoid(double value){
   return 1/(1+MathExp(-1*value));
}

double sigmoid01(double value){
   return sigmoid( (value-0.5)*2 );
}

int indicatorsPrecision=2;
int maxPeriods=13;

double levelOnLastPeriod(double value,ENUM_TIMEFRAMES period){
   double top=iHigh(NULL,period,iHighest(NULL,period,MODE_HIGH,maxPeriods+1,0));  //start from now: last known value 
   double bottom=iLow(NULL,period,iLowest(NULL,period,MODE_LOW,maxPeriods+1,0));  //start from now: last known value 
   if(top==bottom)
   {
      return -1;
   }
   return NormalizeDouble( (value-bottom)/(top-bottom),indicatorsPrecision );
}


int getCloseHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getCloseNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return levelOnLastPeriod(iClose(NULL,period,shift),period);
}
double Tracer::getClose(ENUM_TIMEFRAMES period, int shift){ 
   return getCloseNN(0,shift,period);
}

int getOpenHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getOpenNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return levelOnLastPeriod(iOpen(NULL,period,shift),period);
}
double Tracer::getOpen(ENUM_TIMEFRAMES period, int shift){ 
   return getOpenNN(0,shift,period);
}

int getHighHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getHighNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return levelOnLastPeriod(iHigh(NULL,period,shift),period);
}
double Tracer::getHigh(ENUM_TIMEFRAMES period, int shift){ 
   return getHighNN(0,shift,period);
}
int getLowHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getLowNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return levelOnLastPeriod(iLow(NULL,period,shift),period);
}
double Tracer::getLow(ENUM_TIMEFRAMES period, int shift){ 
   return getLowNN(0,shift,period);
}
int get10MAHandler(ENUM_TIMEFRAMES period){
   return iMA(NULL, period, 10, 0, MODE_EMA, PRICE_CLOSE);
}
double get10MANN(int handler, int shift,ENUM_TIMEFRAMES period){
   if(iClose(NULL,period,shift)==0){ return(0); }
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble( sigmoid01( (ref-iClose(NULL,period,shift))/iClose(NULL,period,shift)*100 ),indicatorsPrecision); 
}
double Tracer::get10MA(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   string key="iMA_"+(string)period;
   int handler=getHandler(key, get10MAHandler, period);
   return get10MANN(handler, shift,period); 
}
int get14MAHandler(ENUM_TIMEFRAMES period){
   return iMA(NULL, period, 14, 0, MODE_EMA, PRICE_CLOSE);
}
double get14MANN(int handler, int shift,ENUM_TIMEFRAMES period){
   if(iClose(NULL,period,shift)==0){ return(0); }
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble( sigmoid01( (ref-iClose(NULL,period,shift))/iClose(NULL,period,shift)*100 ),indicatorsPrecision); 
}
double Tracer::get14MA(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   string key="iMA_"+(string)period;
   int handler=getHandler(key, get14MAHandler, period);
   return get14MANN(handler, shift,period); 
}
int getiSARHandler(ENUM_TIMEFRAMES period){
   return iSAR(NULL,period,0.02,0.2);
}
double getiSARNN(int handler, int shift,ENUM_TIMEFRAMES period){
   if(iClose(NULL,period,shift)==0){ return(0); }
   double buffer[];
   Utilities::iGetArray(handler,0,0,15,buffer);
   double ref=buffer[shift];   
   return NormalizeDouble( sigmoid01( formatLog((ref-iClose(NULL,period,shift))/iClose(NULL,period,shift)*100) ),indicatorsPrecision); 
}
double Tracer::getiSAR(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   string key="iSAR_"+(string)period;
   int handler=getHandler(key, getiSARHandler, period);
   return getiSARNN(handler, shift,period); 
}
//double getPercBClose(int period, int shift){ return NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_CLOSE, 0,shift),1); }
//double getPercBHigh(int period, int shift){ return NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_HIGH, 0,shift),1); }
//double getPercBLow(int period, int shift){ return NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_LOW, 0,shift),1); }
int getPercSarHandler(ENUM_TIMEFRAMES period){
   return iCustom(NULL,period,"SARLevel",0,15,period,PRICE_CLOSE);
}
double getPercSarNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision); 
}
double Tracer::getPercSar(ENUM_TIMEFRAMES period, int shift){ 
   string key="PercSar_"+(string)period;
   int handler=getHandler(key, getPercSarHandler, period);
   return getPercSarNN(handler,shift,period);
}
int getPercSarHighHandler(ENUM_TIMEFRAMES period){
   return iCustom(NULL,period,"SARLevel",0,15,period,PRICE_HIGH);
}
double getPercSarHighNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision); 
}
double Tracer::getPercSarHigh(ENUM_TIMEFRAMES period, int shift){ 
   string key="PercSarHigh_"+(string)period;
   int handler=getHandler(key, getPercSarHighHandler, period);
   return getPercSarHighNN(handler,shift,period);
}
int getPercSarLowHandler(ENUM_TIMEFRAMES period){
   return iCustom(NULL,period,"SARLevel",0,15,period,PRICE_LOW);
}
double getPercSarLowNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision);
}
double Tracer::getPercSarLow(ENUM_TIMEFRAMES period, int shift){
   string key="PercSarLow_"+(string)period;
   int handler=getHandler(key, getPercSarLowHandler, period);
   return getPercSarLowNN(handler,shift,period);
}
int getiRSIHandler(ENUM_TIMEFRAMES period){
   return iRSI(NULL,period,14,PRICE_CLOSE);
}
double getiRSINN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
double Tracer::getiRSI(ENUM_TIMEFRAMES period, int shift){ 
   string key="iRSI_"+(string)period;
   int handler=getHandler(key, getiRSIHandler, period);
   return getiRSINN(handler,shift,period);
}
int getiDeMarkerHandler(ENUM_TIMEFRAMES period){
   return iDeMarker(NULL,period,13);
}
double getiDeMarkerNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref,indicatorsPrecision); 
}
double Tracer::getiDeMarker(ENUM_TIMEFRAMES period, int shift){ 
   string key="iDeMarker_"+(string)period;
   int handler=getHandler(key, getiDeMarkerHandler, period);
   return getiDeMarkerNN(handler,shift,period);
}
int getiMFIHandler(ENUM_TIMEFRAMES period){
   return iMFI(NULL,period,14,VOLUME_TICK);
}
double getiMFINN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
double Tracer::getiMFI(ENUM_TIMEFRAMES period, int shift){ 
   string key="iMFI_"+(string)period;
   int handler=getHandler(key, getiMFIHandler, period);
   return getiMFINN(handler,shift,period);
}
int getiCCIHandler(ENUM_TIMEFRAMES period){
   return iCCI(NULL,period,12,PRICE_TYPICAL);
}
double getiCCINN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble( sigmoid(ref/100),indicatorsPrecision);
}
double Tracer::getiCCI(ENUM_TIMEFRAMES period, int shift){ 
   string key="iCCI_"+(string)period;
   int handler=getHandler(key, getiCCIHandler, period);
   return getiCCINN(handler, shift, period);
}
int getiStochAHandler(ENUM_TIMEFRAMES period){
   return iStochastic(NULL,period,5,3,3,MODE_SMA,STO_LOWHIGH);
}
double getiStochANN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
double Tracer::getiStochA(ENUM_TIMEFRAMES period, int shift){ 
   string key="iStochA_"+(string)period;
   int handler=getHandler(key, getiStochAHandler, period);
   return getiStochANN(handler, shift,period); 
}
int getiStochBHandler(ENUM_TIMEFRAMES period){
   return iStochastic(NULL,period,5,3,3,MODE_SMA,STO_LOWHIGH);
}
double getiStochBNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,SIGNAL_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
double Tracer::getiStochB(ENUM_TIMEFRAMES period, int shift){ 
   string key="iStochB_"+(string)period;
   int handler=getHandler(key, getiStochBHandler, period);
   return getiStochBNN(handler, shift,period);
}
int getiBearsHandler(ENUM_TIMEFRAMES period){
   return iBearsPower(NULL,period,13); 
}
double getiBearsNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*10000)),indicatorsPrecision);
}
double Tracer::getiBears(ENUM_TIMEFRAMES period, int shift){ 
   string key="iBears_"+(string)period;
   int handler=getHandler(key, getiBearsHandler, period);
   return getiBearsNN(handler, shift,period);
}
int getiBullsHandler(ENUM_TIMEFRAMES period){
   return iBullsPower(NULL,period,13);
}
double getiBullsNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*10000)),indicatorsPrecision);
}
double Tracer::getiBulls(ENUM_TIMEFRAMES period, int shift){ 
   string key="iBulls_"+(string)period;
   int handler=getHandler(key, getiBullsHandler, period);
   return getiBullsNN(handler, shift,period);
}
int getiRVIHandler(ENUM_TIMEFRAMES period){
   return iRVI(NULL,period,10);
}
double getiRVINN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble( (ref+1)/2, indicatorsPrecision);
}
double Tracer::getiRVI(ENUM_TIMEFRAMES period, int shift){ 
   string key="iRVI_"+(string)period;
   int handler=getHandler(key, getiRVIHandler, period);
   return getiRVINN(handler, shift,period);
}
int getiMACDHandler(ENUM_TIMEFRAMES period){
   return iMACD(NULL,period,12,26,9,PRICE_CLOSE);
}
int getiMACDMainHandler(ENUM_TIMEFRAMES period){
   return getiMACDHandler(period);
}
double getiMACDMainNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision);
}
double Tracer::getiMACDMain(ENUM_TIMEFRAMES period, int shift){ 
   string key="iMACD_"+(string)period;
   int handler=getHandler(key, getiMACDHandler, period);
   return getiMACDMainNN(handler, shift,period);
}
int getiMACDSigHandler(ENUM_TIMEFRAMES period){
   return getiMACDHandler(period);
}
double getiMACDSigNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,SIGNAL_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision); 
}
double Tracer::getiMACDSig(ENUM_TIMEFRAMES period, int shift){ 
   string key="iMACD_"+(string)period;
   int handler=getHandler(key, getiMACDHandler, period);
   return getiMACDSigNN(handler, shift,period);
}
int getiWPRHandler(ENUM_TIMEFRAMES period){
   return iWPR(NULL,period,14);
}
double getiWPRNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,15,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(-1*ref/100,indicatorsPrecision); 
}
double Tracer::getiWPR(ENUM_TIMEFRAMES period, int shift){ 
   string key="iWPR_"+(string)period;
   int handler=getHandler(key, getiWPRHandler, period);
   return getiWPRNN(handler, shift,period);
}
int getiAdxHandler(ENUM_TIMEFRAMES period){
   return iADX(NULL,period,14);
}
double getiAdxNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);   
}
double Tracer::getiAdx(ENUM_TIMEFRAMES period, int shift){ 
   string key="iAdx_"+(string)period;
   int handler=getHandler(key, getiAdxHandler, period);
   return getiAdxNN(handler, shift,period);
}
int getiAdxDiPlusHandler(ENUM_TIMEFRAMES period){
   return getiAdxHandler(period);
}
double getiAdxDiPlusNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,PLUSDI_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);   
}
double Tracer::getiAdxDiPlus(ENUM_TIMEFRAMES period, int shift){ 
   string key="iAdx_"+(string)period;
   int handler=getHandler(key, getiAdxHandler, period);
   return getiAdxDiPlusNN(handler, shift,period);
}
int getiAdxDiMinusHandler(ENUM_TIMEFRAMES period){
   return getiAdxHandler(period);
}
double getiAdxDiMinusNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MINUSDI_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);   
}
double Tracer::getiAdxDiMinus(ENUM_TIMEFRAMES period, int shift){
   string key="iAdx_"+(string)period;
   int handler=getHandler(key, getiAdxHandler, period);
   return getiAdxDiMinusNN(handler, shift,period);
}
int getMomentumHandler(ENUM_TIMEFRAMES period){
   return iMomentum(NULL,period,14,PRICE_CLOSE);
}
double getMomentumNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid((ref-100)/10),indicatorsPrecision); 
}
double Tracer::getMomentum(ENUM_TIMEFRAMES period, int shift){ 
   string key="Momentum_"+(string)period;
   int handler=getHandler(key, getMomentumHandler, period);
   return getMomentumNN(handler, shift,period);
}
int getHurstExponentHandler(ENUM_TIMEFRAMES period){
   return iCustom(NULL,period,"HurstExponent",20,PRICE_CLOSE);
}
double getHurstExponentNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref,indicatorsPrecision); 
}
double Tracer::getHurstExponent(ENUM_TIMEFRAMES period, int shift){ 
   string key="HurstExponent_"+(string)period;
   int handler=getHandler(key, getHurstExponentHandler, period);
   return getHurstExponentNN(handler,shift);
}
int getiATRHandler(ENUM_TIMEFRAMES period)
{
   return iATR(NULL, period, 14);
}
double getiATRNN(int handler, int shift, ENUM_TIMEFRAMES period = 0)
{
   double buffer[];
   Utilities::iGetArray(handler, 0, 0, shift + 201, buffer); // 200+ bars for smoothing
   double atrVal = buffer[shift];
   if (atrVal <= 0) return 0.5;

   // Calculate long-term average (e.g. 200 periods)
   int len = MathMin(200, ArraySize(buffer));
   double sum = 0.0;
   for (int i = 0; i < len; i++) sum += buffer[i];
   double meanATR = sum / len;

   double ratio = (atrVal / meanATR) - 1.0;
   double normalized = sigmoid(ratio * 2.0); // scale factor for contrast
   return NormalizeDouble(normalized, indicatorsPrecision);
}
double Tracer::getiATR(ENUM_TIMEFRAMES period, int shift)
{
   string key = "iATR_" + (string)period;
   int handler = getHandler(key, getiATRHandler, period);
   return getiATRNN(handler, shift, period);
}
double getNormTimeHandler(ENUM_TIMEFRAMES period){ return 0; }
double getNormTimeNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ return getNormTimeCalc(); }
double Tracer::getNormTime(ENUM_TIMEFRAMES period, int shift){ return getNormTimeCalc(); }


#endif // _NN_TRACER_MQH_