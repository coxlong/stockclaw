"use client";

import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { api, OHLCVData } from "@/lib/api";
import { Loader2, Search, Download } from "lucide-react";
import dynamic from "next/dynamic";

// Dynamic import for Plotly to avoid SSR issues
const Plot = dynamic(() => import("react-plotly.js"), { ssr: false });

export default function DataPage() {
  const [symbol, setSymbol] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [dataType, setDataType] = useState<"stock" | "index">("stock");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<OHLCVData[]>([]);
  const [error, setError] = useState<string | null>(null);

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
      setError(err instanceof Error ? err.message : "Failed to fetch data");
    } finally {
      setLoading(false);
    }
  };

  const getCandlestickData = () => {
    return {
      x: data.map((d) => d.date),
      open: data.map((d) => d.open),
      high: data.map((d) => d.high),
      low: data.map((d) => d.low),
      close: data.map((d) => d.close),
      type: "candlestick",
      name: "Price",
    };
  };

  const getVolumeData = () => {
    return {
      x: data.map((d) => d.date),
      y: data.map((d) => d.volume),
      type: "bar",
      name: "Volume",
      yaxis: "y2",
      marker: { color: "rgba(100, 100, 100, 0.5)" },
    };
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

    const blob = new Blob([csvContent], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${symbol}_${dataType}_data.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Data Query</h1>
        <p className="text-muted-foreground">
          Query historical stock and index data
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Query Parameters</CardTitle>
          <CardDescription>
            Enter symbol and date range to fetch data
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <Tabs value={dataType} onValueChange={(v) => setDataType(v as "stock" | "index")}>
            <TabsList>
              <TabsTrigger value="stock">Stock</TabsTrigger>
              <TabsTrigger value="index">Index</TabsTrigger>
            </TabsList>
          </Tabs>

          <div className="grid gap-4 md:grid-cols-3">
            <div className="space-y-2">
              <Label htmlFor="symbol">Symbol</Label>
              <Input
                id="symbol"
                placeholder={dataType === "stock" ? "000001" : "000001"}
                value={symbol}
                onChange={(e) => setSymbol(e.target.value)}
              />
              <p className="text-xs text-muted-foreground">
                {dataType === "stock" ? "e.g., 000001 for 平安银行" : "e.g., 000001 for 上证指数"}
              </p>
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

          <Button onClick={handleFetch} disabled={loading || !symbol}>
            {loading ? (
              <>
                <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                Fetching...
              </>
            ) : (
              <>
                <Search className="mr-2 h-4 w-4" />
                Fetch Data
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

      {data.length > 0 && (
        <>
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <div>
                <CardTitle>K-Line Chart</CardTitle>
                <CardDescription>
                  {symbol} - {data.length} data points
                </CardDescription>
              </div>
              <Button variant="outline" size="sm" onClick={downloadCSV}>
                <Download className="mr-2 h-4 w-4" />
                Download CSV
              </Button>
            </CardHeader>
            <CardContent>
              <Plot
                data={[getCandlestickData(), getVolumeData()]}
                layout={{
                  autosize: true,
                  height: 500,
                  margin: { l: 50, r: 50, t: 30, b: 50 },
                  xaxis: { title: "Date", rangeslider: { visible: false } },
                  yaxis: { title: "Price", side: "left" },
                  yaxis2: { title: "Volume", side: "right", overlaying: "y", showgrid: false },
                  showlegend: false,
                }}
                config={{ responsive: true }}
                style={{ width: "100%" }}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle>Data Table</CardTitle>
              <CardDescription>OHLCV data</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="max-h-96 overflow-auto">
                <Table>
                  <TableHeader>
                    <TableRow>
                      <TableHead>Date</TableHead>
                      <TableHead>Open</TableHead>
                      <TableHead>High</TableHead>
                      <TableHead>Low</TableHead>
                      <TableHead>Close</TableHead>
                      <TableHead>Volume</TableHead>
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {data.slice(0, 100).map((row) => (
                      <TableRow key={row.date}>
                        <TableCell>{row.date}</TableCell>
                        <TableCell>{row.open.toFixed(2)}</TableCell>
                        <TableCell>{row.high.toFixed(2)}</TableCell>
                        <TableCell>{row.low.toFixed(2)}</TableCell>
                        <TableCell>{row.close.toFixed(2)}</TableCell>
                        <TableCell>{row.volume.toLocaleString()}</TableCell>
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
                {data.length > 100 && (
                  <p className="mt-4 text-center text-sm text-muted-foreground">
                    Showing first 100 rows of {data.length} total
                  </p>
                )}
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}
