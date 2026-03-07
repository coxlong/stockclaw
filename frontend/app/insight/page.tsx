"use client";

import { useState, useMemo } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { StockSearch } from "@/components/StockSearch";
import { TradingViewChart } from "@/components/TradingViewChart";
import { api, AnalyzeResponse } from "@/lib/api";
import { Loader2, TrendingUp, TrendingDown, Minus, BarChart3, Activity, Target, Percent } from "lucide-react";
import { cn } from "@/lib/utils";

// 时间周期选项
const TIME_RANGES = [
  { label: "1月", days: 30 },
  { label: "3月", days: 90 },
  { label: "6月", days: 180 },
  { label: "1年", days: 365 },
  { label: "3年", days: 1095 },
];

// 状态颜色映射
const STATE_COLORS: Record<string, string> = {
  "上升趋势": "bg-green-500",
  "趋势上升": "bg-green-500",
  "上涨": "bg-green-500",
  "uptrend": "bg-green-500",
  "震荡": "bg-yellow-500",
  "盘整": "bg-yellow-500",
  "range_bound": "bg-yellow-500",
  "sideways": "bg-yellow-500",
  "下降趋势": "bg-red-500",
  "趋势下降": "bg-red-500",
  "下跌": "bg-red-500",
  "downtrend": "bg-red-500",
  "风险": "bg-red-500",
  "risk": "bg-red-500",
};

function getStateColor(state: string): string {
  for (const [key, color] of Object.entries(STATE_COLORS)) {
    if (state.includes(key) || key.includes(state)) {
      return color;
    }
  }
  return "bg-gray-500";
}

function getStateIcon(state: string) {
  const color = getStateColor(state);
  if (color.includes("green")) return <TrendingUp className="h-5 w-5 text-green-500" />;
  if (color.includes("red")) return <TrendingDown className="h-5 w-5 text-red-500" />;
  return <Minus className="h-5 w-5 text-yellow-500" />;
}

export default function InsightPage() {
  const [symbol, setSymbol] = useState("");
  const [dataType, setDataType] = useState<"stock" | "index">("stock");
  const [loading, setLoading] = useState(false);
  const [analysis, setAnalysis] = useState<AnalyzeResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedRange, setSelectedRange] = useState<string | null>("1年");

  // Calculate date range
  const getDateRange = (days: number) => {
    const end = new Date();
    const start = new Date();
    start.setDate(start.getDate() - days);
    return {
      start: start.toISOString().split("T")[0],
      end: end.toISOString().split("T")[0],
    };
  };

  const handleAnalyze = async (days?: number) => {
    if (!symbol) return;

    setLoading(true);
    setError(null);

    try {
      const dates = days ? getDateRange(days) : getDateRange(365);
      const result = await api.analyzeStock({
        symbol,
        start_date: dates.start,
        end_date: dates.end,
      });
      setAnalysis(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "分析失败");
    } finally {
      setLoading(false);
    }
  };

  const handleRangeSelect = (days: number, label: string) => {
    setSelectedRange(label);
    handleAnalyze(days);
  };

  // Format volume
  const formatVolume = (volume: number) => {
    if (volume >= 100000000) {
      return `${(volume / 100000000).toFixed(2)}亿`;
    }
    if (volume >= 10000) {
      return `${(volume / 10000).toFixed(2)}万`;
    }
    return volume.toString();
  };

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div>
        <h1 className="text-3xl font-bold">市场洞察</h1>
        <p className="text-muted-foreground">查看股票数据、市场状态和智能分析</p>
      </div>

      {/* 搜索区域 */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle>股票搜索</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* 类型选择 */}
          <Tabs value={dataType} onValueChange={(v) => {
            setDataType(v as "stock" | "index");
            setSymbol("");
            setAnalysis(null);
          }}>
            <TabsList className="grid w-full max-w-[200px] grid-cols-2">
              <TabsTrigger value="stock">股票</TabsTrigger>
              <TabsTrigger value="index">指数</TabsTrigger>
            </TabsList>
          </Tabs>

          {/* 股票代码输入 */}
          <div className="space-y-2">
            <Label>股票代码</Label>
            <StockSearch
              value={symbol}
              onChange={setSymbol}
              dataType={dataType}
              placeholder={dataType === "stock" ? "输入股票代码或名称，如：000001" : "输入指数代码，如：000001"}
            />
          </div>

          {/* 快速时间选择 */}
          <div className="space-y-2">
            <Label>时间范围</Label>
            <div className="flex flex-wrap gap-2">
              {TIME_RANGES.map((range) => (
                <Button
                  key={range.label}
                  variant={selectedRange === range.label ? "default" : "outline"}
                  size="sm"
                  onClick={() => handleRangeSelect(range.days, range.label)}
                  disabled={loading || !symbol}
                >
                  {range.label}
                </Button>
              ))}
            </div>
          </div>

          {error && (
            <div className="rounded-lg bg-destructive/10 p-3 text-sm text-destructive">
              {error}
            </div>
          )}
        </CardContent>
      </Card>

      {/* 分析结果 */}
      {loading && (
        <div className="flex h-64 items-center justify-center">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
          <span className="ml-2 text-muted-foreground">分析中...</span>
        </div>
      )}

      {analysis && !loading && (
        <div className="space-y-6">
          {/* 核心指标卡片 */}
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {/* 最新价 */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">最新价</CardTitle>
                <BarChart3 className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {analysis.stats.latest_price?.toFixed(2)}
                </div>
                <div className={cn(
                  "flex items-center text-xs",
                  (analysis.stats.change_percent || 0) >= 0 ? "text-green-600" : "text-red-600"
                )}>
                  {(analysis.stats.change_percent || 0) >= 0 ? (
                    <TrendingUp className="mr-1 h-3 w-3" />
                  ) : (
                    <TrendingDown className="mr-1 h-3 w-3" />
                  )}
                  {analysis.stats.change_percent && analysis.stats.change_percent >= 0 ? "+" : ""}
                  {analysis.stats.change_percent?.toFixed(2)}%
                </div>
              </CardContent>
            </Card>

            {/* 市场状态 */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">市场状态</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-2">
                  <div className={cn("h-3 w-3 rounded-full", getStateColor(analysis.dominant_state))} />
                  <span className="text-2xl font-bold">{analysis.dominant_state}</span>
                </div>
                <div className="text-xs text-muted-foreground">
                  置信度: {(analysis.confidence * 100).toFixed(1)}%
                </div>
              </CardContent>
            </Card>

            {/* 推荐仓位 */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">推荐仓位</CardTitle>
                <Target className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className={cn(
                  "text-2xl font-bold",
                  analysis.recommended_position >= 60 ? "text-green-600" :
                    analysis.recommended_position >= 30 ? "text-yellow-600" : "text-red-600"
                )}>
                  {analysis.recommended_position}%
                </div>
                <div className="text-xs text-muted-foreground">
                  基于当前市场状态
                </div>
              </CardContent>
            </Card>

            {/* 波动率 */}
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">年化波动率</CardTitle>
                <Percent className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {analysis.stats.volatility?.toFixed(2)}%
                </div>
                <div className="text-xs text-muted-foreground">
                  基于日收益率
                </div>
              </CardContent>
            </Card>
          </div>

          {/* 状态概率分布 */}
          <Card>
            <CardHeader>
              <CardTitle>市场状态概率分布</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="flex flex-wrap gap-4">
                {Object.entries(analysis.state_probabilities).map(([state, prob]) => (
                  <div key={state} className="flex items-center gap-2">
                    <div className={cn("h-3 w-3 rounded-full", getStateColor(state))} />
                    <span className="text-sm font-medium">{state}:</span>
                    <span className="text-sm">{(prob * 100).toFixed(1)}%</span>
                    <div className="h-2 w-24 rounded-full bg-muted">
                      <div
                        className={cn("h-full rounded-full", getStateColor(state))}
                        style={{ width: `${prob * 100}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* K线图 */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle className="flex items-center gap-2">
                  {analysis.symbol}
                  <Badge variant="secondary">{analysis.data.length} 个交易日</Badge>
                </CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <TradingViewChart data={analysis.data} symbol={analysis.symbol} height={450} />
            </CardContent>
          </Card>

          {/* 统计数据 */}
          <div className="grid gap-4 md:grid-cols-3">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">价格区间</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-lg font-semibold">
                  {analysis.stats.low?.toFixed(2)} - {analysis.stats.high?.toFixed(2)}
                </div>
                <p className="text-xs text-muted-foreground">最低价 / 最高价</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">平均成交量</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-lg font-semibold">
                  {formatVolume(analysis.stats.avg_volume || 0)}
                </div>
                <p className="text-xs text-muted-foreground">手</p>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium">数据区间</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-lg font-semibold">
                  {analysis.start_date} 至 {analysis.end_date}
                </div>
                <p className="text-xs text-muted-foreground">分析时间段</p>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </div>
  );
}
