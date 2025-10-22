import { BaseIntegrationAdapter } from './BaseAdapter';
import { Integration } from '../../types/integrations';

/**
 * Coinbase Pro API Adapter
 * Read-only access to Coinbase Pro exchange data
 */
export class CoinbaseProAdapter extends BaseIntegrationAdapter {
  providerId = 'coinbase-pro';
  name = 'Coinbase Pro';

  constructor(integration: Integration, credentials: { apiKey: string; apiSecret: string; passphrase: string }) {
    super(integration, credentials);
    this.baseUrl = 'https://api.pro.coinbase.com';
  }

  async authenticate(credentials: any): Promise<boolean> {
    try {
      // In production, validate API credentials
      // This would make a test request to verify credentials
      const testEndpoint = '/accounts';
      
      if (!this.isEndpointAllowed(testEndpoint)) {
        throw new Error('Endpoint not enabled for this integration');
      }

      // Mock authentication - in production would verify API key
      return !!(credentials.apiKey && credentials.apiSecret && credentials.passphrase);
    } catch (error) {
      console.error('Authentication failed:', error);
      return false;
    }
  }

  async fetchTransactions(params: {
    startDate?: string;
    endDate?: string;
    limit?: number;
    offset?: number;
  }): Promise<any[]> {
    const endpoint = '/fills';
    
    if (!this.isEndpointAllowed(endpoint)) {
      throw new Error('Transaction endpoint not enabled');
    }

    await this.checkRateLimit(endpoint);

    // Mock data - in production would call actual API
    return [
      {
        trade_id: '12345',
        product_id: 'BTC-USD',
        price: '45000.00',
        size: '0.1',
        side: 'buy',
        created_at: '2025-01-15T10:30:00Z',
        fee: '4.50',
        settled: true
      }
    ];
  }

  async fetchAccounts(): Promise<any[]> {
    const endpoint = '/accounts';
    
    if (!this.isEndpointAllowed(endpoint)) {
      throw new Error('Accounts endpoint not enabled');
    }

    await this.checkRateLimit(endpoint);

    // Mock data
    return [
      {
        id: 'acc-123',
        currency: 'BTC',
        balance: '1.5',
        available: '1.5',
        hold: '0.0'
      },
      {
        id: 'acc-456',
        currency: 'USD',
        balance: '50000.00',
        available: '45000.00',
        hold: '5000.00'
      }
    ];
  }

  async fetchBalances(): Promise<any[]> {
    const accounts = await this.fetchAccounts();
    
    return accounts.map(account => ({
      currency: account.currency,
      balance: parseFloat(account.balance),
      available: parseFloat(account.available),
      hold: parseFloat(account.hold)
    }));
  }

  mapTransactionData(rawData: any): any {
    // Transform Coinbase data structure to internal format
    return {
      id: rawData.trade_id,
      timestamp: rawData.created_at,
      type: 'trade',
      asset: rawData.product_id.split('-')[0],
      currency: rawData.product_id.split('-')[1],
      amount: parseFloat(rawData.size),
      price: parseFloat(rawData.price),
      fee: parseFloat(rawData.fee),
      side: rawData.side,
      status: rawData.settled ? 'completed' : 'pending',
      source: 'coinbase-pro',
      sourceId: this.integration.id
    };
  }

  mapAccountData(rawData: any): any {
    return {
      id: rawData.id,
      asset: rawData.currency,
      balance: parseFloat(rawData.balance),
      available: parseFloat(rawData.available),
      hold: parseFloat(rawData.hold),
      source: 'coinbase-pro',
      sourceId: this.integration.id
    };
  }

  // Coinbase-specific method for fetching transfer history
  async fetchTransfers(): Promise<any[]> {
    const endpoint = '/transfers';
    
    if (!this.isEndpointAllowed(endpoint)) {
      throw new Error('Transfers endpoint not enabled');
    }

    await this.checkRateLimit(endpoint);

    // Mock data
    return [
      {
        id: 'transfer-123',
        type: 'deposit',
        amount: '1000.00',
        currency: 'USD',
        completed_at: '2025-01-10T08:00:00Z'
      }
    ];
  }
}
