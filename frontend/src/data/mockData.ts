import { GeoEvent, GlobeArc } from '../types'

const now = new Date().toISOString()
const hoursAgo = (h: number) => new Date(Date.now() - h * 3600000).toISOString()

export const MOCK_EVENTS: GeoEvent[] = [
  {
    id: 'demo-001',
    title: 'Federal Reserve Signals Pause in Rate Hike Cycle',
    summary: 'Fed Chair Powell indicated the central bank may pause its aggressive rate hiking cycle as inflation shows signs of cooling toward the 2% target. Markets rally on rate cut hopes.',
    source_name: 'Reuters', published_at: hoursAgo(2),
    category: 'monetary_policy', lat: 38.8951, lng: -77.0364,
    location_name: 'Washington D.C.', severity: 5, is_analyzed: true,
    analysis: {
      id: 'a-001', event_id: 'demo-001', analyzed_at: now,
      sentiment: 'bullish', overall_confidence: 0.84,
      embedding_model: 'all-MiniLM-L6-v2',
      rag_context_count: 4,
      finbert_sentiment: { sentiment: 'bullish', bullish_prob: 0.71, bearish_prob: 0.08, neutral_prob: 0.21, confidence: 0.71, source: 'finbert' as const },
      related_themes: ['Rate Cycle', 'Yield Curve', 'Dollar Strength'],
      connected_regions: ['North America', 'Europe', 'Emerging Markets'],
      consequences_1d: [
        { description: 'Short-term bonds rally as rate peak expectations priced in', affected_asset: '2Y Treasury', direction: 'down', magnitude: 'high', probability: 0.88 },
        { description: 'USD weakens on reduced rate differential vs peers', affected_asset: 'USD Index (DXY)', direction: 'down', magnitude: 'medium', probability: 0.78 },
        { description: 'Equities surge on rate relief narrative', affected_asset: 'S&P 500', direction: 'up', magnitude: 'high', probability: 0.82 },
      ],
      consequences_3d: [
        { description: 'Gold benefits from weaker USD and lower real yields', affected_asset: 'Gold (XAU/USD)', direction: 'up', magnitude: 'medium', probability: 0.74 },
        { description: 'EM currencies recover as dollar pressure eases', affected_asset: 'EM Currency Basket', direction: 'up', magnitude: 'medium', probability: 0.70 },
      ],
      consequences_7d: [
        { description: 'Yield curve steepens as long-end rallies more than short-end', affected_asset: '10Y-2Y Spread', direction: 'up', magnitude: 'medium', probability: 0.72 },
        { description: 'Rate-sensitive sectors (REITs, Utilities) outperform', affected_asset: 'REIT ETF (VNQ)', direction: 'up', magnitude: 'high', probability: 0.80 },
        { description: 'Bitcoin rallies on risk-on sentiment and weaker dollar', affected_asset: 'Bitcoin (BTC)', direction: 'up', magnitude: 'high', probability: 0.75 },
      ],
      affected_markets: [
        { market: 'US Treasuries', region: 'North America', impact: 'positive', confidence: 0.90 },
        { market: 'US Equities', region: 'North America', impact: 'positive', confidence: 0.82 },
        { market: 'EUR/USD', region: 'Europe', impact: 'positive', confidence: 0.76 },
        { market: 'Emerging Markets', region: 'Global', impact: 'positive', confidence: 0.72 },
        { market: 'Gold', region: 'Global', impact: 'positive', confidence: 0.74 },
      ],
    },
  },
  {
    id: 'demo-002',
    title: 'OPEC+ Announces Surprise 1.5M Barrel/Day Production Cut',
    summary: 'OPEC+ members led by Saudi Arabia and Russia announced an unexpected production cut sending oil prices surging 4%. The move risks reigniting inflation just as central banks near rate peaks.',
    source_name: 'Bloomberg', published_at: hoursAgo(5),
    category: 'energy', lat: 24.6877, lng: 46.7219,
    location_name: 'Riyadh', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-002', event_id: 'demo-002', analyzed_at: now,
      sentiment: 'volatile', overall_confidence: 0.79,
      embedding_model: 'all-MiniLM-L6-v2',
      rag_context_count: 3,
      finbert_sentiment: { sentiment: 'bearish', bullish_prob: 0.12, bearish_prob: 0.63, neutral_prob: 0.25, confidence: 0.63, source: 'finbert' as const },
      related_themes: ['Commodity Supercycle', 'Inflation', 'OPEC Strategy'],
      connected_regions: ['Middle East', 'North America', 'Europe', 'Asia'],
      consequences_1d: [
        { description: 'WTI crude spikes as supply constraints priced in immediately', affected_asset: 'WTI Crude Oil', direction: 'up', magnitude: 'high', probability: 0.92 },
        { description: 'Energy stocks rally on higher revenue expectations', affected_asset: 'XLE Energy ETF', direction: 'up', magnitude: 'high', probability: 0.88 },
        { description: 'Airlines sector sells off on fuel cost fears', affected_asset: 'Airlines ETF (JETS)', direction: 'down', magnitude: 'medium', probability: 0.82 },
      ],
      consequences_3d: [
        { description: 'Inflation breakeven rates tick up as oil feeds CPI', affected_asset: '5Y Breakeven Inflation', direction: 'up', magnitude: 'medium', probability: 0.75 },
        { description: 'Rate cut timeline pushed back, bonds sell off', affected_asset: '10Y Treasury', direction: 'up', magnitude: 'medium', probability: 0.70 },
      ],
      consequences_7d: [
        { description: 'Consumer confidence dips as gas prices climb at pump', affected_asset: 'Consumer Confidence Index', direction: 'down', magnitude: 'medium', probability: 0.72 },
        { description: 'Emerging market oil importers face currency pressure', affected_asset: 'INR, TRY, ZAR', direction: 'down', magnitude: 'medium', probability: 0.68 },
      ],
      affected_markets: [
        { market: 'Crude Oil', region: 'Global', impact: 'positive', confidence: 0.94 },
        { market: 'Energy Equities', region: 'Global', impact: 'positive', confidence: 0.88 },
        { market: 'Inflation Expectations', region: 'Global', impact: 'negative', confidence: 0.76 },
        { market: 'Airline / Transport', region: 'North America', impact: 'negative', confidence: 0.84 },
        { market: 'EM Oil Importers', region: 'Emerging Markets', impact: 'negative', confidence: 0.70 },
      ],
    },
  },
  {
    id: 'demo-003',
    title: 'China Q1 GDP Growth Misses at 4.5% vs 5.0% Expected',
    summary: 'China GDP came in at 4.5% for Q1, below the 5.0% forecast. Weak domestic consumption and ongoing property sector stress weigh on growth. Beijing signals stimulus readiness.',
    source_name: 'FT', published_at: hoursAgo(8),
    category: 'markets', lat: 39.9042, lng: 116.4074,
    location_name: 'Beijing', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-003', event_id: 'demo-003', analyzed_at: now,
      sentiment: 'bearish', overall_confidence: 0.76,
      related_themes: ['China Growth', 'Property Sector', 'Global Demand'],
      connected_regions: ['Asia', 'Emerging Markets', 'Europe'],
      consequences_1d: [
        { description: 'Hang Seng and Shanghai Composite fall on growth miss', affected_asset: 'Hang Seng Index', direction: 'down', magnitude: 'high', probability: 0.85 },
        { description: 'Iron ore and copper fall on reduced demand outlook', affected_asset: 'Copper / Iron Ore', direction: 'down', magnitude: 'medium', probability: 0.80 },
      ],
      consequences_3d: [
        { description: 'Yuan pressured as capital outflow risk increases', affected_asset: 'USD/CNY', direction: 'up', magnitude: 'medium', probability: 0.72 },
        { description: 'Australian dollar falls on China commodity exposure', affected_asset: 'AUD/USD', direction: 'down', magnitude: 'medium', probability: 0.78 },
      ],
      consequences_7d: [
        { description: 'Beijing announces targeted fiscal stimulus measures', affected_asset: 'CSI 300 Index', direction: 'up', magnitude: 'medium', probability: 0.65 },
        { description: 'Global luxury goods sector faces revenue cut risks', affected_asset: 'Luxury Goods ETF', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      affected_markets: [
        { market: 'Chinese Equities', region: 'Asia', impact: 'negative', confidence: 0.88 },
        { market: 'AUD/USD', region: 'Oceania', impact: 'negative', confidence: 0.80 },
        { market: 'Industrial Metals', region: 'Global', impact: 'negative', confidence: 0.82 },
        { market: 'European Luxury', region: 'Europe', impact: 'negative', confidence: 0.72 },
      ],
    },
  },
  {
    id: 'demo-004',
    title: 'Eurozone CPI Rises to 3.2% Despite ECB Tightening',
    summary: 'Eurozone consumer prices climbed to 3.2%, above 2.8% expectations. Sticky services inflation complicates ECBs rate cut path and puts pressure on the euro.',
    source_name: 'Reuters', published_at: hoursAgo(12),
    category: 'inflation', lat: 50.1109, lng: 8.6821,
    location_name: 'Frankfurt', severity: 3, is_analyzed: true,
    analysis: {
      id: 'a-004', event_id: 'demo-004', analyzed_at: now,
      sentiment: 'bearish', overall_confidence: 0.77,
      related_themes: ['Services Inflation', 'ECB Rate Path', 'EUR Pressure'],
      connected_regions: ['Europe', 'North America'],
      consequences_1d: [
        { description: 'European government bonds sell off as rate cut bets trimmed', affected_asset: 'German Bund 10Y', direction: 'up', magnitude: 'medium', probability: 0.83 },
        { description: 'EUR/USD drops as ECB-Fed rate differential narrows perception', affected_asset: 'EUR/USD', direction: 'down', magnitude: 'medium', probability: 0.72 },
      ],
      consequences_3d: [
        { description: 'European banks outperform on higher-for-longer rates', affected_asset: 'Euro Stoxx Banks', direction: 'up', magnitude: 'medium', probability: 0.74 },
        { description: 'Consumer spending data watched closely for demand destruction', affected_asset: 'European Retail ETF', direction: 'down', magnitude: 'low', probability: 0.65 },
      ],
      consequences_7d: [
        { description: 'ECB rhetoric shift toward data dependency increases volatility', affected_asset: 'Euribor Futures', direction: 'volatile', magnitude: 'medium', probability: 0.80 },
      ],
      affected_markets: [
        { market: 'Eurozone Bonds', region: 'Europe', impact: 'negative', confidence: 0.85 },
        { market: 'EUR/USD', region: 'Europe', impact: 'negative', confidence: 0.74 },
        { market: 'European Banks', region: 'Europe', impact: 'positive', confidence: 0.72 },
      ],
    },
  },
  {
    id: 'demo-005',
    title: 'Bank of Japan Ends 8 Years of Negative Interest Rate Policy',
    summary: 'In a historic shift, the Bank of Japan raised rates for the first time since 2007, exiting negative rate territory. The yen surges as BoJ signals confidence in Japan\'s reflation.',
    source_name: 'Bloomberg', published_at: hoursAgo(16),
    category: 'monetary_policy', lat: 35.6762, lng: 139.6503,
    location_name: 'Tokyo', severity: 5, is_analyzed: true,
    analysis: {
      id: 'a-005', event_id: 'demo-005', analyzed_at: now,
      sentiment: 'volatile', overall_confidence: 0.86,
      embedding_model: 'all-MiniLM-L6-v2',
      rag_context_count: 5,
      finbert_sentiment: { sentiment: 'bearish', bullish_prob: 0.09, bearish_prob: 0.74, neutral_prob: 0.17, confidence: 0.74, source: 'finbert' as const },
      related_themes: ['Yen Carry Trade Unwind', 'Japan Reflation', 'Global Yield Impact'],
      connected_regions: ['Asia', 'North America', 'Europe'],
      consequences_1d: [
        { description: 'Yen surges as 20-year carry trade begins unwinding', affected_asset: 'USD/JPY', direction: 'down', magnitude: 'high', probability: 0.90 },
        { description: 'JGB yields rise sharply as BoJ anchoring removed', affected_asset: 'Japan 10Y JGB', direction: 'up', magnitude: 'high', probability: 0.88 },
        { description: 'Nikkei 225 falls as stronger yen hurts exporters', affected_asset: 'Nikkei 225', direction: 'down', magnitude: 'high', probability: 0.84 },
      ],
      consequences_3d: [
        { description: 'Global equity volatility spikes as carry trade unwinds fund redemptions', affected_asset: 'VIX', direction: 'up', magnitude: 'high', probability: 0.80 },
        { description: 'US Treasuries see selling as Japanese investors repatriate capital', affected_asset: '10Y Treasury', direction: 'up', magnitude: 'medium', probability: 0.74 },
      ],
      consequences_7d: [
        { description: 'Cross-asset repricing as USD/JPY finds new equilibrium', affected_asset: 'G10 FX Basket', direction: 'volatile', magnitude: 'high', probability: 0.82 },
        { description: 'Japanese bank stocks rally on improved NIM expectations', affected_asset: 'Japan Banking ETF', direction: 'up', magnitude: 'high', probability: 0.85 },
      ],
      affected_markets: [
        { market: 'USD/JPY', region: 'Asia', impact: 'negative', confidence: 0.92 },
        { market: 'Nikkei 225', region: 'Asia', impact: 'negative', confidence: 0.86 },
        { market: 'US Treasuries', region: 'North America', impact: 'negative', confidence: 0.75 },
        { market: 'Global Equities', region: 'Global', impact: 'negative', confidence: 0.78 },
        { market: 'Japan Banks', region: 'Asia', impact: 'positive', confidence: 0.88 },
      ],
    },
  },
  {
    id: 'demo-006',
    title: 'US Imposes 100% Tariffs on Chinese Electric Vehicles',
    summary: 'Biden administration announces sweeping 100% tariffs on Chinese EVs, 50% on semiconductors, 25% on solar panels. China vows retaliation on US agriculture and aerospace.',
    source_name: 'WSJ', published_at: hoursAgo(20),
    category: 'trade', lat: 38.8951, lng: -77.0364,
    location_name: 'Washington D.C.', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-006', event_id: 'demo-006', analyzed_at: now,
      sentiment: 'volatile', overall_confidence: 0.74,
      related_themes: ['Trade War', 'Deglobalization', 'EV Supply Chain'],
      connected_regions: ['North America', 'Asia', 'Southeast Asia'],
      consequences_1d: [
        { description: 'Chinese EV and solar stocks plunge on US market closure', affected_asset: 'BYD / NIO / XPEV', direction: 'down', magnitude: 'high', probability: 0.90 },
        { description: 'US domestic EV makers rally on competitive advantage', affected_asset: 'Tesla / GM / Ford', direction: 'up', magnitude: 'medium', probability: 0.78 },
      ],
      consequences_3d: [
        { description: 'Yuan weakens as trade war escalation fears build', affected_asset: 'USD/CNY', direction: 'up', magnitude: 'medium', probability: 0.75 },
        { description: 'US agricultural exporters face China retaliation risk', affected_asset: 'Soybeans / Corn Futures', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      consequences_7d: [
        { description: 'Vietnam and Mexico benefit as supply chain redirection accelerates', affected_asset: 'VN-Index / Mexico ETF', direction: 'up', magnitude: 'medium', probability: 0.72 },
        { description: 'Inflation impact: EV price floor raised for US consumers', affected_asset: 'US CPI Components', direction: 'up', magnitude: 'low', probability: 0.68 },
      ],
      affected_markets: [
        { market: 'Chinese Tech/EV', region: 'Asia', impact: 'negative', confidence: 0.92 },
        { market: 'US Domestic EV', region: 'North America', impact: 'positive', confidence: 0.80 },
        { market: 'USD/CNY', region: 'Asia', impact: 'negative', confidence: 0.76 },
        { market: 'EM Supply Chain', region: 'Southeast Asia', impact: 'positive', confidence: 0.70 },
      ],
    },
  },
  {
    id: 'demo-007',
    title: 'UK Gilt Yields Spike as Stagflation Fears Return',
    summary: 'UK 10-year gilt yields surged to 4.7% after hotter-than-expected wage growth. Bank of England faces impossible dilemma: cut to support growth, or hold to fight inflation.',
    source_name: 'FT', published_at: hoursAgo(24),
    category: 'monetary_policy', lat: 51.5074, lng: -0.1278,
    location_name: 'London', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-007', event_id: 'demo-007', analyzed_at: now,
      sentiment: 'bearish', overall_confidence: 0.73,
      related_themes: ['Stagflation', 'BoE Dilemma', 'UK Fiscal Risk'],
      connected_regions: ['Europe', 'North America'],
      consequences_1d: [
        { description: 'UK gilts sell off sharply as stagflation premium rises', affected_asset: 'UK 10Y Gilt', direction: 'up', magnitude: 'high', probability: 0.87 },
        { description: 'GBP/USD falls as growth/inflation trade-off deteriorates', affected_asset: 'GBP/USD', direction: 'down', magnitude: 'medium', probability: 0.78 },
      ],
      consequences_3d: [
        { description: 'UK mortgage market reprices upward on higher gilt yields', affected_asset: 'UK Housing Market', direction: 'down', magnitude: 'medium', probability: 0.80 },
        { description: 'FTSE 100 underperforms European peers on UK risk premium', affected_asset: 'FTSE 100', direction: 'down', magnitude: 'medium', probability: 0.72 },
      ],
      consequences_7d: [
        { description: 'BoE forced into hawkish hold, recession risk rises', affected_asset: 'UK GDP Estimates', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      affected_markets: [
        { market: 'UK Gilts', region: 'Europe', impact: 'negative', confidence: 0.88 },
        { market: 'GBP/USD', region: 'Europe', impact: 'negative', confidence: 0.80 },
        { market: 'FTSE 100', region: 'Europe', impact: 'negative', confidence: 0.74 },
      ],
    },
  },
  {
    id: 'demo-009',
    title: 'Brent Crude Breaks $100 as Red Sea Shipping Disrupted',
    summary: 'Brent crude surpassed $100/bbl for the first time in two years as Iran-linked attacks on Red Sea shipping lanes diverted 20% of global container traffic around the Cape of Good Hope.',
    source_name: 'Bloomberg', published_at: hoursAgo(32),
    category: 'geopolitical', lat: 27.5, lng: 36.0,
    location_name: 'Red Sea', severity: 5, is_analyzed: true,
    analysis: {
      id: 'a-009', event_id: 'demo-009', analyzed_at: now,
      sentiment: 'bearish', overall_confidence: 0.81,
      related_themes: ['Shipping Disruption', 'Energy Supply', 'Supply Chain'],
      connected_regions: ['Middle East', 'Europe', 'Asia'],
      consequences_1d: [
        { description: 'Brent crude spikes as Middle East risk premium priced in', affected_asset: 'Brent Crude', direction: 'up', magnitude: 'high', probability: 0.90 },
        { description: 'Shipping rates surge 40% on Red Sea avoidance', affected_asset: 'Baltic Dry Index', direction: 'up', magnitude: 'high', probability: 0.88 },
        { description: 'Gold and safe-haven assets rally on geopolitical fear', affected_asset: 'Gold (XAU)', direction: 'up', magnitude: 'medium', probability: 0.85 },
      ],
      consequences_3d: [
        { description: 'European manufacturers face input cost spike from longer supply routes', affected_asset: 'European Industrials', direction: 'down', magnitude: 'medium', probability: 0.74 },
        { description: 'Defense stocks rally on escalation concerns', affected_asset: 'Defense Sector ETF', direction: 'up', magnitude: 'medium', probability: 0.82 },
      ],
      consequences_7d: [
        { description: 'Global inflation expectations tick up on energy + shipping', affected_asset: 'Global CPI Expectations', direction: 'up', magnitude: 'medium', probability: 0.76 },
        { description: 'Suez-dependent emerging markets face tourism/trade hit', affected_asset: 'Egypt EGP / Jordan', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      affected_markets: [
        { market: 'Oil Markets', region: 'Global', impact: 'positive', confidence: 0.92 },
        { market: 'Gold', region: 'Global', impact: 'positive', confidence: 0.86 },
        { market: 'Shipping / Freight', region: 'Global', impact: 'positive', confidence: 0.90 },
        { market: 'European Equities', region: 'Europe', impact: 'negative', confidence: 0.76 },
      ],
    },
  },
  {
    id: 'demo-010',
    title: 'TSMC Warns of AI Chip Supply Constraints Through 2026',
    summary: 'TSMC CEO flagged critical constraints on CoWoS advanced packaging capacity as hyperscaler AI chip demand from Nvidia, AMD and Google outpaces production by 40%. Prices to rise 15-25%.',
    source_name: 'Bloomberg', published_at: hoursAgo(36),
    category: 'trade', lat: 25.0330, lng: 121.5654,
    location_name: 'Taipei', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-010', event_id: 'demo-010', analyzed_at: now,
      sentiment: 'volatile', overall_confidence: 0.77,
      related_themes: ['AI Infrastructure', 'Semiconductor Supply', 'Tech Capex'],
      connected_regions: ['Asia', 'North America'],
      consequences_1d: [
        { description: 'Nvidia and AMD rally as pricing power confirmed', affected_asset: 'NVDA / AMD', direction: 'up', magnitude: 'high', probability: 0.88 },
        { description: 'TSMC shares rise on premium pricing outlook', affected_asset: 'TSM', direction: 'up', magnitude: 'medium', probability: 0.82 },
      ],
      consequences_3d: [
        { description: 'Cloud hyperscalers sell off on higher AI capex outlook', affected_asset: 'MSFT / GOOGL / AMZN', direction: 'down', magnitude: 'medium', probability: 0.70 },
        { description: 'Taiwan geopolitical risk premium rises on strategic asset awareness', affected_asset: 'TWD / Taiwan ETF', direction: 'volatile', magnitude: 'medium', probability: 0.65 },
      ],
      consequences_7d: [
        { description: 'Samsung and Intel benefit from increased TSMC lead time pressure', affected_asset: 'Samsung / Intel', direction: 'up', magnitude: 'medium', probability: 0.68 },
        { description: 'AI infrastructure spend estimate revisions boost semiconductor index', affected_asset: 'SOXX Semiconductor ETF', direction: 'up', magnitude: 'medium', probability: 0.74 },
      ],
      affected_markets: [
        { market: 'Semiconductor Stocks', region: 'Global', impact: 'positive', confidence: 0.86 },
        { market: 'Cloud Hyperscalers', region: 'North America', impact: 'negative', confidence: 0.72 },
        { market: 'Taiwan Markets', region: 'Asia', impact: 'volatile', confidence: 0.68 },
      ],
    },
  },
  {
    id: 'demo-014',
    title: 'IMF Cuts Global Growth Forecast to 2.8%, Warns of Fragmentation',
    summary: 'The IMF lowered its 2024 global growth forecast to 2.8% from 3.1%, warning that geopolitical fragmentation, elevated debt, and persistent inflation are creating structural headwinds.',
    source_name: 'FT', published_at: hoursAgo(52),
    category: 'markets', lat: 38.8951, lng: -77.0364,
    location_name: 'Washington D.C.', severity: 4, is_analyzed: true,
    analysis: {
      id: 'a-014', event_id: 'demo-014', analyzed_at: now,
      sentiment: 'bearish', overall_confidence: 0.72,
      related_themes: ['Global Growth', 'Deglobalization', 'Debt Dynamics'],
      connected_regions: ['Global', 'Emerging Markets'],
      consequences_1d: [
        { description: 'Global equities edge lower on growth downgrade news', affected_asset: 'MSCI World', direction: 'down', magnitude: 'low', probability: 0.72 },
        { description: 'EM sovereign bonds widen on growth/debt concern', affected_asset: 'EM Sovereign Debt', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      consequences_3d: [
        { description: 'Commodity cycle expectations reset lower on demand revision', affected_asset: 'Bloomberg Commodity Index', direction: 'down', magnitude: 'medium', probability: 0.68 },
      ],
      consequences_7d: [
        { description: 'Capital flows favor US assets as global safe haven premium rises', affected_asset: 'USD / US Treasuries', direction: 'up', magnitude: 'medium', probability: 0.74 },
        { description: 'Fiscal consolidation pressure increases on indebted EM sovereigns', affected_asset: 'EM High-Yield Debt', direction: 'down', magnitude: 'medium', probability: 0.70 },
      ],
      affected_markets: [
        { market: 'Global Equities', region: 'Global', impact: 'negative', confidence: 0.74 },
        { market: 'EM Debt', region: 'Emerging Markets', impact: 'negative', confidence: 0.78 },
        { market: 'USD', region: 'North America', impact: 'positive', confidence: 0.72 },
        { market: 'Commodities', region: 'Global', impact: 'negative', confidence: 0.68 },
      ],
    },
  },
]

export const MOCK_ARCS: GlobeArc[] = [
  // Fed pause ↔ BOJ rate hike (both monetary policy, global impact)
  { id: 'arc-1', source_event_id: 'demo-001', target_event_id: 'demo-005', source_lat: 38.8951, source_lng: -77.0364, target_lat: 35.6762, target_lng: 139.6503, relationship_type: 'correlated', strength: 0.85, category: 'monetary_policy' },
  // Fed pause ↔ UK stagflation (both monetary policy, USD/GBP)
  { id: 'arc-2', source_event_id: 'demo-001', target_event_id: 'demo-007', source_lat: 38.8951, source_lng: -77.0364, target_lat: 51.5074, target_lng: -0.1278, relationship_type: 'correlated', strength: 0.75, category: 'monetary_policy' },
  // OPEC cut ↔ Red Sea disruption (both energy, geopolitical)
  { id: 'arc-3', source_event_id: 'demo-002', target_event_id: 'demo-009', source_lat: 24.6877, source_lng: 46.7219, target_lat: 27.5, target_lng: 36.0, relationship_type: 'causal', strength: 0.88, category: 'energy' },
  // OPEC cut ↔ EU inflation (energy → inflation transmission)
  { id: 'arc-4', source_event_id: 'demo-002', target_event_id: 'demo-004', source_lat: 24.6877, source_lng: 46.7219, target_lat: 50.1109, target_lng: 8.6821, relationship_type: 'causal', strength: 0.82, category: 'energy' },
  // China GDP miss ↔ US-China tariffs (trade war escalation)
  { id: 'arc-5', source_event_id: 'demo-003', target_event_id: 'demo-006', source_lat: 39.9042, source_lng: 116.4074, target_lat: 38.8951, target_lng: -77.0364, relationship_type: 'correlated', strength: 0.80, category: 'trade' },
  // China GDP miss ↔ TSMC shortage (Asia tech supply chain)
  { id: 'arc-6', source_event_id: 'demo-003', target_event_id: 'demo-010', source_lat: 39.9042, source_lng: 116.4074, target_lat: 25.0330, target_lng: 121.5654, relationship_type: 'correlated', strength: 0.72, category: 'trade' },
  // EU inflation ↔ UK stagflation (European contagion)
  { id: 'arc-7', source_event_id: 'demo-004', target_event_id: 'demo-007', source_lat: 50.1109, source_lng: 8.6821, target_lat: 51.5074, target_lng: -0.1278, relationship_type: 'causal', strength: 0.78, category: 'inflation' },
  // Fed pause ↔ IMF growth cut (US dominates global growth)
  { id: 'arc-8', source_event_id: 'demo-001', target_event_id: 'demo-014', source_lat: 38.8951, source_lng: -77.0364, target_lat: 38.8951, target_lng: -77.0364, relationship_type: 'correlated', strength: 0.70, category: 'markets' },
  // Red Sea ↔ EU inflation (shipping → European input costs)
  { id: 'arc-9', source_event_id: 'demo-009', target_event_id: 'demo-004', source_lat: 27.5, source_lng: 36.0, target_lat: 50.1109, target_lng: 8.6821, relationship_type: 'causal', strength: 0.76, category: 'geopolitical' },
  // BOJ hike ↔ China GDP (Asian macro linkage)
  { id: 'arc-10', source_event_id: 'demo-005', target_event_id: 'demo-003', source_lat: 35.6762, source_lng: 139.6503, target_lat: 39.9042, target_lng: 116.4074, relationship_type: 'correlated', strength: 0.65, category: 'monetary_policy' },
  // US-China tariffs ↔ TSMC (tech trade war)
  { id: 'arc-11', source_event_id: 'demo-006', target_event_id: 'demo-010', source_lat: 38.8951, source_lng: -77.0364, target_lat: 25.0330, target_lng: 121.5654, relationship_type: 'causal', strength: 0.84, category: 'trade' },
  // IMF forecast ↔ China GDP (growth linkage)
  { id: 'arc-12', source_event_id: 'demo-014', target_event_id: 'demo-003', source_lat: 38.8951, source_lng: -77.0364, target_lat: 39.9042, target_lng: 116.4074, relationship_type: 'correlated', strength: 0.74, category: 'markets' },
]
