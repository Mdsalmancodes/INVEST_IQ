import { screen, fireEvent, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import React from "react";
import DashboardPage from "./page";
import { renderWithQueryClient } from "../../features/portfolio/test-utils";

// Mock lightweight-charts
const addSeriesMock = vi.fn(() => ({
  setData: vi.fn(),
  applyOptions: vi.fn(),
}));
const removeMock = vi.fn();
const applyOptionsMock = vi.fn();
const fitContentMock = vi.fn();
const subscribeCrosshairMoveMock = vi.fn();
const unsubscribeCrosshairMoveMock = vi.fn();

vi.mock("lightweight-charts", () => ({
  createChart: vi.fn(() => ({
    addSeries: addSeriesMock,
    remove: removeMock,
    applyOptions: applyOptionsMock,
    timeScale: () => ({
      fitContent: fitContentMock,
      applyOptions: applyOptionsMock,
    }),
    priceScale: () => ({
      applyOptions: applyOptionsMock,
    }),
    subscribeCrosshairMove: subscribeCrosshairMoveMock,
    unsubscribeCrosshairMove: unsubscribeCrosshairMoveMock,
  })),
  CandlestickSeries: "CandlestickSeries",
  LineSeries: "LineSeries",
  HistogramSeries: "HistogramSeries",
  AreaSeries: "AreaSeries",
  CrosshairMode: { Normal: 0, Magnet: 1, Hidden: 2, MagnetOHLC: 3 },
  LineStyle: { Solid: 0, Dotted: 1, Dashed: 2, LargeDashed: 3, SparseDotted: 4 },
  ColorType: { Solid: "solid" },
}));

// Mock auth store
vi.mock("../../store/auth-store", () => ({
  useAuthStore: (selector?: (state: unknown) => unknown) =>
    selector
      ? selector({
          user: { userId: "usr-invest-iq", role: "INVESTOR" },
          isAuthenticated: true,
          accessToken: "mock-jwt-token",
        })
      : {
          user: { userId: "usr-invest-iq", role: "INVESTOR" },
          isAuthenticated: true,
          accessToken: "mock-jwt-token",
        },
}));

// Mock market status and price hooks
vi.mock("../../features/market-data/hooks/useMarketData", () => ({
  useMarketStatus: () => ({
    data: { is_open: true, session: "regular", exchange: "NSE" },
    isLoading: false,
  }),
  useCurrentPrice: (symbol?: string) => ({
    data: {
      symbol: symbol || "RELIANCE.NS",
      price: symbol?.includes("TCS") ? "2498.50" : "1320.00",
      previous_close: symbol?.includes("TCS") ? "2495.70" : "1313.40",
      daily_change: symbol?.includes("TCS") ? "2.80" : "6.60",
      daily_change_pct: symbol?.includes("TCS") ? "0.12" : "0.50",
      source: "yfinance",
      is_stale_fallback: false,
      currency: "INR",
    },
    isLoading: false,
  }),
  useOhlcvBars: () => ({
    data: {
      symbol: "RELIANCE.NS",
      interval: "1d",
      bars: [],
    },
    isLoading: false,
  }),
  useInstrumentCatalog: () => ({
    data: {
      ai_registry_available: true,
      items: [
        {
          symbol: "RELIANCE.NS",
          name: "Reliance Industries Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "TCS.NS",
          name: "Tata Consultancy Services Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "HDFCBANK.NS",
          name: "HDFC Bank Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "INFY.NS",
          name: "Infosys Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "ICICIBANK.NS",
          name: "ICICI Bank Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "LT.NS",
          name: "Larsen & Toubro Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "SBIN.NS",
          name: "State Bank of India",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "WIPRO.NS",
          name: "Wipro Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
        },
        {
          symbol: "ITC.NS",
          name: "ITC Limited",
          exchange: "NSE",
          currency: "INR",
          asset_type: "equity",
          is_ai_ready: true,
          active_families: ["arima", "lstm", "prophet", "random_forest", "xgboost"],
          active_price_models_count: 4,
          ensemble_status: "full",
          logo_url: "/api/v1/instruments/symbols/itc-logo.svg",
          logo_status: "verified",
          logo_bg: "bg-white",
          logo_padding: "p-1",
        },
      ],
    },
    isLoading: false,
  }),
}));

// Mock AI recommendation hook
vi.mock("../../features/ai/hooks/useAi", () => ({
  useRecommendation: (symbol: string) => ({
    data: {
      symbol: symbol || "RELIANCE.NS",
      verdict: "buy",
      confidence: 0.885,
      price_forecast: 1335.0,
      price_forecast_7d: 1365.0,
      price_forecast_30d: 1420.0,
      sentiment_score: 0.74,
      data_quality: "full",
      contributing_models: ["lstm", "arima", "random_forest", "xgboost"],
      explainability: {
        top_contributions: [
          { name: "RSI (14-Day)", value: 0.142, direction: "positive" },
          { name: "FinBERT Sentiment", value: 0.098, direction: "positive" },
        ],
        base_value: 1310.0,
        method: "TreeSHAP",
        reasoning: "Ensemble consensus strong",
      },
      member_signals: [],
      excluded_models: [],
    },
    isLoading: false,
  }),
}));

// Mock portfolio API and hooks
vi.mock("../../features/portfolio/hooks/usePortfolios", () => ({
  usePortfolios: () => ({
    data: {
      items: [
        {
          id: "port-1",
          name: "Flagship Quantitative Fund",
          user_id: "usr-invest-iq",
          base_currency: "INR",
          is_paper: false,
          created_at: "2026-01-01T00:00:00Z",
          updated_at: "2026-11-08T00:00:00Z",
        },
      ],
      total_count: 1,
      page: 1,
      page_size: 10,
    },
    isLoading: false,
  }),
}));

vi.mock("../../lib/portfolio-api", () => ({
  portfolioApi: {
    getSummary: vi.fn().mockResolvedValue({
      portfolio_id: "port-1",
      total_investment: "1380000.00",
      total_current_value: "1625480.00",
      total_unrealized_pnl: "245480.00",
      total_unrealized_pnl_pct: "17.78",
      total_realized_pnl: "42000.00",
      cash_balance: "185000.00",
      holdings_count: 5,
      last_updated: "2026-11-08T15:30:00Z",
      holdings: [
        {
          instrument_id: "inst-1",
          symbol: "RELIANCE.NS",
          quantity: "500",
          average_buy_price: "1180.00",
          current_price: "1320.00",
          current_value: "660000.00",
          unrealized_pnl: "70000.00",
          unrealized_pnl_pct: "11.86",
          portfolio_share_pct: "40.6",
        },
      ],
    }),
  },
}));

// Mock watchlists hooks
vi.mock("../../features/watchlist/hooks/useWatchlists", () => ({
  useWatchlists: () => ({
    data: {
      items: [
        {
          id: "wl-1",
          name: "Core NIFTY 50",
          is_default: true,
          item_count: 2,
        },
      ],
    },
    isLoading: false,
  }),
  useWatchlist: (watchlistId: string) => ({
    data: {
      id: watchlistId || "wl-1",
      name: "Core NIFTY 50",
      user_id: "usr-invest-iq",
      is_default: true,
      items: [
        {
          id: "item-1",
          instrument_id: "inst-1",
          symbol: "RELIANCE.NS",
          position: 1,
          is_pinned: true,
          added_at: "2026-01-01T00:00:00Z",
          quote: {
            price: "1320.00",
            previous_close: "1313.40",
            daily_change: "6.60",
            daily_change_pct: "0.50",
            source: "NSE",
            is_delayed: false,
            last_updated: "2026-11-08T15:30:00Z",
            error: null,
          },
        },
        {
          id: "item-2",
          instrument_id: "inst-2",
          symbol: "TCS.NS",
          position: 2,
          is_pinned: false,
          added_at: "2026-01-01T00:00:00Z",
          quote: {
            price: "2498.50",
            previous_close: "2495.70",
            daily_change: "2.80",
            daily_change_pct: "0.12",
            source: "NSE",
            is_delayed: false,
            last_updated: "2026-11-08T15:30:00Z",
            error: null,
          },
        },
      ],
      created_at: "2026-01-01T00:00:00Z",
      updated_at: "2026-11-08T00:00:00Z",
      market_status: "open",
    },
  }),
}));

// Mock alerts and notifications hooks
vi.mock("../../features/alerts/hooks/useAlerts", () => ({
  useAlerts: () => ({
    data: {
      items: [
        {
          id: "alt-1",
          symbol: "RELIANCE.NS",
          condition_type: "price_below",
          threshold: "1300.00",
          is_active: true,
        },
      ],
    },
  }),
}));

vi.mock("../../features/notifications/hooks/useNotifications", () => ({
  useNotifications: () => ({
    data: {
      items: [
        {
          id: "notif-1",
          title: "AI Engine Retrain Completed",
          body: "Hybrid Decision Engine weights recalibrated (v2.7.0).",
          is_read: false,
          created_at: "2026-11-08T15:00:00Z",
        },
      ],
    },
  }),
}));

describe("INVEST IQ Ultimate Premium Dashboard Page V2", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("renders the master dashboard shell and primary telemetry containers", () => {
    renderWithQueryClient(<DashboardPage />);
    expect(screen.getByTestId("invest-iq-dashboard")).toBeInTheDocument();
    expect(screen.getByTestId("dashboard-header")).toBeInTheDocument();
    expect(screen.getByTestId("interactive-terminal-chart")).toBeInTheDocument();
    expect(screen.getByTestId("ai-intelligence-snapshot")).toBeInTheDocument();
    expect(screen.getByTestId("portfolio-intelligence-snapshot")).toBeInTheDocument();
    expect(screen.getByTestId("watchlist-preview-section")).toBeInTheDocument();
    expect(screen.getByTestId("market-movers-section")).toBeInTheDocument();
    expect(screen.getByTestId("alerts-activity-section")).toBeInTheDocument();
    expect(screen.getByTestId("financial-intelligence-footer")).toBeInTheDocument();
  });

  it("displays the 4 verified benchmark indices in the market overview bar with proper research label", () => {
    renderWithQueryClient(<DashboardPage />);
    expect(screen.getByText("NIFTY 50")).toBeInTheDocument();
    expect(screen.getByText("SENSEX")).toBeInTheDocument();
    expect(screen.getByText("BANK NIFTY")).toBeInTheDocument();
    expect(screen.getByText("IIQ COMPOSITE")).toBeInTheDocument();
  });

  it("renders default active stock RELIANCE with verified price ₹1,320.00 and switches to TCS on user selection", async () => {
    renderWithQueryClient(<DashboardPage />);

    // Default stock should be RELIANCE
    expect(screen.getAllByText(/RELIANCE/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/₹1,320.00/i).length).toBeGreaterThan(0);

    // Switch to TCS via stock pill button
    const tcsButton = screen.getByRole("button", { name: /Select Tata Consultancy Services/i });
    fireEvent.click(tcsButton);

    await waitFor(() => {
      expect(screen.getAllByText(/₹2,498.50/i).length).toBeGreaterThan(0);
    });
  });

  it("displays WIPRO (Wipro Limited, NSE, INR) and links directly to its analysis pages", async () => {
    renderWithQueryClient(<DashboardPage />);

    const wiproButton = screen.getByRole("button", { name: /Select Wipro Limited/i });
    expect(wiproButton).toBeInTheDocument();
    fireEvent.click(wiproButton);

    await waitFor(() => {
      expect(screen.getByText("NSE: WIPRO · INR")).toBeInTheDocument();
    });
    expect(screen.getByRole("link", { name: /Full Analysis/i })).toHaveAttribute(
      "href",
      "/markets/WIPRO.NS"
    );
    expect(screen.getByRole("link", { name: /Deep Dive/i })).toHaveAttribute(
      "href",
      "/dashboard/ai?symbol=WIPRO.NS"
    );
  });

  it("dynamically renders newly trained SBIN.NS and LT.NS from the catalog API with links to live analysis", async () => {
    renderWithQueryClient(<DashboardPage />);

    const sbinButton = screen.getByRole("button", { name: /Select State Bank of India/i });
    expect(sbinButton).toBeInTheDocument();
    fireEvent.click(sbinButton);

    await waitFor(() => {
      expect(screen.getByText("NSE: SBIN · INR")).toBeInTheDocument();
    });
    expect(screen.getByRole("link", { name: /Full Analysis/i })).toHaveAttribute(
      "href",
      "/markets/SBIN.NS"
    );
    expect(screen.getByRole("link", { name: /Deep Dive/i })).toHaveAttribute(
      "href",
      "/dashboard/ai?symbol=SBIN.NS"
    );

    const ltButton = screen.getByRole("button", { name: /Select Larsen & Toubro Limited/i });
    expect(ltButton).toBeInTheDocument();
    fireEvent.click(ltButton);

    await waitFor(() => {
      expect(screen.getByText("NSE: LT · INR")).toBeInTheDocument();
    });
    expect(screen.getByRole("link", { name: /Full Analysis/i })).toHaveAttribute(
      "href",
      "/markets/LT.NS"
    );
  });

  it("renders genuine corporate logos for all 9 NSE equities", () => {
    renderWithQueryClient(<DashboardPage />);

    // Check accessible labels on genuine company logo assets
    expect(screen.getAllByLabelText(/Reliance Industries Limited Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/Tata Consultancy Services Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/HDFC Bank Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/Infosys Limited Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/ICICI Bank Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/Hindustan Unilever Limited Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/State Bank of India Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/Larsen & Toubro Limited Official Logo/i).length).toBeGreaterThan(0);
    expect(screen.getAllByLabelText(/Wipro Limited Official Logo/i).length).toBeGreaterThan(0);
  });

  it("renders dynamic backend-resolved ITC.NS logo without static manifest edits and falls back to monogram on load error", () => {
    renderWithQueryClient(<DashboardPage />);

    const itcImg = screen.getAllByAltText("ITC Limited Official Logo")[0] as HTMLImageElement;
    expect(itcImg).toBeInTheDocument();
    expect(itcImg.getAttribute("src")).toContain("/api/v1/instruments/symbols/itc-logo.svg");

    fireEvent.error(itcImg);
    expect(screen.getByLabelText("ITC company badge")).toBeInTheDocument();
  });

  it("supports switching through all 5 timeframe horizons (1D, 1W, 1M, 1Y, ALL)", () => {
    renderWithQueryClient(<DashboardPage />);

    for (const tf of ["1D", "1W", "1M", "1Y", "ALL"]) {
      const tfButton = screen.getByRole("button", { name: tf });
      expect(tfButton).toBeInTheDocument();
      fireEvent.click(tfButton);
    }
  });

  it("supports chart mode toggle between Candlestick and Line mode", () => {
    renderWithQueryClient(<DashboardPage />);

    const lineBtn = screen.getByRole("button", { name: /^line$/i });
    expect(lineBtn).toBeInTheDocument();
    fireEvent.click(lineBtn);

    const candleBtn = screen.getByRole("button", { name: /^candles$/i });
    expect(candleBtn).toBeInTheDocument();
    fireEvent.click(candleBtn);
  });

  it("supports toggling indicator overlays (VOL, SMA-20, EMA-12, BB)", () => {
    renderWithQueryClient(<DashboardPage />);

    const smaBtn = screen.getByRole("button", { name: /SMA-20/i });
    fireEvent.click(smaBtn);

    const emaBtn = screen.getByRole("button", { name: /EMA-12/i });
    fireEvent.click(emaBtn);

    const bbBtn = screen.getByRole("button", { name: /BB/i });
    fireEvent.click(bbBtn);

    const volBtn = screen.getByRole("button", { name: /^VOL$/i });
    fireEvent.click(volBtn);
  });

  it("renders the redesigned AI Intelligence Card with verdict, consensus probability, and model stack", () => {
    renderWithQueryClient(<DashboardPage />);
    expect(screen.getByText("AI Decision Engine")).toBeInTheDocument();
    expect(screen.getByText("BUY")).toBeInTheDocument();
    expect(screen.getByText("Model Agreement Stack")).toBeInTheDocument();
    expect(screen.getByText(/FinBERT News Polarity/i)).toBeInTheDocument();
  });

  it("switches tabs in the Market Movers section between Gainers, Losers, and Most Active", () => {
    renderWithQueryClient(<DashboardPage />);

    const losersTab = screen.getByRole("button", { name: /losers/i });
    fireEvent.click(losersTab);
    expect(screen.getByText("Market Movers & Momentum")).toBeInTheDocument();

    const activeTab = screen.getByRole("button", { name: /most active/i });
    fireEvent.click(activeTab);
    expect(screen.getByText("Market Movers & Momentum")).toBeInTheDocument();
  });

  it("triggers data sync when the refresh action button is clicked", async () => {
    renderWithQueryClient(<DashboardPage />);
    const syncButton = screen.getByRole("button", { name: /refresh telemetry|sync/i });
    expect(syncButton).toBeInTheDocument();

    fireEvent.click(syncButton);
    expect(syncButton).toBeDisabled();

    await waitFor(() => {
      expect(syncButton).not.toBeDisabled();
    });
  });
});
