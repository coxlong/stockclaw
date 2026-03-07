"use client";

import { useState, useEffect, useRef } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { api, OHLCVData, PredictResponse } from "@/lib/api";
import { Loader2, Activity, Wifi, WifiOff } from "lucide-react";

export default function StatusPage() {
  const [symbol, setSymbol] = useState("");
  const [modelId, setModelId] = useState("");
  const [loading, setLoading] = useState(false);
  const [prediction, setPrediction] = useState<PredictResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  // WebSocket state
  const [wsConnected, setWsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    // Connect to WebSocket
    const ws = new WebSocket(`ws://${window.location.host}/ws`);
    wsRef.current = ws;

    ws.onopen = () => {
      setWsConnected(true);
      console.log("WebSocket connected");
    };

    ws.onclose = () => {
      setWsConnected(false);
      console.log("WebSocket disconnected");
    };

    ws.onmessage = (event) => {
      const message = JSON.parse(event.data);
      console.log("WebSocket message:", message);

      if (message.type === "market_state_update") {
        // Update market state display
      }
    };

    // Ping every 30 seconds
    const pingInterval = setInterval(() => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: "ping" }));
      }
    }, 30000);

    return () => {
      clearInterval(pingInterval);
      ws.close();
    };
  }, []);

  const handlePredict = async () => {
    if (!symbol || !modelId) return;

    setLoading(true);
    setError(null);

    try {
      // Fetch recent data for prediction
      const endDate = new Date().toISOString().split("T")[0];
      const startDate = new Date(Date.now() - 90 * 24 * 60 * 60 * 1000).toISOString().split("T")[0];

      const stockData = await api.getStockData(symbol, startDate, endDate);

      // Get prediction
      const result = await api.predictState({
        model_id: modelId,
        recent_data: stockData.data.slice(-50),
      });

      setPrediction(result);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to get prediction");
    } finally {
      setLoading(false);
    }
  };

  const getStateColor = (state: string) => {
    switch (state) {
      case "trend":
        return "bg-green-500";
      case "oscillation":
        return "bg-blue-500";
      case "risk":
        return "bg-red-500";
      default:
        return "bg-gray-500";
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Market Status</h1>
          <p className="text-muted-foreground">Real-time market state detection</p>
        </div>
        <Badge variant={wsConnected ? "default" : "destructive"} className="gap-1">
          {wsConnected ? (
            <>
              <Wifi className="h-3 w-3" />
              Connected
            </>
          ) : (
            <>
              <WifiOff className="h-3 w-3" />
              Disconnected
            </>
          )}
        </Badge>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Market State Prediction</CardTitle>
          <CardDescription>
            Predict current market state using a trained GMM model
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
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
              <Label htmlFor="modelId">Model ID</Label>
              <Input
                id="modelId"
                placeholder="Enter model ID"
                value={modelId}
                onChange={(e) => setModelId(e.target.value)}
              />
            </div>
          </div>

          <Button onClick={handlePredict} disabled={loading || !symbol || !modelId}>
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Predicting...
              </>
            ) : (
              <>
                <Activity className="mr-2 h-4 w-4" />
                Get Prediction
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

      {prediction && (
        <Card>
          <CardHeader>
            <CardTitle>Prediction Result</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="flex items-center gap-4">
              <div className={`h-16 w-16 rounded-full ${getStateColor(prediction.dominant_state)} flex items-center justify-center`}>
                <span className="text-2xl font-bold text-white">
                  {prediction.dominant_state.charAt(0).toUpperCase()}
                </span>
              </div>
              <div>
                <p className="text-sm text-muted-foreground">Dominant State</p>
                <p className="text-2xl font-bold capitalize">{prediction.dominant_state}</p>
                <p className="text-sm text-muted-foreground">
                  Confidence: {(prediction.confidence * 100).toFixed(1)}%
                </p>
              </div>
            </div>

            <div className="space-y-2">
              <Label>State Probabilities</Label>
              <div className="space-y-2">
                {Object.entries(prediction.state_probabilities).map(([state, prob]) => (
                  <div key={state} className="flex items-center gap-2">
                    <span className="w-20 text-sm capitalize">{state}</span>
                    <div className="flex-1">
                      <div className="h-4 rounded-full bg-muted">
                        <div
                          className={`h-full rounded-full ${getStateColor(state)}`}
                          style={{ width: `${prob * 100}%` }}
                        />
                      </div>
                    </div>
                    <span className="w-16 text-right text-sm">{(prob * 100).toFixed(1)}%</span>
                  </div>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardHeader>
          <CardTitle>State Legend</CardTitle>
          <CardDescription>Understanding market states</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-3">
            <div className="flex items-start gap-3">
              <div className="h-8 w-8 rounded-full bg-green-500 flex items-center justify-center text-white font-bold">T</div>
              <div>
                <p className="font-medium">Trend</p>
                <p className="text-sm text-muted-foreground">
                  Strong directional movement with momentum
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="h-8 w-8 rounded-full bg-blue-500 flex items-center justify-center text-white font-bold">O</div>
              <div>
                <p className="font-medium">Oscillation</p>
                <p className="text-sm text-muted-foreground">
                  Range-bound market with mean reversion
                </p>
              </div>
            </div>

            <div className="flex items-start gap-3">
              <div className="h-8 w-8 rounded-full bg-red-500 flex items-center justify-center text-white font-bold">R</div>
              <div>
                <p className="font-medium">Risk</p>
                <p className="text-sm text-muted-foreground">
                  High volatility, uncertain direction
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
