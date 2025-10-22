import { Integration, IntegrationAdapter } from '../../types/integrations';
import { BaseIntegrationAdapter } from './BaseAdapter';
import { CoinbaseProAdapter } from './CoinbaseAdapter';

/**
 * Integration Adapter Factory
 * Creates the appropriate adapter based on provider ID
 */
export class IntegrationAdapterFactory {
  static createAdapter(integration: Integration, credentials: any): IntegrationAdapter {
    switch (integration.provider.id) {
      case 'coinbase-pro':
        return new CoinbaseProAdapter(integration, credentials);
      
      case 'binance':
        // Would implement BinanceAdapter
        throw new Error('Binance adapter not yet implemented');
      
      case 'kraken':
        // Would implement KrakenAdapter
        throw new Error('Kraken adapter not yet implemented');
      
      case 'fireblocks':
        // Would implement FireblocksAdapter
        throw new Error('Fireblocks adapter not yet implemented');
      
      case 'anchorage':
        // Would implement AnchorageAdapter
        throw new Error('Anchorage adapter not yet implemented');
      
      case 'circle':
        // Would implement CircleAdapter
        throw new Error('Circle adapter not yet implemented');
      
      case 'ethereum-node':
        // Would implement EthereumNodeAdapter
        throw new Error('Ethereum node adapter not yet implemented');
      
      default:
        throw new Error(`Unknown provider: ${integration.provider.id}`);
    }
  }

  /**
   * Validate that an integration is properly configured
   */
  static validateIntegration(integration: Integration): boolean {
    // Enforce read-only access
    if (integration.accessLevel !== 'read_only') {
      throw new Error('Integration must be configured with read_only access');
    }

    // Validate required fields
    if (!integration.provider || !integration.institutionId) {
      throw new Error('Integration missing required fields');
    }

    // Validate enabled endpoints are supported
    const supportedEndpoints = integration.provider.supportedEndpoints.map(e => e.name);
    const invalidEndpoints = integration.config.enabledEndpoints.filter(
      e => !supportedEndpoints.includes(e)
    );

    if (invalidEndpoints.length > 0) {
      throw new Error(`Invalid endpoints: ${invalidEndpoints.join(', ')}`);
    }

    return true;
  }
}

export { BaseIntegrationAdapter, CoinbaseProAdapter };
