"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Database,
  Brain,
  PlayCircle,
  BarChart3,
  Activity,
} from "lucide-react";
import { cn } from "@/lib/utils";

const navigation = [
  { name: "仪表盘", href: "/", icon: LayoutDashboard },
  { name: "数据查询", href: "/data", icon: Database },
  { name: "模型管理", href: "/models", icon: Brain },
  { name: "回测", href: "/backtest", icon: PlayCircle },
  { name: "结果查看", href: "/results", icon: BarChart3 },
  { name: "市场状态", href: "/status", icon: Activity },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <div className="flex h-full w-64 flex-col border-r bg-background">
      <div className="flex h-16 items-center border-b px-6">
        <Link href="/" className="flex items-center gap-2">
          <Brain className="h-6 w-6" />
          <span className="text-lg font-semibold">GMM 交易策略</span>
        </Link>
      </div>
      <nav className="flex-1 space-y-1 p-4">
        {navigation.map((item) => {
          const isActive = pathname === item.href || pathname?.startsWith(`${item.href}/`);
          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <item.icon className="h-5 w-5" />
              {item.name}
            </Link>
          );
        })}
      </nav>
      <div className="border-t p-4">
        <div className="text-xs text-muted-foreground">
          GMM 交易策略 v1.0
        </div>
      </div>
    </div>
  );
}
