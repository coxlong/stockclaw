"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Progress } from "@/components/ui/progress";
import { api, ModelInfo, BacktestResponse } from "@/lib/api";
import { Loader2, Play, RotateCcw } from "lucide-react";
import Link from "next/link";

export default function BacktestPage() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [loading, setLoading] = useState(true);

  // Form state
  const [symbol, setSymbol] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [initialCash, setInitialCash] = useState(100000);
  const [commission, setCommission] = useState(0.001);
  const [selectedModel, setSelectedModel] = useState("");
  const [submitting, setSubmitting] = useState(false);

  // Task status
  const [taskId, setTaskId] = useState<string | null>(null);
  const [taskStatus, setTaskStatus] = useState<{
    status: string;
    progress: number;
    current_operation?: string;
  } | null>(null);

  useEffect(() => {
    fetchModels();
  }, []);

  const fetchModels = async () => {
    try {
      const data = await api.listModels();
      setModels(data);
    } catch (err) {
      console.error("Failed to fetch models:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!symbol || !startDate || !endDate) return;

    setSubmitting(true);
    try {
      const response = await api.runBacktest({
        symbol,
        start_date: startDate,
        end_date: endDate,
        initial_cash: initialCash,
        commission,
        model_id: selectedModel || undefined,
      });
      setTaskId(response.task_id);
      pollTaskStatus(response.task_id);
    } catch (err) {
      console.error("Failed to submit backtest:", err);
    } finally {
      setSubmitting(false);
    }
  };

  const pollTaskStatus = async (id: string) => {
    const poll = async () => {
      try {
        const status = await api.getTaskStatus(id);
        setTaskStatus({
          status: status.status,
          progress: status.progress,
          current_operation: status.current_operation,
        });

        if (status.status === "completed" || status.status === "failed" || status.status === "cancelled") {
          return;
        }

        setTimeout(poll, 1000);
      } catch (err) {
        console.error("Failed to get task status:", err);
      }
    };

    poll();
  };

  const handleReset = () => {
    setTaskId(null);
    setTaskStatus(null);
    setSymbol("");
    setStartDate("");
    setEndDate("");
    setSelectedModel("");
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Backtest</h1>
        <p className="text-muted-foreground">
          Run strategy backtests with custom parameters
        </p>
      </div>

      {!taskId ? (
        <Card>
          <CardHeader>
            <CardTitle>Backtest Configuration</CardTitle>
            <CardDescription>
              Configure the backtest parameters
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 md:grid-cols-3">
              <div className="space-y-2">
                <Label htmlFor="symbol">Symbol</Label>
                <Input
                  id="symbol"
                  placeholder="000001"
                  value={symbol}
                  onChange={(e) => setSymbol(e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="startDate">Start Date</Label>
                <Input
                  id="startDate"
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="endDate">End Date</Label>
                <Input
                  id="endDate"
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                />
              </div>
            </div>

            <div className="grid gap-4 md:grid-cols-3">
              <div className="space-y-2">
                <Label htmlFor="initialCash">Initial Cash</Label>
                <Input
                  id="initialCash"
                  type="number"
                  min={10000}
                  step={10000}
                  value={initialCash}
                  onChange={(e) => setInitialCash(parseFloat(e.target.value))}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="commission">Commission</Label>
                <Input
                  id="commission"
                  type="number"
                  min={0}
                  max={0.1}
                  step={0.0001}
                  value={commission}
                  onChange={(e) => setCommission(parseFloat(e.target.value))}
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="model">Model (Optional)</Label>
                <Select value={selectedModel} onValueChange={setSelectedModel}>
                  <SelectTrigger>
                    <SelectValue placeholder="Auto-train new model" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="">Auto-train new model</SelectItem>
                    {models.map((model) => (
                      <SelectItem key={model.model_id} value={model.model_id}>
                        {model.model_id} ({model.symbol})
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>

            <Button
              onClick={handleSubmit}
              disabled={submitting || !symbol || !startDate || !endDate}
              className="w-full md:w-auto"
            >
              {submitting ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Submitting...
                </>
              ) : (
                <>
                  <Play className="mr-2 h-4 w-4" />
                  Run Backtest
                </>
              )}
            </Button>
          </CardContent>
        </Card>
      ) : (
        <Card>
          <CardHeader>
            <CardTitle>Backtest Progress</CardTitle>
            <CardDescription>
              Task ID: {taskId}
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {taskStatus ? (
              <>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium">Status: {taskStatus.status}</span>
                  <span className="text-sm text-muted-foreground">
                    {taskStatus.progress.toFixed(0)}%
                  </span>
                </div>
                <Progress value={taskStatus.progress} />
                <p className="text-sm text-muted-foreground">
                  {taskStatus.current_operation}
                </p>

                {taskStatus.status === "completed" && (
                  <div className="mt-4 rounded-lg bg-green-50 p-4 dark:bg-green-900/20">
                    <p className="text-sm font-medium text-green-800 dark:text-green-200">
                      Backtest completed successfully!
                    </p>
                    <Button asChild className="mt-2">
                      <Link href={`/results?taskId=${taskId}`}>View Results</Link>
                    </Button>
                  </div>
                )}

                {taskStatus.status === "failed" && (
                  <div className="mt-4 rounded-lg bg-destructive/10 p-4">
                    <p className="text-sm font-medium text-destructive">
                      Backtest failed. Please try again.
                    </p>
                  </div>
                )}

                <Button variant="outline" onClick={handleReset} className="mt-4">
                  <RotateCcw className="mr-2 h-4 w-4" />
                  Run Another Backtest
                </Button>
              </>
            ) : (
              <div className="flex h-32 items-center justify-center">
                <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
              </div>
            )}
          </CardContent>
        </Card>
      )}
    </div>
  );
}
