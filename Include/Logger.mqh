//+------------------------------------------------------------------+
//|                                                       Logger.mqh |
//+------------------------------------------------------------------+

class Logger
  {
private:
                  int index;
                  string vlog[];
                  string file;
                  int maxRows;
                  string splitFilePrefix;
                  int splitCounter;
                  bool splitted;
                  int handler;
public:
                     Logger();
                     Logger(string filename);
                    ~Logger();
                    void write(string sLog);
                    void logCsvArray(string& sLog[]);
                    void logCsvArray(double& sLog[]);
                    void logStringTiming(string inputString);
                    void debug(string inputString);
                    void divideFile(string prefix, int rows);
                    void storeFile();
                    void appendToLastRow(string toAppend);
                    void prependToLastRow(string toPrepend);
  };
  
  
 //+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Logger::Logger()
  {
   index=-1;
   file="";
   maxRows=-1;
   splitFilePrefix="";
   splitCounter=0;
   splitted=false;
  }
  //+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Logger::Logger(string filename)
  {
   handler=FileOpen(filename, FILE_WRITE);
   index=-1;
   file=filename;
   maxRows=-1;
   splitFilePrefix="";
   splitCounter=0;
   splitted=false;
  }
//+------------------------------------------------------------------+
//|                                                                  |
//+------------------------------------------------------------------+
Logger::~Logger()
  {
   storeFile();
  }
//+------------------------------------------------------------------+

void Logger::storeFile()
{
   if(index>-1)
   {
     if(handler>0)
     {
        for(int i=0;i<index+1;i++)
        {
         FileWrite(handler,vlog[i]);
        }
        FileClose(handler);
     }
    }
}

void Logger::appendToLastRow(string toAppend)
{
   if(index>=0){
      vlog[index]=vlog[index]+toAppend;
   }
}
void Logger::prependToLastRow(string toPrepend)
{
   if(index>=0){
      vlog[index]=toPrepend+vlog[index];
   }
}

void Logger::write(string sLog)
{
   index++;
   ArrayResize(vlog,index+1);
   vlog[index]=sLog;
   //Print("----------- Write log at index ",index);
   if(splitted && index>maxRows-1)
   {
      splitCounter++;
      string counterZero=splitCounter<10?"0":"";
      string newfilename=splitFilePrefix+counterZero+(string)splitCounter+file;
      Print("-------------------- create new file: ",newfilename);
      storeFile();
      index=-1;
      ArrayResize(vlog,0); 
      handler=FileOpen(newfilename, FILE_WRITE);
   }
}

void Logger::logCsvArray(string& sLog[])
{
   int size=ArraySize(sLog);
   if(size>0)
   {
      string row=sLog[0];
      for(int i=1;i<size;i++)
      {
         row=row+","+sLog[i];
      }
      write(row);
   }
}

void Logger::logCsvArray(double& sLog[])
{
   int size=ArraySize(sLog);
   if(size>0)
   {
      string row=(string)sLog[0]+"";
      for(int i=1;i<size;i++)
      {
         row=row+","+(string)sLog[i];
      }
      write(row);
   }
}


void Logger::divideFile(string prefix, int rows)
{
   maxRows=rows;
   splitFilePrefix=prefix;
   splitCounter=0;
   splitted=true; 
   Print("Set file split");
}
