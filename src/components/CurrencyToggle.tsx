import { useState } from 'react';
import { Currency, useCurrency } from '../contexts/CurrencyContext';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { DollarSign, Search, TrendingUp, Coins, Globe } from 'lucide-react';
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from './ui/popover';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { ScrollArea } from './ui/scroll-area';
import { Badge } from './ui/badge';

// Popular currencies
const POPULAR_CURRENCIES: Currency[] = [
  'USD', 'EUR', 'GBP', 'JPY', 'CNY', 'CAD', 'AUD', 'CHF', 'BTC', 'ETH', 'USDT', 'USDC',
];

// Cryptocurrencies
const CRYPTO_CURRENCIES: Currency[] = [
  'BTC', 'ETH', 'BNB', 'SOL', 'XRP', 'ADA', 'AVAX', 'DOGE',
  'DOT', 'MATIC', 'LINK', 'UNI', 'LTC', 'BCH', 'ATOM', 'XLM', 'ALGO', 'VET',
];

// Stablecoins
const STABLECOIN_CURRENCIES: Currency[] = ['USDT', 'USDC'];

// Fiat currencies by region
const FIAT_BY_REGION: Record<string, Currency[]> = {
  'North America': ['USD', 'CAD', 'MXN'],
  'Central America': ['GTQ', 'BZD', 'SVC', 'HNL', 'NIO', 'CRC', 'PAB'],
  'Caribbean': ['CUP', 'DOP', 'HTG', 'JMD', 'BBD', 'TTD', 'BSD', 'XCD', 'AWG', 'ANG', 'KYD', 'BMD'],
  'South America': ['BRL', 'ARS', 'CLP', 'COP', 'PEN', 'VES', 'BOB', 'PYG', 'UYU', 'GYD', 'SRD', 'FKP'],
  'Western Europe': ['EUR', 'GBP', 'CHF', 'NOK', 'SEK', 'DKK', 'ISK', 'GBP_GG', 'GBP_JE', 'GBP_IM', 'FOK'],
  'Eastern Europe': ['CZK', 'PLN', 'HUF', 'RON', 'BGN', 'HRK', 'RSD', 'BAM', 'MKD', 'ALL', 'RUB', 'UAH', 'BYN', 'MDL'],
  'Caucasus & Turkey': ['GEL', 'AMD', 'AZN', 'TRY'],
  'North Africa': ['EGP', 'MAD', 'LYD', 'TND', 'DZD'],
  'West Africa': ['NGN', 'GHS', 'XOF', 'GMD', 'SLL', 'LRD', 'GNF', 'CVE'],
  'East Africa': ['KES', 'TZS', 'UGX', 'ETB', 'RWF', 'BIF', 'DJF', 'ERN', 'SOS'],
  'Central Africa': ['XAF', 'AOA'],
  'Southern Africa': ['ZAR', 'MZN', 'ZMW', 'BWP', 'NAD', 'SZL', 'LSL', 'MWK'],
  'Sudan & South Sudan': ['SDG', 'SSP'],
  'Island Nations (Africa)': ['STN', 'MGA', 'KMF', 'SCR', 'MUR'],
  'Middle East': ['SAR', 'AED', 'QAR', 'KWD', 'BHD', 'OMR', 'JOD', 'ILS', 'IQD', 'IRR', 'SYP', 'LBP', 'YER'],
  'East Asia': ['CNY', 'JPY', 'KRW', 'HKD', 'TWD', 'MNT', 'KPW'],
  'Southeast Asia': ['SGD', 'THB', 'MYR', 'IDR', 'PHP', 'VND', 'MMK', 'KHR', 'LAK', 'BND'],
  'South Asia': ['INR', 'BDT', 'PKR', 'LKR', 'NPR', 'BTN', 'MVR', 'AFN'],
  'Central Asia': ['KZT', 'UZS', 'TJS', 'KGS', 'TMT'],
  'Oceania': ['AUD', 'NZD', 'FJD', 'PGK', 'SBD', 'VUV', 'WST', 'TOP'],
  'Pacific Islands': ['TVD', 'KID', 'NRD', 'MHD', 'FMD', 'PWD', 'AUD_CC', 'AUD_CX', 'AUD_NF', 'NZD_NU', 'NZD_CK', 'NZD_PN'],
};

export function CurrencyToggle() {
  const { currency, setCurrency, currencyInfo } = useCurrency();
  const [open, setOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');

  const currentInfo = currencyInfo[currency];

  const filterCurrencies = (currencies: Currency[]) => {
    if (!searchQuery) return currencies;
    
    const query = searchQuery.toLowerCase();
    return currencies.filter((curr) => {
      const info = currencyInfo[curr];
      return (
        curr.toLowerCase().includes(query) ||
        info.name.toLowerCase().includes(query) ||
        info.symbol.toLowerCase().includes(query) ||
        (info.region && info.region.toLowerCase().includes(query))
      );
    });
  };

  const handleSelect = (curr: Currency) => {
    setCurrency(curr);
    setOpen(false);
    setSearchQuery('');
  };

  const renderCurrencyItem = (curr: Currency) => {
    const info = currencyInfo[curr];
    const isSelected = curr === currency;

    return (
      <button
        key={curr}
        onClick={() => handleSelect(curr)}
        className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-accent transition-colors ${
          isSelected ? 'bg-accent' : ''
        }`}
      >
        <span className="text-xl">{info.flag}</span>
        <div className="flex-1 text-left min-w-0">
          <div className="flex items-center gap-2">
            <span className="font-medium">{curr}</span>
            {isSelected && (
              <Badge variant="secondary" className="h-5 px-1.5 text-xs">
                Active
              </Badge>
            )}
          </div>
          <p className="text-xs text-muted-foreground truncate hidden sm:block">
            {info.name}
          </p>
        </div>
        <span className="text-sm text-muted-foreground hidden sm:inline">
          {info.symbol}
        </span>
      </button>
    );
  };

  const renderRegionSection = (regionName: string, currencies: Currency[]) => {
    const filtered = filterCurrencies(currencies);
    if (filtered.length === 0) return null;

    return (
      <div key={regionName} className="mb-4">
        <h4 className="text-xs font-semibold text-muted-foreground px-3 mb-2 sticky top-0 bg-background/95 backdrop-blur py-1">
          {regionName}
        </h4>
        <div className="space-y-1">
          {filtered.map(renderCurrencyItem)}
        </div>
      </div>
    );
  };

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button variant="outline" className="gap-2 min-w-[80px] sm:min-w-[160px]">
          {/* Mobile: Show only symbol */}
          <span className="sm:hidden text-base">{currentInfo.symbol}</span>
          
          {/* Desktop: Show flag + currency code */}
          <span className="hidden sm:inline text-lg">{currentInfo.flag}</span>
          <DollarSign className="h-4 w-4 hidden sm:inline" />
          <span className="hidden sm:inline">{currency}</span>
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-[320px] sm:w-[480px] p-0" align="end">
        <div className="p-4 border-b space-y-3">
          <div className="flex items-center justify-between">
            <h4 className="font-medium">Select Currency</h4>
            <Badge variant="outline" className="text-xs">
              {Object.keys(currencyInfo).length} currencies
            </Badge>
          </div>
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search by name, code, or region..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>

        <Tabs defaultValue="popular" className="w-full">
          <TabsList className="w-full grid grid-cols-4 rounded-none border-b bg-muted/50">
            <TabsTrigger value="popular" className="gap-1.5 text-xs sm:text-sm data-[state=active]:bg-background">
              <TrendingUp className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Popular</span>
            </TabsTrigger>
            <TabsTrigger value="regions" className="gap-1.5 text-xs sm:text-sm data-[state=active]:bg-background">
              <Globe className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Regions</span>
            </TabsTrigger>
            <TabsTrigger value="crypto" className="gap-1.5 text-xs sm:text-sm data-[state=active]:bg-background">
              <Coins className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Crypto</span>
            </TabsTrigger>
            <TabsTrigger value="stable" className="gap-1.5 text-xs sm:text-sm data-[state=active]:bg-background">
              <Badge variant="outline" className="h-3.5 w-3.5 p-0 flex items-center justify-center text-[8px]">
                $
              </Badge>
              <span className="hidden sm:inline">Stable</span>
            </TabsTrigger>
          </TabsList>

          <ScrollArea className="h-[380px]">
            <TabsContent value="popular" className="p-2 space-y-1 mt-0">
              <div className="mb-3">
                <h4 className="text-xs font-semibold text-muted-foreground px-3 mb-2">
                  Most Popular
                </h4>
                {filterCurrencies(POPULAR_CURRENCIES).map(renderCurrencyItem)}
              </div>
            </TabsContent>

            <TabsContent value="regions" className="p-2 mt-0">
              {Object.entries(FIAT_BY_REGION).map(([region, currencies]) =>
                renderRegionSection(region, currencies)
              )}
            </TabsContent>

            <TabsContent value="crypto" className="p-2 space-y-1 mt-0">
              <div className="mb-3">
                <h4 className="text-xs font-semibold text-muted-foreground px-3 mb-2">
                  Cryptocurrencies
                </h4>
                {filterCurrencies(CRYPTO_CURRENCIES).map(renderCurrencyItem)}
              </div>
            </TabsContent>

            <TabsContent value="stable" className="p-2 space-y-1 mt-0">
              <div className="mb-3">
                <h4 className="text-xs font-semibold text-muted-foreground px-3 mb-2">
                  Stablecoins
                </h4>
                {filterCurrencies(STABLECOIN_CURRENCIES).map(renderCurrencyItem)}
              </div>
            </TabsContent>
          </ScrollArea>
        </Tabs>

        <div className="p-3 border-t bg-muted/50">
          <p className="text-xs text-muted-foreground text-center">
            Rates are indicative • Last updated: {new Date().toLocaleTimeString()}
          </p>
        </div>
      </PopoverContent>
    </Popover>
  );
}
