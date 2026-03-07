"use client";

import { useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { api, ModelInfo, ModelDetail } from "@/lib/api";
import { Loader2, Plus, Trash2, Eye, Brain } from "lucide-react";

export default function ModelsPage() {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedModel, setSelectedModel] = useState<ModelDetail | null>(null);
  const [detailOpen, setDetailOpen] = useState(false);

  // Train form state
  const [trainSymbol, setTrainSymbol] = useState("");
  const [trainStartDate, setTrainStartDate] = useState("");
  const [trainEndDate, setTrainEndDate] = useState("");
  const [nComponents, setNComponents] = useState(3);
  const [training, setTraining] = useState(false);
  const [trainDialogOpen, setTrainDialogOpen] = useState(false);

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

  useEffect(() => {
    fetchModels();
  }, []);

  const handleTrain = async () => {
    if (!trainSymbol || !trainStartDate || !trainEndDate) return;

    setTraining(true);
    try {
      await api.trainModel({
        symbol: trainSymbol,
        start_date: trainStartDate,
        end_date: trainEndDate,
        n_components: nComponents,
        features: ["rsi", "macd", "bbands", "atr", "stoch", "obv", "volume_change"],
      });
      setTrainDialogOpen(false);
      fetchModels();
    } catch (err) {
      console.error("Failed to train model:", err);
    } finally {
      setTraining(false);
    }
  };

  const handleDelete = async (modelId: string) => {
    if (!confirm("Are you sure you want to delete this model?")) return;

    try {
      await api.deleteModel(modelId);
      fetchModels();
    } catch (err) {
      console.error("Failed to delete model:", err);
    }
  };

  const handleViewDetail = async (modelId: string) => {
    try {
      const detail = await api.getModel(modelId);
      setSelectedModel(detail);
      setDetailOpen(true);
    } catch (err) {
      console.error("Failed to get model detail:", err);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Models</h1>
          <p className="text-muted-foreground">
            Manage GMM models for market state detection
          </p>
        </div>

        <Dialog open={trainDialogOpen} onOpenChange={setTrainDialogOpen}>
          <DialogTrigger asChild>
            <Button>
              <Plus className="mr-2 h-4 w-4" />
              Train New Model
            </Button>
          </DialogTrigger>
          <DialogContent className="sm:max-w-[500px]">
            <DialogHeader>
              <DialogTitle>Train New GMM Model</DialogTitle>
              <DialogDescription>
                Train a new GMM model on stock data
              </DialogDescription>
            </DialogHeader>
            <div className="space-y-4 py-4">
              <div className="space-y-2">
                <Label htmlFor="trainSymbol">Symbol</Label>
                <Input
                  id="trainSymbol"
                  placeholder="000001"
                  value={trainSymbol}
                  onChange={(e) => setTrainSymbol(e.target.value)}
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="trainStartDate">Start Date</Label>
                  <Input
                    id="trainStartDate"
                    type="date"
                    value={trainStartDate}
                    onChange={(e) => setTrainStartDate(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="trainEndDate">End Date</Label>
                  <Input
                    id="trainEndDate"
                    type="date"
                    value={trainEndDate}
                    onChange={(e) => setTrainEndDate(e.target.value)}
                  />
                </div>
              </div>
              <div className="space-y-2">
                <Label htmlFor="nComponents">Number of Components</Label>
                <Input
                  id="nComponents"
                  type="number"
                  min={2}
                  max={5}
                  value={nComponents}
                  onChange={(e) => setNComponents(parseInt(e.target.value))}
                />
              </div>
            </div>
            <Button onClick={handleTrain} disabled={training || !trainSymbol || !trainStartDate || !trainEndDate}>
              {training ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Training...
                </>
              ) : (
                "Train Model"
              )}
            </Button>
          </DialogContent>
        </Dialog>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Saved Models</CardTitle>
          <CardDescription>
            {models.length} model{models.length !== 1 ? "s" : ""} available
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="flex h-32 items-center justify-center">
              <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
            </div>
          ) : models.length === 0 ? (
            <div className="flex h-32 flex-col items-center justify-center text-muted-foreground">
              <Brain className="mb-2 h-8 w-8" />
              <p>No models yet. Train your first model to get started.</p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Model ID</TableHead>
                  <TableHead>Symbol</TableHead>
                  <TableHead>Components</TableHead>
                  <TableHead>States</TableHead>
                  <TableHead>Created</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {models.map((model) => (
                  <TableRow key={model.model_id}>
                    <TableCell className="font-mono text-xs">{model.model_id}</TableCell>
                    <TableCell>{model.symbol}</TableCell>
                    <TableCell>{model.n_components}</TableCell>
                    <TableCell>
                      <div className="flex gap-1">
                        {model.state_labels.map((label) => (
                          <Badge key={label} variant="secondary" className="text-xs">
                            {label}
                          </Badge>
                        ))}
                      </div>
                    </TableCell>
                    <TableCell>{new Date(model.created_at).toLocaleDateString()}</TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end gap-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => handleViewDetail(model.model_id)}
                        >
                          <Eye className="h-4 w-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => handleDelete(model.model_id)}
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      {/* Model Detail Dialog */}
      <Dialog open={detailOpen} onOpenChange={setDetailOpen}>
        <DialogContent className="sm:max-w-[600px]">
          <DialogHeader>
            <DialogTitle>Model Details</DialogTitle>
            <DialogDescription>
              Detailed information about the GMM model
            </DialogDescription>
          </DialogHeader>
          {selectedModel && (
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label className="text-muted-foreground">Model ID</Label>
                  <p className="font-mono text-sm">{selectedModel.model_id}</p>
                </div>
                <div>
                  <Label className="text-muted-foreground">Symbol</Label>
                  <p>{selectedModel.symbol}</p>
                </div>
                <div>
                  <Label className="text-muted-foreground">Components</Label>
                  <p>{selectedModel.n_components}</p>
                </div>
                <div>
                  <Label className="text-muted-foreground">Created</Label>
                  <p>{new Date(selectedModel.created_at).toLocaleString()}</p>
                </div>
              </div>

              <div>
                <Label className="text-muted-foreground">State Labels</Label>
                <div className="mt-1 flex gap-2">
                  {selectedModel.state_labels.map((label) => (
                    <Badge key={label} variant="outline">
                      {label}
                    </Badge>
                  ))}
                </div>
              </div>

              <div>
                <Label className="text-muted-foreground">Feature Names</Label>
                <div className="mt-1 flex flex-wrap gap-2">
                  {selectedModel.feature_names.map((name) => (
                    <Badge key={name} variant="secondary" className="text-xs">
                      {name}
                    </Badge>
                  ))}
                </div>
              </div>

              {selectedModel.parameters && (
                <div>
                  <Label className="text-muted-foreground">Parameters</Label>
                  <pre className="mt-1 rounded bg-muted p-2 text-xs">
                    {JSON.stringify(selectedModel.parameters, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          )}
        </DialogContent>
      </Dialog>
    </div>
  );
}
