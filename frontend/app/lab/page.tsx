"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { api, StrategyRunRequest, StrategyTaskStatus, StrategyResult, StrategySummary } from "@/lib/api";
import { TradingViewChart } from "@/components/TradingViewChart";
import { Loader2, Play, RotateCcw, Trash2, Eye, TrendingUp, TrendingDown, BarChart3, Percent, DollarSign, Activity } from "lucide-react";
import { cn } from "@/lib/utils";

interface FormData {
  symbol: string;
  trainStartDate: string;
  trainEndDate: string;
  backtestStartDate: string;
  backtestEndDate: string;
  initialCash: number;
  commission: number;
  nComponents: number;
}

export default function LabPage() {
  const [formData, setFormData] = useState<FormData>({
    symbol: "",
    trainStartDate: "",
    trainEndDate: "",
    backtestStartDate: "",
    backtestEndDate: "",
    initialCash: 100000,
    commission: 0.001,
    nComponents: 3,
  });

  const [running, setRunning] = useState(false);
  const [taskId, setTaskId] = useState<string | null>(null);
  const [taskStatus, setTaskStatus] = useState<StrategyTaskStatus | null>(null);
  const [result, setResult] = useState<StrategyResult | null>(null);
  const [history, setHistory] = useState<StrategySummary[]>([]);
  const [selectedHistoryId, setSelectedHistoryId] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState("configure");

  // Load history on mount
  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      const data = await api.getStrategyHistory();
      setHistory(data);
    } catch (err) {
      console.error("Failed to load history:", err);
    }
  };

  const handleRunStrategy = async () => {
    if (!formData.symbol || !formData.trainStartDate || !formData.trainEndDate ||
        !formData.backtestStartDate || !formData.backtestEndDate) {
      return;
    }

    setRunning(true);
    setResult(null);
    setActiveTab("progress");

    try {
      const request: StrategyRunRequest = {
        symbol: formData.symbol,
        train_start_date: formData.trainStartDate,
        train_end_date: formData.trainEndDate,
        backtest_start_date: formData.backtestStartDate,
        backtest_end_date: formData.backtestEndDate,
        initial_cash: formData.initialCash,
        commission: formData.commission,
        n_components: formData.nComponents,
      };

      const response = await api.runStrategy(request);
      setTaskId(response.task_id);
      pollTaskStatus(response.task_id);
    } catch (err) {
      console.error("Failed to run strategy:", err);
      setRunning(false);
    }
  };

  const pollTaskStatus = async (id: string) => {
    const poll = async () => {
      try {
        const status = await api.getStrategyStatus(id);
        setTaskStatus(status);

        if (status.status === "completed") {
          const results = await api.getStrategyResults(id);
          setResult(results);
          setRunning(false);
          setActiveTab("results");
          loadHistory(); // Refresh history
          return;
        }

        if (status.status === "failed") {
          setRunning(false);
          return;
        }

        setTimeout(() => poll(), 1000);
      } catch (err) {
        console.error("Failed to get status:", err);
        setRunning(false);
      }
    };

    poll();
  };

  const handleDeleteHistory = async (strategyId: string) => {
    try {
      await api.deleteStrategyFromHistory(strategyId);
      loadHistory();
    } catch (err) {
      console.error("Failed to delete:", err);
    }
  };

  const resetForm = () => {
    setTaskId(null);
    setTaskStatus(null);
    setResult(null);
    setActiveTab("configure");
  };

  // Format number with sign
  const formatPercent = (val: number) => {
    const sign = val >= 0 ? "+" : "";
    return `${sign}${val.toFixed(2)}%`;
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">策略实验室</h1>
        <p className="text-muted-foreground">训练模型并运行回测验证策略效果</p>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        {/* Main content */}
        <div className="lg:col-span-2 space-y-6">
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="configure">配置</TabsTrigger>
              <TabsTrigger value="progress" disabled={!running && !taskStatus}>进度</TabsTrigger>
              <TabsTrigger value="results" disabled={!result}>结果</TabsTrigger>
            </TabsList>

            <TabsContent value="configure" className="space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>策略配置</CardTitle>
                  <CardDescription>配置训练和回测参数</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Stock symbol */}
                  <div className="space-y-2">
                    <Label htmlFor="symbol">股票代码</Label>
                    <Input
                      id="symbol"
                      placeholder="000001"
                      value={formData.symbol}
                      onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
                    />
                  </div>

                  {/* Training period */}
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="trainStart">训练开始日期</Label>
                      <Input
                        id="trainStart"
                        type="date"
                        value={formData.trainStartDate}
                        onChange={(e) => setFormData({ ...formData, trainStartDate: e.target.value })}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="trainEnd">训练结束日期</Label>
                      <Input
                        id="trainEnd"
                        type="date"
                        value={formData.trainEndDate}
                        onChange={(e) => setFormData({ ...formData, trainEndDate: e.target.value })}
                      />
                    </div>
                  </div>

                  {/* Backtest period */}
                  <div className="grid gap-4 md:grid-cols-2">
                    <div className="space-y-2">
                      <Label htmlFor="backtestStart">回测开始日期</Label>
                      <Input
                        id="backtestStart"
                        type="date"
                        value={formData.backtestStartDate}
                        onChange={(e) => setFormData({ ...formData, backtestStartDate: e.target.value })}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="backtestEnd">回测结束日期</Label>
                      <Input
                        id="backtestEnd"
                        type="date"
                        value={formData.backtestEndDate}
                        onChange={(e) => setFormData({ ...formData, backtestEndDate: e.target.value })}
                      />
                    </div>
                  </div>

                  {/* Parameters */}
                  <div className="grid gap-4 md:grid-cols-3">
                    <div className="space-y-2">
                      <Label htmlFor="initialCash">初始资金</Label>
                      <Input
                        id="initialCash"
                        type="number"
                        min={10000}
                        step={10000}
                        value={formData.initialCash}
                        onChange={(e) => setFormData({ ...formData, initialCash: parseFloat(e.target.value) })}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="commission">手续费率</Label>
                      <Input
                        id="commission"
                        type="number"
                        min={0}
                        max={0.1}
                        step={0.0001}
                        value={formData.commission}
                        onChange={(e) => setFormData({ ...formData, commission: parseFloat(e.target.value) })}
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="components">GMM组件数</Label>
                      <Input
                        id="components"
                        type="number"
                        min={2}
                        max={5}
                        value={formData.nComponents}
                        onChange={(e) => setFormData({ ...formData, nComponents: parseInt(e.target.value) })}
                      />
                    </div>
                  </div>

                  <Button
                    onClick={handleRunStrategy}
                    disabled={running || !formData.symbol || !formData.trainStartDate || !formData.trainEndDate}
                    className="w-full"
                    size="lg"
                  >
                    {running ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        运行中...
                      </>
                    ) : (
                      <>
                        <Play className="mr-2 h-4 w-4" />
                        训练并回测
                      </>
                    )}
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="progress">
              <Card>
                <CardHeader>
                  <CardTitle>执行进度</CardTitle>
                  <CardDescription>任务 ID: {taskId}</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                  {taskStatus && (
                    <>
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-medium">
                          阶段: {taskStatus.phase === "training" ? "训练模型" : taskStatus.phase === "backtest" ? "运行回测" : "完成"}
                        </span>
                        <span className="text-sm text-muted-foreground">
                          {taskStatus.progress.toFixed(0)}%
                        </span>
                      </div>
                      <Progress value={taskStatus.progress} />
                      <p className="text-sm text-muted-foreground">
                        {taskStatus.current_operation}
                      </p>
                    </>
                  )}

                  {!running && taskStatus?.status === "failed" && (
                    <div className="rounded-lg bg-destructive/10 p-4">
                      <p className="text-sm font-medium text-destructive">执行失败</p>
                    </div>
                  )}

                  <Button variant="outline" onClick={resetForm}>
                    <RotateCcw className="mr-2 h-4 w-4" />
                    重置
                  </Button>
                </CardContent>
              </Card>
            </TabsContent>

            <TabsContent value="results">
              {result && (
                <div className="space-y-4">
                  {/* Metrics */}
                  <div className="grid gap-4 md:grid-cols-4">
                    <Card>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium">总收益率</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className={cn(
                          "text-2xl font-bold",
                          result.total_return >= 0 ? "text-green-600" : "text-red-600"
                        )}>
                          {formatPercent(result.total_return)}
                        </div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium">夏普比率</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">{result.sharpe_ratio.toFixed(2)}</div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium">最大回撤</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold text-red-600">
                          {formatPercent(result.max_drawdown)}
                        </div>
                      </CardContent>
                    </Card>

                    <Card>
                      <CardHeader className="pb-2">
                        <CardTitle className="text-sm font-medium">交易次数</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">{result.trades.length}</div>
                      </CardContent>
                    </Card>
                  </div>

                  {/* Equity curve */}
                  {result.equity_curve.length > 0 && (
                    <Card>
                      <CardHeader>
                        <CardTitle>权益曲线</CardTitle>
                      </CardHeader>
                      <CardContent>
                        <div className="h-[300px]">
                          {/* Simple line chart using TradingViewChart with equity data */}
                          <TradingViewChart
                            data={result.equity_curve.map((e, i) => ({
                              date: e.date,
                              open: e.equity,
                              high: e.equity,
                              low: e.equity,
                              close: e.equity,
                              volume: 0,
                            }))}
                            symbol={result.symbol}
                            height={300}
                          />
                        </div>
                      </CardContent>
                    </Card>
                  )}

                  {/* Trades table */}
                  <Card>
                    <CardHeader>
                      <CardTitle>交易记录</CardTitle>
                    </CardHeader>
                    <CardContent>
                      <div className="max-h-[300px] overflow-auto">
                        <Table>
                          <TableHeader>
                            <TableRow>
                              <TableHead>入场日期</TableHead>
                              <TableHead>出场日期</TableHead>
                              <TableHead className="text-right">入场价</TableHead>
                              <TableHead className="text-right">出场价</TableHead>
                              <TableHead className="text-right">盈亏</TableHead>
                            </TableRow>
                          </TableHeader>
                          <TableBody>
                            {result.trades.map((trade, i) => (
                              <TableRow key={i}>
                                <TableCell>{trade.entry_date}</TableCell>
                                <TableCell>{trade.exit_date || "-"}</TableCell>
                                <TableCell className="text-right">{trade.entry_price.toFixed(2)}</TableCell>
                                <TableCell className="text-right">{trade.exit_price?.toFixed(2) || "-"}</TableCell>
                                <TableCell className={cn(
                                  "text-right",
                                  (trade.pnl || 0) >= 0 ? "text-green-600" : "text-red-600"
                                )}>
                                  {trade.pnl?.toFixed(2) || "-"}
                                </TableCell>
                              </TableRow>
                            ))}
                          </TableBody>
                        </Table>
                      </div>
                    </CardContent>
                  </Card>

                  <Button variant="outline" onClick={resetForm}>
                    <RotateCcw className="mr-2 h-4 w-4" />
                    运行新策略
                  </Button>
                </div>
              )}
            </TabsContent>
          </Tabs>
        </div>

        {/* History sidebar */}
        <div>
          <Card className="sticky top-20">
            <CardHeader>
              <CardTitle>策略历史</CardTitle>
              <CardDescription>最近执行的策略</CardDescription>
            </CardHeader>
            <CardContent>
              {history.length === 0 ? (
                <p className="text-sm text-muted-foreground">暂无历史记录</p>
              ) : (
                <div className="space-y-2">
                  {history.map((item) => (
                    <div
                      key={item.strategy_id}
                      className={cn(
                        "flex items-center justify-between rounded-lg border p-3 cursor-pointer hover:bg-accent",
                        selectedHistoryId === item.strategy_id && "bg-accent"
                      )}
                      onClick={() => setSelectedHistoryId(item.strategy_id)}
                    >
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="font-medium">{item.symbol}</span>
                          <Badge variant={item.total_return >= 0 ? "default" : "destructive"}>
                            {formatPercent(item.total_return)}
                          </Badge>
                        </div>
                        <p className="text-xs text-muted-foreground">
                          夏普: {item.sharpe_ratio.toFixed(2)} | 回撤: {formatPercent(item.max_drawdown)}
                        </p>
                      </div>
                      <Button
                        variant="ghost"
                        size="icon"
                        className="h-8 w-8"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDeleteHistory(item.strategy_id);
                        }}
                      >
                        <Trash2 className="h-4 w-4" />
                      </Button>
                    </div>
                  ))}
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
