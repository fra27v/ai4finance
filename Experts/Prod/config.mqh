//+------------------------------------------------------------------+
//|                                                       config.mqh |
//+------------------------------------------------------------------+
//+------------------------------------------------------------------+
//| defines                                                          |
//+------------------------------------------------------------------+

//Portfolio and risk management
#define MINIMUM_BALANCE    7000 //MINIMUM BALANCE:STOP IF BELOW THIS
#define MAX_DAILY_DRAWDOWN_PERCENT 5.0 // New: Max percentage loss in a day

#define SL_COOLDOWN_MINUTES_DEFAULT 5 // Wait 5 minutes after any strategy hits a Stop Loss
#define DEFAULTRISKPER1000		0.2

//Base lots per instrument
//NAS100
#define NAS1000LOT         1
//GOLD
#define GOLD250LOT         0.3
//EURUSD
#define BOOMERANGLOT       0.1
#define EURUSDINTRADAYLOT  0.2

//constants
#define ZMQPort            9100

//Magic numbers
#define NAS100BASE         10100
#define GOLDBASE           20000
#define EURUSDBASE         30000

//VARIABLES
#define STANDARDHASHCACHE  5000
#define ZMQRCVTIMEOUT      15000

//DEFAULT VARIABLES
#define DEFAULTATRPERIOD   14
#define DEFAULTATRTF       PERIOD_M15  


//+------------------------------------------------------------------+
//| Include local config, if it exists                               |
//+------------------------------------------------------------------+
#ifdef USE_LOCAL_CONFIG
  #include "config_local.mqh"
#endif
// config_local.mqh (Example)
//#define USE_LOCAL_CONFIG // /!\ IMPORTANT TO ADD THIS AS FIRST ROW OF LOCAL CONFIG
//#undef MINIMUM_BALANCE
//#define MINIMUM_BALANCE 10000
