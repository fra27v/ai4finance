//+------------------------------------------------------------------+
//|                                                       tracer.mqh |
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
//| DLL imports                                                      |
//+------------------------------------------------------------------+
// #import "user32.dll"
//   int      SendMessageA(int hWnd,int Msg,int wParam,int lParam);
// #import "my_expert.dll"
//   int      ExpertRecalculate(int wParam,int lParam);
// #import
//+------------------------------------------------------------------+
//| EX5 imports                                                      |
//+------------------------------------------------------------------+
// #import "stdlib.ex5"
//   string ErrorDescription(int error_code);
// #import
//+------------------------------------------------------------------+
#include <Logger.mqh>
#include <utilities.mqh>

class Tracer
  {
private:
                  Logger* logger;
                  ENUM_TIMEFRAMES periods[];
                  int shifts[];
                  int maxShift;
public:
                     Tracer(string filename,ENUM_TIMEFRAMES& periodsArray[],int& shiftsArray[]);
                    ~Tracer();
                    void getRoundSelectionFormattedIndicatorsPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift);
                    void getSelectionIndicatorHeaderPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift);
                    void logRoundPeriods(string initialString="");
                    void logHeaderPeriods(string intialString="ticket");
                    void appendToLastRow(string toAppend);
                    void prependToLastRow(string toPrepend);
                    void splitFile(string prefix,int size);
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
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Tracer::~Tracer()
  {
   delete(logger);
  }
//+------------------------------------------------------------------+

/*************************************************************************/
/*                         LOGS                                          */
/*************************************************************************/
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
   vlog[1]=getNormTime();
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
   array_push(arrayString,"Close_"+period+"-"+shift);
   array_push(arrayString,"Open_"+period+"-"+shift);
   array_push(arrayString,"High_"+period+"-"+shift);
   array_push(arrayString,"Low_"+period+"-"+shift);
   array_push(arrayString,"10MA_"+period+"-"+shift);
   array_push(arrayString,"14MA_"+period+"-"+shift);
   array_push(arrayString,"iSAR_"+period+"-"+shift);
   

   //array_push(arrayString,"PercBClose_"+period+"-"+shift);
   //array_push(arrayString,"PercBHigh_"+period+"-"+shift);
   //array_push(arrayString,"PercBLow_"+period+"-"+shift);
   array_push(arrayString,"PercSar_"+period+"-"+shift);
   array_push(arrayString,"PercSarHigh_"+period+"-"+shift);
   array_push(arrayString,"PercSarLow_"+period+"-"+shift);
   array_push(arrayString,"iRSI_"+period+"-"+shift);
   array_push(arrayString,"iDeMarker_"+period+"-"+shift);
   array_push(arrayString,"iMFI_"+period+"-"+shift);
   array_push(arrayString,"iCCI_"+period+"-"+shift);
   array_push(arrayString,"iStochA_"+period+"-"+shift);
   array_push(arrayString,"iStochB_"+period+"-"+shift);
   array_push(arrayString,"iBears_"+period+"-"+shift);
   array_push(arrayString,"iBulls_"+period+"-"+shift);
   array_push(arrayString,"iRVI_"+period+"-"+shift);
   array_push(arrayString,"iMACDMain_"+period+"-"+shift);
   array_push(arrayString,"iMACDSig_"+period+"-"+shift);
   array_push(arrayString,"iWPR_"+period+"-"+shift);
   array_push(arrayString,"iAdx_"+period+"-"+shift);
   array_push(arrayString,"iAdxDiPlus_"+period+"-"+shift);
   array_push(arrayString,"iAdxDiMinus_"+period+"-"+shift);
   array_push(arrayString,"Momentum_"+period+"-"+shift);
   array_push(arrayString,"HurstExponent_"+period+"-"+shift);
}

void Tracer::getRoundSelectionFormattedIndicatorsPeriod(string& arrayString[], ENUM_TIMEFRAMES period, int shift)
{

   array_push(arrayString,getClose(period,shift));
   array_push(arrayString,getOpen(period,shift));
   array_push(arrayString,getHigh(period,shift));
   array_push(arrayString,getLow(period,shift));
   array_push(arrayString,get10MA(period,shift));
   array_push(arrayString,get14MA(period,shift));
   array_push(arrayString,getiSAR(period,shift)); 
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_CLOSE, 0,shift),1));  
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_HIGH, 0,shift),1));  
   //array_push(arrayString,NormalizeDouble(iCustom(NULL,period,"PercentB", 20, 2, PRICE_LOW, 0,shift),1));  
   array_push(arrayString,getPercSar(period,shift));  
   array_push(arrayString,getPercSarHigh(period,shift));
   array_push(arrayString,getPercSarLow(period,shift));
   array_push(arrayString,getiRSI(period,shift));
   array_push(arrayString,getiDeMarker(period,shift));
   array_push(arrayString,getiMFI(period,shift));
   array_push(arrayString,getiCCI(period,shift));
   array_push(arrayString,getiStochA(period,shift));
   array_push(arrayString,getiStochB(period,shift));
   array_push(arrayString,getiBears(period,shift));
   array_push(arrayString,getiBulls(period,shift));  
   array_push(arrayString,getiRVI(period,shift));
   array_push(arrayString,getiMACDMain(period,shift));
   array_push(arrayString,getiMACDSig(period,shift));
   array_push(arrayString,getiWPR(period,shift));
   array_push(arrayString,getiAdx(period,shift));
   array_push(arrayString,getiAdxDiPlus(period,shift));
   array_push(arrayString,getiAdxDiMinus(period,shift));
   array_push(arrayString,getMomentum(period,shift));
   array_push(arrayString,getHurstExponent(period,shift));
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


double getNormTime()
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

double indicatorsPrecision=2;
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
   return getClose(period, shift);
}
double getClose(ENUM_TIMEFRAMES period, int shift){ 
   return levelOnLastPeriod(iClose(NULL,period,shift),period);
}

int getOpenHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getOpenNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return getOpen(period, shift);
}
double getOpen(ENUM_TIMEFRAMES period, int shift){ 
   return levelOnLastPeriod(iOpen(NULL,period,shift),period);
}

int getHighHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getHighNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return getHigh(period, shift);
}
double getHigh(ENUM_TIMEFRAMES period, int shift){ 
   return levelOnLastPeriod(iHigh(NULL,period,shift),period);
}
int getLowHandler(ENUM_TIMEFRAMES period){
   return(period);
}
double getLowNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   return getLow(period, shift);
}
double getLow(ENUM_TIMEFRAMES period, int shift){ 
   return levelOnLastPeriod(iLow(NULL,period,shift),period);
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
double get10MA(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   int handler=iMA(NULL, period, 10, 0, MODE_EMA, PRICE_CLOSE);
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
double get14MA(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   int handler=iMA(NULL, period, 14, 0, MODE_EMA, PRICE_CLOSE);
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
double getiSAR(ENUM_TIMEFRAMES period, int shift){ 
   if(iClose(NULL,period,shift)==0){ return(0); }
   int handler=iSAR(NULL,period,0.02,0.2);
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
double getPercSar(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iCustom(NULL,period,"SARLevel",0,15,period,PRICE_CLOSE);
   double buffer[];
   Utilities::iGetArray(handler,0,0,15,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision); 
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
double getPercSarHigh(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iCustom(NULL,period,"SARLevel",0,15,period,PRICE_HIGH);
   double buffer[];
   Utilities::iGetArray(handler,0,0,15,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision); 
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
double getPercSarLow(ENUM_TIMEFRAMES period, int shift){
   int handler=iCustom(NULL,period,"SARLevel",0,15,period,PRICE_LOW);
   double buffer[];
   Utilities::iGetArray(handler,0,0,15,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid01(ref),indicatorsPrecision);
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
double getiRSI(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iRSI(NULL,period,14,PRICE_CLOSE);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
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
double getiDeMarker(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iDeMarker(NULL,period,13);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref,indicatorsPrecision); 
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
double getiMFI(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iMFI(NULL,period,14,VOLUME_TICK);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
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
double getiCCI(ENUM_TIMEFRAMES period, int shift){ 
   int handler=getiCCIHandler(period);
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
double getiStochA(ENUM_TIMEFRAMES period, int shift){ 
   int handler=getiStochAHandler(period);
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
double getiStochB(ENUM_TIMEFRAMES period, int shift){ 
   int handler=getiStochBHandler(period);
   return getiStochBNN(handler, shift,period); ; 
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
double getiBears(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iBearsPower(NULL,period,13);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*10000)),indicatorsPrecision);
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
double getiBulls(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iBullsPower(NULL,period,13);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*10000)),indicatorsPrecision);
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
double getiRVI(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iRVI(NULL,period,10);
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble( (ref+1)/2, indicatorsPrecision);
}
int getiMACDMainHandler(ENUM_TIMEFRAMES period){
   return iMACD(NULL,period,12,26,9,PRICE_CLOSE);
}
double getiMACDMainNN(int handler, int shift,ENUM_TIMEFRAMES period=0){
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision);
}
double getiMACDMain(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iMACD(NULL,period,12,26,9,PRICE_CLOSE);
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision); 
}
int getiMACDSigHandler(ENUM_TIMEFRAMES period){
   return iMACD(NULL,period,12,26,9,PRICE_CLOSE);
}
double getiMACDSigNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,SIGNAL_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision); 
}
double getiMACDSig(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iMACD(NULL,period,12,26,9,PRICE_CLOSE);
   double buffer[];
   Utilities::iGetArray(handler,SIGNAL_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid(formatLog(formatToPrice(ref,shift)*1000)/2),indicatorsPrecision); 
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
double getiWPR(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iWPR(NULL,period,14);
   double buffer[];
   Utilities::iGetArray(handler,0,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(-1*ref/100,indicatorsPrecision); 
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
double getiAdx(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iADX(NULL,period,14);
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
int getiAdxDiPlusHandler(ENUM_TIMEFRAMES period){
   return iADX(NULL,period,14);
}
double getiAdxDiPlusNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,PLUSDI_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);   
}
double getiAdxDiPlus(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iADX(NULL,period,14);
   double buffer[];
   Utilities::iGetArray(handler,PLUSDI_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision); 
}
int getiAdxDiMinusHandler(ENUM_TIMEFRAMES period){
   return iADX(NULL,period,14);
}
double getiAdxDiMinusNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ 
   double buffer[];
   Utilities::iGetArray(handler,MINUSDI_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);   
}
double getiAdxDiMinus(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iADX(NULL,period,14);
   double buffer[];
   Utilities::iGetArray(handler,MINUSDI_LINE,0,15,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(ref/100,indicatorsPrecision);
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
double getMomentum(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iMomentum(NULL,period,14,PRICE_CLOSE);
   double buffer[];
   Utilities::iGetArray(handler,MAIN_LINE,0,shift+1,buffer);
   double ref=buffer[shift];
   return NormalizeDouble(sigmoid((ref-100)/10),indicatorsPrecision); 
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
double getHurstExponent(ENUM_TIMEFRAMES period, int shift){ 
   int handler=iCustom(NULL,period,"HurstExponent",20,PRICE_CLOSE);
   return getHurstExponentNN(handler,shift);
}
double getNormTimeHandler(ENUM_TIMEFRAMES period){ return 0; }
double getNormTimeNN(int handler, int shift,ENUM_TIMEFRAMES period=0){ return getNormTime(); }
double getNormTime(ENUM_TIMEFRAMES period, int shift){ return getNormTime(); }
