"use client";

import { useState, useEffect } from "react";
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

export default function ResultsPage() {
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
      setError(err instanceof Error ? err.message : "Failed to fetch results");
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
        <h1 className="text-3xl font-bold">Results</h1>
        <p className="text-muted-foreground">
          View backtest results and performance metrics
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Load Results</CardTitle>
          <CardDescription>Enter a task ID to view backtest results</CardDescription>
        </CardHeader>
        <CardContent className="flex gap-4">
          <div className="flex-1">
            <Input
              placeholder="Enter task ID..."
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
                Load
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
                <CardTitle className="text-sm font-medium">Total Return</CardTitle>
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
                <CardTitle className="text-sm font-medium">Sharpe Ratio</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{formatNumber(result.sharpe_ratio)}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Max Drawdown</CardTitle>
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
                <CardTitle className="text-sm font-medium">Trades</CardTitle>
                <Activity className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{result.trades.length}</div>
              </CardContent>
            </Card>
          </div>

          <Tabs defaultValue="equity">
            <TabsList>
              <TabsTrigger value="equity">Equity Curve</TabsTrigger>
              <TabsTrigger value="trades">Trades</TabsTrigger>
              <TabsTrigger value="details">Details</TabsTrigger>
            </TabsList>

            <TabsContent value="equity">
              <Card>
                <CardHeader>
                  <CardTitle>Equity Curve</CardTitle>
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
                          formatter={(value: number) => [`$${value.toFixed(2)}`, "Equity"]}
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
                  <CardTitle>Trade History</CardTitle>
                  <CardDescription>All trades executed during backtest</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="max-h-[500px] overflow-auto">
                    <Table>
                      <TableHeader>
                        <TableRow>
                          <TableHead>Entry Date</TableHead>
                          <TableHead>Exit Date</TableHead>
                          <TableHead>Entry Price</TableHead>
                          <TableHead>Exit Price</TableHead>
                          <TableHead>Size</TableHead>
                          <TableHead>P&L</TableHead>
                          <TableHead>Return</TableHead>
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
                  <CardTitle>Backtest Details</CardTitle>
                </CardHeader>
                <CardContent>
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Task ID</Label>
                      <p className="font-mono text-sm">{result.task_id}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Symbol</Label>
                      <p>{result.symbol}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Period</Label>
                      <p>{result.start_date} to {result.end_date}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Initial Cash</Label>
                      <p>${result.initial_cash.toLocaleString()}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Final Equity</Label>
                      <p>${result.final_equity.toLocaleString()}</p>
                    </div>
                    <div className="space-y-2">
                      <Label className="text-muted-foreground">Total Return</Label>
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
