"use client";

import { useEffect, useRef, useState } from "react";
import { createChart, CandlestickSeries, HistogramSeries, type CandlestickData, type HistogramData } from "lightweight-charts";
import { OHLCVData } from "@/lib/api";

interface TradingViewChartProps {
  data: OHLCVData[];
  symbol: string;
  height?: number;
}

export function TradingViewChart({ data, symbol, height = 500 }: TradingViewChartProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    if (!chartContainerRef.current || data.length === 0) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { color: "transparent" },
        textColor: "#d1d4dc",
      },
      grid: {
        vertLines: { color: "#2a2e39" },
        horzLines: { color: "#2a2e39" },
      },
      crosshair: {
        mode: 1,
        vertLine: {
          color: "#758696",
          labelBackgroundColor: "#758696",
        },
        horzLine: {
          color: "#758696",
          labelBackgroundColor: "#758696",
        },
      },
      rightPriceScale: {
        borderColor: "#2a2e39",
      },
      timeScale: {
        borderColor: "#2a2e39",
        timeVisible: true,
        secondsVisible: false,
      },
      handleScroll: {
        vertTouchDrag: false,
      },
    });

    // 添加K线系列
    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: "#26a69a",
      downColor: "#ef5350",
      borderVisible: false,
      wickUpColor: "#26a69a",
      wickDownColor: "#ef5350",
    });

    // 添加成交量系列（在底部）
    const volumeSeries = chart.addSeries(HistogramSeries, {
      color: "#26a69a",
      priceFormat: {
        type: "volume",
      },
      priceScaleId: "",
    });

    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    });

    // 转换数据
    const candleData: CandlestickData[] = data.map((d) => ({
      time: d.date,
      open: d.open,
      high: d.high,
      low: d.low,
      close: d.close,
    }));

    const volumeData: HistogramData[] = data.map((d) => ({
      time: d.date,
      value: d.volume,
      color: d.close >= d.open ? "#26a69a" : "#ef5350",
    }));

    candlestickSeries.setData(candleData);
    volumeSeries.setData(volumeData);

    // 自适应时间范围
    chart.timeScale().fitContent();

    // 响应式调整
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
          height: height,
        });
      }
    };

    handleResize();
    window.addEventListener("resize", handleResize);
    setIsReady(true);

    return () => {
      window.removeEventListener("resize", handleResize);
      chart.remove();
    };
  }, [data, height]);

  return (
    <div className="relative">
      <div
        ref={chartContainerRef}
        className="w-full rounded-lg"
        style={{ height: `${height}px` }}
      />
      {!isReady && (
        <div className="absolute inset-0 flex items-center justify-center bg-background/50">
          <div className="text-muted-foreground">加载图表中...</div>
        </div>
      )}
    </div>
  );
}
