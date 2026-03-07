import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { Database, Brain, PlayCircle, BarChart3 } from "lucide-react";

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">仪表盘</h1>
        <p className="text-muted-foreground">
          GMM 自适应交易策略 - Web 界面
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">数据查询</CardTitle>
            <Database className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">股票数据</div>
            <p className="text-xs text-muted-foreground">
              查询股票和指数历史数据
            </p>
            <Link href="/data">
              <Button className="mt-4 w-full" variant="outline">进入数据查询</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">模型管理</CardTitle>
            <Brain className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">GMM 模型</div>
            <p className="text-xs text-muted-foreground">
              训练和管理 GMM 模型
            </p>
            <Link href="/models">
              <Button className="mt-4 w-full" variant="outline">进入模型管理</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">回测</CardTitle>
            <PlayCircle className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">运行回测</div>
            <p className="text-xs text-muted-foreground">
              执行策略回测
            </p>
            <Link href="/backtest">
              <Button className="mt-4 w-full" variant="outline">进入回测</Button>
            </Link>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">结果查看</CardTitle>
            <BarChart3 className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">查看结果</div>
            <p className="text-xs text-muted-foreground">
              分析回测结果
            </p>
            <Link href="/results">
              <Button className="mt-4 w-full" variant="outline">进入结果查看</Button>
            </Link>
          </CardContent>
        </Card>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>快速开始</CardTitle>
            <CardDescription>
              开始使用 GMM 交易策略
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <ol className="list-decimal list-inside space-y-2 text-sm">
              <li>从数据查询页面获取股票数据</li>
              <li>训练 GMM 模型或使用现有模型</li>
              <li>配置并运行回测</li>
              <li>查看结果和可视化图表</li>
            </ol>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>关于</CardTitle>
            <CardDescription>
              GMM 自适应交易策略
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm">
              本策略使用高斯混合模型（GMM）识别市场状态，
              并动态调整仓位大小以获得最优的风险调整后收益。
            </p>
            <div className="text-sm text-muted-foreground">
              <strong>功能特点：</strong>
              <ul className="list-disc list-inside mt-2 space-y-1">
                <li>市场状态检测（趋势、震荡、风险）</li>
                <li>动态仓位管理</li>
                <li>基于技术指标的特征工程</li>
                <li>带性能指标的回测</li>
              </ul>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
