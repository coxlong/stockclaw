"use client";

import { useState, useMemo } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { api, OHLCVData } from "@/lib/api";
import { Loader2, Download, Calendar, TrendingUp, TrendingDown, BarChart3, Table as TableIcon, CandlestickChart } from "lucide-react";
import { TradingViewChart } from "@/components/TradingViewChart";
import { StockSearch } from "@/components/StockSearch";
import { cn } from "@/lib/utils";

// 时间周期选项
const TIME_RANGES = [
  { label: "1月", days: 30 },
  { label: "3月", days: 90 },
  { label: "6月", days: 180 },
  { label: "1年", days: 365 },
  { label: "3年", days: 1095 },
  { label: "5年", days: 1825 },
];

// 计算涨跌幅
function calculateChange(data: OHLCVData[]) {
  if (data.length < 2) return { change: 0, changePercent: 0 };
  const first = data[0];
  const last = data[data.length - 1];
  const change = last.close - first.close;
  const changePercent = (change / first.close) * 100;
  return { change, changePercent };
}

// 计算统计数据
function calculateStats(data: OHLCVData[]) {
  if (data.length === 0) return null;

  const closes = data.map((d) => d.close);
  const highs = data.map((d) => d.high);
  const lows = data.map((d) => d.low);
  const volumes = data.map((d) => d.volume);

  const maxPrice = Math.max(...highs);
  const minPrice = Math.min(...lows);
  const avgVolume = volumes.reduce((a, b) => a + b, 0) / volumes.length;
  const totalVolume = volumes.reduce((a, b) => a + b, 0);

  // 计算波动率
  const returns = [];
  for (let i = 1; i < closes.length; i++) {
    returns.push((closes[i] - closes[i - 1]) / closes[i - 1]);
  }
  const volatility = returns.length > 0
    ? Math.sqrt(returns.reduce((sq, n) => sq + n * n, 0) / returns.length) * Math.sqrt(252) * 100
    : 0;

  return {
    maxPrice,
    minPrice,
    avgVolume: Math.round(avgVolume),
    totalVolume,
    volatility: volatility.toFixed(2),
  };
}

export default function DataPage() {
  const [symbol, setSymbol] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [dataType, setDataType] = useState<"stock" | "index">("stock");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<OHLCVData[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<"chart" | "table">("chart");
  const [selectedRange, setSelectedRange] = useState<string | null>(null);

  const stats = useMemo(() => calculateStats(data), [data]);
  const { change, changePercent } = useMemo(() => calculateChange(data), [data]);

  const handleFetch = async () => {
    if (!symbol) return;

    setLoading(true);
    setError(null);

    try {
      const response = dataType === "stock"
        ? await api.getStockData(symbol, startDate || undefined, endDate || undefined)
        : await api.getIndexData(symbol, startDate || undefined, endDate || undefined);
      setData(response.data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "获取数据失败");
    } finally {
      setLoading(false);
    }
  };

  const handleRangeSelect = (days: number, label: string) => {
    const end = new Date();
    const start = new Date();
    start.setDate(start.getDate() - days);

    setEndDate(end.toISOString().split("T")[0]);
    setStartDate(start.toISOString().split("T")[0]);
    setSelectedRange(label);
  };

  const downloadCSV = () => {
    if (data.length === 0) return;

    const headers = ["date", "open", "high", "low", "close", "volume"];
    const csvContent = [
      headers.join(","),
      ...data.map((row) =>
        [row.date, row.open, row.high, row.low, row.close, row.volume].join(",")
      ),
    ].join("\n");

    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${symbol}_${dataType}_data.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  const latestData = data.length > 0 ? data[data.length - 1] : null;

  return (
    <div className="space-y-6">
      {/* 页面标题 */}
      <div>
        <h1 className="text-3xl font-bold">数据查询</h1>
        <p className="text-muted-foreground">查询股票和指数历史数据</p>
      </div>

      {/* 搜索区域 */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle>股票搜索</CardTitle>
          <CardDescription>选择股票代码和查询时间范围</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {/* 类型选择 */}
          <Tabs value={dataType} onValueChange={(v) => {
            setDataType(v as "stock" | "index");
            setSymbol("");
            setData([]);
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
            <Label>快速选择</Label>
            <div className="flex flex-wrap gap-2">
              {TIME_RANGES.map((range) => (
                <Button
                  key={range.label}
                  variant={selectedRange === range.label ? "default" : "outline"}
                  size="sm"
                  onClick={() => handleRangeSelect(range.days, range.label)}
                >
                  {range.label}
                </Button>
              ))}
            </div>
          </div>

          {/* 自定义日期 */}
          <div className="grid gap-4 md:grid-cols-2">
            <div className="space-y-2">
              <Label htmlFor="startDate" className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                开始日期
              </Label>
              <Input
                id="startDate"
                type="date"
                value={startDate}
                onChange={(e) => {
                  setStartDate(e.target.value);
                  setSelectedRange(null);
                }}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="endDate" className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                结束日期
              </Label>
              <Input
                id="endDate"
                type="date"
                value={endDate}
                onChange={(e) => {
                  setEndDate(e.target.value);
                  setSelectedRange(null);
                }}
              />
            </div>
          </div>

          {/* 查询按钮 */}
          <Button
            onClick={handleFetch}
            disabled={loading || !symbol}
            className="w-full"
            size="lg"
          >
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                获取中...
              </>
            ) : (
              <>
                <BarChart3 className="mr-2 h-4 w-4" />
                获取数据
              </>
            )}
          </Button>

          {error && (
            <div className="rounded-lg bg-destructive/10 p-3 text-sm text-destructive">
              {error}
            </div>
          )}
        </CardContent>
      </Card>

      {/* 数据显示区域 */}
      {data.length > 0 && latestData && (
        <div className="space-y-6">
          {/* 概览卡片 */}
          <div className="grid gap-4 md:grid-cols-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">最新价</CardTitle>
                <CandlestickChart className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{latestData.close.toFixed(2)}</div>
                <div className={cn(
                  "flex items-center text-xs",
                  change >= 0 ? "text-green-600" : "text-red-600"
                )}>
                  {change >= 0 ? (
                    <TrendingUp className="mr-1 h-3 w-3" />
                  ) : (
                    <TrendingDown className="mr-1 h-3 w-3" />
                  )}
                  {change >= 0 ? "+" : ""}{change.toFixed(2)} ({changePercent >= 0 ? "+" : ""}{changePercent.toFixed(2)}%)
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">成交量</CardTitle>
                <BarChart3 className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">
                  {(latestData.volume / 10000).toFixed(2)}万
                </div>
                <p className="text-xs text-muted-foreground">手</p>
              </CardContent>
            </Card>

            {stats && (
              <>
                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">最高价 / 最低价</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {stats.maxPrice.toFixed(2)} / {stats.minPrice.toFixed(2)}
                    </div>
                    <p className="text-xs text-muted-foreground">区间波动</p>
                  </CardContent>
                </Card>

                <Card>
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">年化波动率</CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">{stats.volatility}%</div>
                    <p className="text-xs text-muted-foreground">基于日收益率</p>
                  </CardContent>
                </Card>
              </>
            )}
          </div>

          {/* 图表/表格切换 */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <div>
                <CardTitle className="flex items-center gap-2">
                  {symbol}
                  <Badge variant="secondary">{data.length} 个交易日</Badge>
                </CardTitle>
                <CardDescription>
                  {startDate} 至 {endDate}
                </CardDescription>
              </div>
              <div className="flex items-center gap-2">
                <div className="flex items-center rounded-md border">
                  <Button
                    variant={viewMode === "chart" ? "secondary" : "ghost"}
                    size="sm"
                    className="rounded-none rounded-l-md"
                    onClick={() => setViewMode("chart")}
                  >
                    <CandlestickChart className="mr-2 h-4 w-4" />
                    图表
                  </Button>
                  <Button
                    variant={viewMode === "table" ? "secondary" : "ghost"}
                    size="sm"
                    className="rounded-none rounded-r-md"
                    onClick={() => setViewMode("table")}
                  >
                    <TableIcon className="mr-2 h-4 w-4" />
                    表格
                  </Button>
                </div>
                <Button variant="outline" size="sm" onClick={downloadCSV}>
                  <Download className="mr-2 h-4 w-4" />
                  导出 CSV
                </Button>
              </div>
            </CardHeader>
            <CardContent>
              {viewMode === "chart" ? (
                <TradingViewChart data={data} symbol={symbol} height={500} />
              ) : (
                <div className="max-h-[500px] overflow-auto">
                  <Table>
                    <TableHeader className="sticky top-0 bg-background">
                      <TableRow>
                        <TableHead>日期</TableHead>
                        <TableHead className="text-right">开盘价</TableHead>
                        <TableHead className="text-right">最高价</TableHead>
                        <TableHead className="text-right">最低价</TableHead>
                        <TableHead className="text-right">收盘价</TableHead>
                        <TableHead className="text-right">涨跌幅</TableHead>
                        <TableHead className="text-right">成交量</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {[...data].reverse().map((row, index, arr) => {
                        const prevClose = index < arr.length - 1 ? arr[index + 1].close : row.open;
                        const changePct = ((row.close - prevClose) / prevClose) * 100;
                        return (
                          <TableRow key={row.date}>
                            <TableCell>{row.date}</TableCell>
                            <TableCell className="text-right">{row.open.toFixed(2)}</TableCell>
                            <TableCell className="text-right">{row.high.toFixed(2)}</TableCell>
                            <TableCell className="text-right">{row.low.toFixed(2)}</TableCell>
                            <TableCell className="text-right font-medium">{row.close.toFixed(2)}</TableCell>
                            <TableCell className={cn(
                              "text-right",
                              changePct >= 0 ? "text-green-600" : "text-red-600"
                            )}>
                              {changePct >= 0 ? "+" : ""}{changePct.toFixed(2)}%
                            </TableCell>
                            <TableCell className="text-right">{(row.volume / 10000).toFixed(2)}万</TableCell>
                          </TableRow>
                        );
                      })}
                    </TableBody>
                  </Table>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
