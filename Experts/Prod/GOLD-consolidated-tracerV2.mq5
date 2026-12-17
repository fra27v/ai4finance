//+------------------------------------------------------------------+
//|                                                             GOLD |
//|                                                        tracer v2 |
//+------------------------------------------------------------------+

//--- include
#include "Strategies/GOLD250.mqh"
#include <NnRiskManager.mqh>
#include <GlobalHistoryManager.mqh>
//--- input parameters

// The single, central history manager
GlobalHistoryManager* historyManager;
NnRiskManager* risk250;

int magic250=GOLDBASE+1;
int magic250Extension=GOLDBASE+2;

class NNExpert : public CBaseNnExpert {
private:
   // Expert-specific parameters
   
public:
   NNExpert(Socket* pGlobalSocket) : CBaseNnExpert("GOLD", MINIMUM_BALANCE,pGlobalSocket) {
      Print("Starting NNExpert constructor");
      //
      Print("NNExpert constructor completed");
   }
   
    void InsertStrategies() override {
        INnStrategy* Gold250 = new Gold250(m_tracer, m_socket, magic250);
        Gold250.setSplitMagic(magic250Extension);
        Gold250.SetTPDistanceExtension(0.01);
        AddStrategy(Gold250, GOLD250LOT);
    }
    
    // NEW: Override the virtual method to link the specific risk managers
    void PassRiskManagers() override {
        if(m_strategiesCounter > 0) {
            m_strategies[0].SetRiskManager(risk250);
        }
    }
};

// Global variables
NNExpert* MainExpert;
Context context("nnmql_GOLD");
Socket socket(context,ZMQ_REQ);

//+------------------------------------------------------------------+
//| Expert initialization function                                   |
//+------------------------------------------------------------------+
int OnInit()
{
//---
   // Initialize the Global History Manager first
   historyManager = new GlobalHistoryManager();
  
   double riskPercent=DEFAULTRISKPER1000;
   int maxTradesFallDetection=13;
   int minTradesFallDetection=8;
   int maxMinutesFall=60*24*3;
   int freeFallCooldown=60*18;
   double fallRateDetection=0.8;
   int maxConsecLosses=5;
   int lossCooldownMinutes=60*12;
   int lossDecayMinutes=60*6;
   //no impact on backtest, purely safety net in case of catastrophe
   risk250 = new NnRiskManager(magic250,
                           riskPercent , 
                           maxTradesFallDetection, 
                           minTradesFallDetection, 
                           maxMinutesFall, 
                           freeFallCooldown, 
                           fallRateDetection,
                           maxConsecLosses,
                           lossCooldownMinutes,
                           lossDecayMinutes,
                           1);

                           
    // Register them with the central manager
    historyManager.RegisterRiskManager(risk250);
    
    // Now, perform a single initialization for all managers
    historyManager.InitializeAllManagers();

   MainExpert=new NNExpert(&socket);
                           
   
   MainExpert.Initialize();
   MainExpert.PassRiskManagers();
   
//---
   return(INIT_SUCCEEDED);
}
//+------------------------------------------------------------------+
//| Expert deinitialization function                                 |
//+------------------------------------------------------------------+
void OnDeinit(const int reason)
{
   delete(MainExpert);
   delete historyManager;
   delete(risk250);
}
 
void  OnTesterDeinit()
{
   delete(MainExpert);
   delete historyManager;
   delete(risk250);
}
  
  
void OnTradeTransaction(const MqlTradeTransaction &trans, const MqlTradeRequest &request, const MqlTradeResult &result) {
    if (historyManager == NULL) return;
    if (trans.type != TRADE_TRANSACTION_DEAL_ADD) return;
    ulong deal = trans.deal;
    historyManager.UpdateManagers(deal);
}

//+------------------------------------------------------------------+
//| Expert tick function                                             |
//+------------------------------------------------------------------+
void OnTick()
  {
//---
   MainExpert.OnTick();
     
 }
	 


//+------------------------------------------------------------------+
