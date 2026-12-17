//+------------------------------------------------------------------+
//|                                                    utilities.mqh |
//+------------------------------------------------------------------+
#ifndef _NN_UTILITIES_MQH_
#define _NN_UTILITIES_MQH_
//+------------------------------------------------------------------+
class Utilities
  {
private:

public:
                     Utilities();
                    ~Utilities();
                    static double max(double a,double b);
                    static double maxArray(double&  array[]);
                    static double min(double a,double b);
                    static void array_push(string&  array[],string new_element);
                    static void array_push(double&  array[],double new_element);
                    static bool iGetArray(const int handle,const int buffer,const int start_pos, const int count,double &arr_buffer[]);
                    static int MathRandomBounds(int minValue, int maxValue);
                    static string GetCurrentDateString();
  };
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Utilities::Utilities()
  {
  }
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Utilities::~Utilities()
  {
  }
//+------------------------------------------------------------------+


double Utilities::max(double a,double b)
{
   if(a>b)
   {
      return(a);
   }
   return(b);
}

double Utilities::maxArray(double&  array[])
{
   double res=array[0];
   int count = ArraySize(array);
   for(int i=0;i<count;i++)
   {
      res=Utilities::max(res,array[i]);
   }
   return(res);
}


double Utilities::min(double a,double b)
{
   if(a<b)
   {
      return(a);
   }
   return(b);
}


void array_push(string&  array[],string new_element)
{
   int count = ArraySize(array);
   int resized=ArrayResize(array,count+1);
   array[count]=new_element;
}

void array_push(double&  array[],double new_element)
{
   int count = ArraySize(array);
   ArrayResize(array,count+1);
   array[count]=new_element;
}

void array_push(int&  array[],int new_element)
{
   int count = ArraySize(array);
   ArrayResize(array,count+1);
   array[count]=new_element;
}

double roundMultiple(double number, double normalizer,int digits)
{
   double multiplier=1;
   if(number<0)
   {
      multiplier=-1;
   }
   double modulo=MathMod(number,normalizer);
   double mainRes=MathRound(multiplier*number/normalizer);
   if(modulo>0.5)
   {
      mainRes++;
   }
   return(NormalizeDouble(multiplier*mainRes*normalizer,digits));
}

string Utilities::GetCurrentDateString() {
   MqlDateTime dt;
   TimeToStruct(TimeCurrent(), dt);
   // Format: YYYY-MM-DD (SQLite ISO format)
   return StringFormat("%04d-%02d-%02d", dt.year, dt.mon, dt.day);
}


//+------------------------------------------------------------------+
//| Get value of buffers                                             |
//+------------------------------------------------------------------+
bool Utilities::iGetArray(const int handle,const int buffer,const int start_pos,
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


int Utilities::MathRandomBounds(int minValue, int maxValue){
   return (int)(minValue + MathRound((maxValue-minValue)*(MathRand()/32767.0)));
}

#endif