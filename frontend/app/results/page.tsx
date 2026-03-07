"use client";

import { useState, useEffect, Suspense } from "react";
import { useSearchParams } from "next/navigation";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { api, BacktestResult } from "@/lib/api";
import { Loader2, Search, TrendingUp, TrendingDown, Activity } from "lucide-react";
import dynamic from "next/dynamic";
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, AreaChart, Area } from "recharts";

const Plot = dynamic(() => import("react-plotly.js"), { ssr: false });

function ResultsContent() {
  const searchParams = useSearchParams();
  const initialTaskId = searchParams.get("taskId");

  const [taskId, setTaskId] = useState(initialTaskId || "");
  const [result, setResult] = useState<BacktestResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (initialTaskId) {
      fetchResults(initialTaskId);
    }
  }, [initialTaskId]);

  const fetchResults = async (id: string) => {
    setLoading(true);
    setError(null);

    try {
      const data = await api.getTaskResults(id);
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "获取结果失败");
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = () => {
    if (taskId) {
      fetchResults(taskId);
    }
  };

  const formatNumber = (num: number, decimals = 2) => {
    return num?.toFixed(decimals) ?? "0.00";
  };

  const formatPercent = (num: number) => {
    const formatted = (num * 100).toFixed(2);
    return `${formatted}%`;
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">结果查看</h1>
        <p className="text-muted-foreground">
          查看回测结果和性能指标
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>加载结果</CardTitle>
          <CardDescription>输入任务 ID 查看回测结果</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-4">
          <div className="flex-1">
            <Input
              placeholder="输入任务 ID..."
              value={taskId}
              onChange={(e) => setTaskId(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSearch()}
            />
          </div>
          <Button onClick={handleSearch} disabled={loading || !taskId}>
            {loading ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <>
                <Search className="mr-2 h-4 w-4" />
                加载
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {error && (
        <div className="rounded-lg bg-destructive/10 p-4 text-destructive">
          {error}
        </div>
      )}

      {result && (
        <div className="space-y-6">
          {/* Metrics Cards */}
          <div className="grid gap-4 md:grid-cols-4">
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">总收益</CardTitle>
                {result.total_return >= 0 ? (
                  <TrendingUp className="h-4 w-4 text-green-500" />
                ) : (
                  <TrendingDown className="h-4 w-4 text-red-500" />
                )}
              </CardHeader>
              <CardContent>
                <div className={`text-2xl font-bold ${result.total_return >= 0 ? "text-green-600" : "text-red-600"}`}>
                  {formatPercent(result.total_return / 100)}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">夏普比率</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{formatNumber(result.sharpe_ratio)}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">最大回撤</CardTitle>
                <TrendingDown className="h-4 w-4 text-red-500" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-red-600">
                  {formatPercent(result.max_drawdown / 100)}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">交易次数</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{result.trades.length}</div>
              </CardContent>
            </Card>
          </div>

          <Tabs defaultValue="equity">
            <TabsList>
              <TabsTrigger value="equity">资金曲线</TabsTrigger>
              <TabsTrigger value="trades">交易记录</TabsTrigger>
              <TabsTrigger value="details">详情</TabsTrigger>
            </TabsList>

            <TabsContent value="equity">
              <Card>
                <CardHeader>
                  <CardTitle>资金曲线</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="h-[400px]">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={result.equity_curve}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis
                          dataKey="date"
                          tickFormatter={(value) => new Date(value).toLocaleDateString()}
                        />
                        <YAxis />
                        <Tooltip
                          formatter={(value) => [`$${Number(value).toFixed(2)}`, "资金"]}
                          labelFormatter={(label) => new Date(label).toLocaleDateString()}
                        />
                        <Area
                          type="monotone"
                          dataKey="equity"
                          stroke="#2563eb"
                          fill="#3b82f6"
                          fillOpacity={0.1}
                        />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="trades">
              <Card>
                <CardHeader>
                  <CardTitle>交易历史</CardTitle>
                  <CardDescription>回测期间执行的所有交易</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="max-h-[500px] overflow-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>入场日期</TableHead>
                          <TableHead>出场日期</TableHead>
                          <TableHead>入场价格</TableHead>
                          <TableHead>出场价格</TableHead>
                          <TableHead>数量</TableHead>
                          <TableHead>盈亏</TableHead>
                          <TableHead>收益率</TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {result.trades.map((trade, index) => (
                          <TableRow key={index}>
                            <TableCell>{new Date(trade.entry_date).toLocaleDateString()}</TableCell>
                            <TableCell>
                              {trade.exit_date
                                ? new Date(trade.exit_date).toLocaleDateString()
                                : "-"}
                            </TableCell>
                            <TableCell>${trade.entry_price.toFixed(2)}</TableCell>
                            <TableCell>
                              {trade.exit_price ? `$${trade.exit_price.toFixed(2)}` : "-"}
                            </TableCell>
                            <TableCell>{trade.size.toFixed(2)}</TableCell>
                            <TableCell className={trade.pnl && trade.pnl >= 0 ? "text-green-600" : "text-red-600"}>
                              {trade.pnl ? `$${trade.pnl.toFixed(2)}` : "-"}
                            </TableCell>
                            <TableCell className={trade.return_pct && trade.return_pct >= 0 ? "text-green-600" : "text-red-600"}>
                              {trade.return_pct ? `${(trade.return_pct * 100).toFixed(2)}%` : "-"}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="details">
              <Card>
                <CardHeader>
                  <CardTitle>回测详情</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">任务 ID</Label>
                      <p className="font-mono text-sm">{result.task_id}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">股票代码</Label>
                      <p>{result.symbol}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">回测周期</Label>
                      <p>{result.start_date} to {result.end_date}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">初始资金</Label>
                      <p>${result.initial_cash.toLocaleString()}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">最终权益</Label>
                      <p>${result.final_equity.toLocaleString()}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">总收益</Label>
                      <p className={result.total_return >= 0 ? "text-green-600" : "text-red-600"}>
                        {formatPercent(result.total_return / 100)}
                      </p>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </TabsContent>
          </Tabs>
        </div>
      )}
    </div>
  );
}

export default function ResultsPage() {
  return (
    <Suspense fallback={<div className="flex h-32 items-center justify-center"><Loader2 className="h-8 w-8 animate-spin" /></div>}>
      <ResultsContent />
    </Suspense>
  );
}
