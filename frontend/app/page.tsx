import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Database, Brain, PlayCircle, BarChart3 } from "lucide-react";

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Dashboard</h1>
        <p className="text-muted-foreground">
          GMM Adaptive Trading Strategy - Web Interface
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Data Query</CardTitle>
            <Database className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">Stock Data</div>
            <p className="text-xs text-muted-foreground">
              Query historical stock and index data
            </p>
            <Button asChild className="mt-4 w-full" variant="outline">
              <Link href="/data">Go to Data</Link>
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Models</CardTitle>
            <Brain className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">GMM Models</div>
            <p className="text-xs text-muted-foreground">
              Train and manage GMM models
            </p>
            <Button asChild className="mt-4 w-full" variant="outline">
              <Link href="/models">Go to Models</Link>
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Backtest</CardTitle>
            <PlayCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">Run Backtest</div>
            <p className="text-xs text-muted-foreground">
              Execute strategy backtests
            </p>
            <Button asChild className="mt-4 w-full" variant="outline">
              <Link href="/backtest">Go to Backtest</Link>
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Results</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">View Results</div>
            <p className="text-xs text-muted-foreground">
              Analyze backtest results
            </p>
            <Button asChild className="mt-4 w-full" variant="outline">
              <Link href="/results">Go to Results</Link>
            </Button>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Quick Start</CardTitle>
            <CardDescription>
              Get started with the GMM trading strategy
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <ol className="list-decimal list-inside space-y-2 text-sm">
              <li>Query stock data from the Data page</li>
              <li>Train a GMM model or use an existing one</li>
              <li>Configure and run a backtest</li>
              <li>View results and visualizations</li>
            </ol>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>About</CardTitle>
            <CardDescription>
              GMM Adaptive Trading Strategy
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm">
              This strategy uses Gaussian Mixture Models (GMM) to identify
              market states and dynamically adjust position sizes for optimal
              risk-adjusted returns.
            </p>
            <div className="text-sm text-muted-foreground">
              <strong>Features:</strong>
              <ul className="list-disc list-inside mt-2 space-y-1">
                <li>Market state detection (Trend, Oscillation, Risk)</li>
                <li>Dynamic position sizing</li>
                <li>Technical indicator-based features</li>
                <li>Backtesting with performance metrics</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
