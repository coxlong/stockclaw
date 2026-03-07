"use client";

import { useState, useRef, useEffect } from "react";
import { Search, X, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";

interface StockItem {
  symbol: string;
  name: string;
  type: "stock" | "index";
  market?: string;
}

// 热门股票列表
const POPULAR_STOCKS: StockItem[] = [
  { symbol: "000001", name: "平安银行", type: "stock", market: "SZ" },
  { symbol: "000002", name: "万科A", type: "stock", market: "SZ" },
  { symbol: "000858", name: "五粮液", type: "stock", market: "SZ" },
  { symbol: "002594", name: "比亚迪", type: "stock", market: "SZ" },
  { symbol: "300750", name: "宁德时代", type: "stock", market: "SZ" },
  { symbol: "600000", name: "浦发银行", type: "stock", market: "SH" },
  { symbol: "600519", name: "贵州茅台", type: "stock", market: "SH" },
  { symbol: "600036", name: "招商银行", type: "stock", market: "SH" },
  { symbol: "601318", name: "中国平安", type: "stock", market: "SH" },
  { symbol: "601012", name: "隆基绿能", type: "stock", market: "SH" },
];

const POPULAR_INDEXES: StockItem[] = [
  { symbol: "000001", name: "上证指数", type: "index" },
  { symbol: "000300", name: "沪深300", type: "index" },
  { symbol: "000905", name: "中证500", type: "index" },
  { symbol: "399001", name: "深证成指", type: "index" },
  { symbol: "399006", name: "创业板指", type: "index" },
  { symbol: "399005", name: "中小板指", type: "index" },
];

interface StockSearchProps {
  value: string;
  onChange: (value: string) => void;
  onSelect?: (item: StockItem) => void;
  dataType: "stock" | "index";
  placeholder?: string;
}

export function StockSearch({
  value,
  onChange,
  onSelect,
  dataType,
  placeholder = "输入股票代码或名称",
}: StockSearchProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState(value);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  const items = dataType === "stock" ? POPULAR_STOCKS : POPULAR_INDEXES;

  const filteredItems = items.filter(
    (item) =>
      item.symbol.includes(searchQuery) ||
      item.name.toLowerCase().includes(searchQuery.toLowerCase())
  );

  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        containerRef.current &&
        !containerRef.current.contains(event.target as Node)
      ) {
        setIsOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  useEffect(() => {
    setSearchQuery(value);
  }, [value]);

  const handleSelect = (item: StockItem) => {
    onChange(item.symbol);
    onSelect?.(item);
    setIsOpen(false);
    setSearchQuery(item.symbol);
  };

  const handleClear = () => {
    setSearchQuery("");
    onChange("");
    inputRef.current?.focus();
  };

  return (
    <div ref={containerRef} className="relative">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          ref={inputRef}
          value={searchQuery}
          onChange={(e) => {
            setSearchQuery(e.target.value);
            onChange(e.target.value);
          }}
          onFocus={() => setIsOpen(true)}
          placeholder={placeholder}
          className="pl-9 pr-9"
        />
        {searchQuery && (
          <Button
            variant="ghost"
            size="icon"
            className="absolute right-1 top-1/2 h-6 w-6 -translate-y-1/2"
            onClick={handleClear}
          >
            <X className="h-3 w-3" />
          </Button>
        )}
      </div>

      {isOpen && (
        <div className="absolute z-50 mt-1 w-full rounded-md border bg-popover p-1 shadow-md">
          <div className="px-2 py-1.5 text-xs font-semibold text-muted-foreground">
            {searchQuery ? "搜索结果" : "热门推荐"}
          </div>
          <div className="max-h-[200px] overflow-auto">
            {filteredItems.length === 0 ? (
              <div className="px-2 py-4 text-center text-sm text-muted-foreground">
                未找到匹配的股票
              </div>
            ) : (
              filteredItems.map((item) => (
                <button
                  key={`${item.type}-${item.symbol}`}
                  className="flex w-full items-center justify-between rounded-sm px-2 py-1.5 text-sm hover:bg-accent"
                  onClick={() => handleSelect(item)}
                >
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-medium">{item.symbol}</span>
                    <span className="text-muted-foreground">{item.name}</span>
                  </div>
                  {item.market && (
                    <span className="text-xs text-muted-foreground">
                      {item.market}
                    </span>
                  )}
                </button>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
