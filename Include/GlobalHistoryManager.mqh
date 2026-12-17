//+------------------------------------------------------------------+
//| GlobalHistoryManager.mqh                                         |
//+------------------------------------------------------------------+
#ifndef __GLOBALHISTORYMANAGER_MQH__
#define __GLOBALHISTORYMANAGER_MQH__

#include <Trade/DealInfo.mqh>
#include "NnRiskManager.mqh"

class GlobalHistoryManager {
private:
    NnRiskManager* m_riskManagers[];
    
public:
    //--- Constructor
    GlobalHistoryManager() {
        ArrayResize(m_riskManagers, 0);
    }
    
    //--- Destructor
    ~GlobalHistoryManager() {
        // MQL5 handles memory management for objects instantiated in OnInit and deleted in OnDeinit
    }
    
    //--- Register a new risk manager with its magic number
    void RegisterRiskManager(NnRiskManager* riskManager) {
        int size = ArraySize(m_riskManagers);
        ArrayResize(m_riskManagers, size + 1);
        m_riskManagers[size] = riskManager;
    }
    
    //--- Initialize all registered managers from history in a single pass
    void InitializeAllManagers() {
        HistorySelect(0, TimeCurrent());
        int deals = HistoryDealsTotal();
        
        // Loop through all deals only once
        for (int j = deals - 1; j >= 0; j--) {
            ulong ticket = HistoryDealGetTicket(j);
            
            // We only care about closed deals
            if (HistoryDealGetInteger(ticket, DEAL_ENTRY) != DEAL_ENTRY_OUT) continue;
            
            long magic = HistoryDealGetInteger(ticket, DEAL_MAGIC);
            
            // Find the correct risk manager for this deal and update it
            for (int i = 0; i < ArraySize(m_riskManagers); i++) {
                if (magic == m_riskManagers[i].Magic()) {
                    TradeRecord rec;
                    rec.closeTime = (datetime)HistoryDealGetInteger(ticket, DEAL_TIME);
                    rec.profit    = HistoryDealGetDouble(ticket, DEAL_PROFIT);
                    rec.symbol    = HistoryDealGetString(ticket, DEAL_SYMBOL);
                    rec.magic     = magic;
                    ENUM_DEAL_REASON reason = (ENUM_DEAL_REASON)HistoryDealGetInteger(ticket, DEAL_REASON);   
                    bool closedBySL = (
                          reason == DEAL_REASON_SL
                      );
                    rec.closedBySL = closedBySL;
                    m_riskManagers[i].AddTrade(rec);
                    break; // Found the right one, move to the next deal
                }
            }
        }
    }

    //--- Update the appropriate risk manager with a new deal
    void UpdateManagers(ulong dealTicket) {
        if (!HistoryDealSelect(dealTicket)) return;
        
        long magic = HistoryDealGetInteger(dealTicket, DEAL_MAGIC);
        if (HistoryDealGetInteger(dealTicket, DEAL_ENTRY) != DEAL_ENTRY_OUT) return;

        // Find the right risk manager to update
        for (int i = 0; i < ArraySize(m_riskManagers); i++) {
            if (m_riskManagers[i].Magic() == magic) {
                TradeRecord rec;
                rec.closeTime = (datetime)HistoryDealGetInteger(dealTicket, DEAL_TIME);
                rec.profit    = HistoryDealGetDouble(dealTicket, DEAL_PROFIT);
                rec.symbol    = HistoryDealGetString(dealTicket, DEAL_SYMBOL);
                rec.magic     = magic;
                ENUM_DEAL_REASON reason = (ENUM_DEAL_REASON)HistoryDealGetInteger(dealTicket, DEAL_REASON);   
                bool closedBySL = (
                    reason == DEAL_REASON_SL
                );
                rec.closedBySL = closedBySL;
                m_riskManagers[i].AddTrade(rec);
                m_riskManagers[i].UpdateSafetyNets(rec.profit,rec.closedBySL); // Pass the profit directly
                break; // Found the right one, no need to continue
            }
        }
    }
};

#endif