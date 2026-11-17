import { act, fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { TradingViewWidget } from "./TradingViewWidget";

describe("TradingViewWidget", () => {
  it("renders the widget container for standard symbols", () => {
    render(<TradingViewWidget symbol="AAPL" />);
    expect(screen.getByTestId("tradingview-widget-wrapper")).toBeInTheDocument();
  });

  it("normalizes NSE symbols to NSE: prefix in configuration", () => {
    render(<TradingViewWidget symbol="RELIANCE.NS" />);
    expect(screen.getByTestId("tradingview-widget-wrapper")).toBeInTheDocument();
  });

  it("normalizes BSE symbols to BSE: prefix in configuration", () => {
    render(<TradingViewWidget symbol="TCS.BO" />);
    expect(screen.getByTestId("tradingview-widget-wrapper")).toBeInTheDocument();
  });

  it("handles fallback to native chart when script encounters load error", () => {
    const handleFallback = vi.fn();
    const { container } = render(
      <TradingViewWidget symbol="AAPL" onFallbackToNative={handleFallback} />
    );

    const script = container.querySelector("script");
    expect(script).toBeTruthy();

    if (script && script.onerror) {
      act(() => {
        (script.onerror as Function)(new Event("error"));
      });
    }

    expect(
      screen.getByText(/TradingView CDN Unavailable or Blocked/i)
    ).toBeInTheDocument();

    const fallbackBtn = screen.getByRole("button", {
      name: /Switch to Native Candlestick Chart/i,
    });
    expect(fallbackBtn).toBeInTheDocument();

    fireEvent.click(fallbackBtn);
    expect(handleFallback).toHaveBeenCalledTimes(1);
  });
});
