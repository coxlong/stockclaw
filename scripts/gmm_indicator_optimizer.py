"""
GMM指标组合优化器 - 针对腾讯股票验证最佳指标组合

该脚本用于：
1. 测试不同技术指标组合对GMM聚类效果的影响
2. 评估各组合在回测中的表现
3. 生成对比报告，找出最佳指标组合
"""

import warnings
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import pandas_ta as ta
from backtesting import Backtest, Strategy
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")


@dataclass
class BacktestResult:
    """回测结果"""
    indicator_name: str
    n_components: int
    return_pct: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    trades: int
    avg_trade: float
    equity_final: float
    state_distribution: Dict[str, float] = field(default_factory=dict)


# 预定义的指标组合
INDICATOR_COMBINATIONS = {
    "基础组合(动量+趋势)": {
        "features": ["rsi", "macd_hist", "price_deviation", "stoch_k"],
        "description": "RSI(动量) + MACD(趋势) + 价格乖离率 + 随机指标K值"
    },
    "波动组合(波动+趋势)": {
        "features": ["bb_width", "atr_norm", "price_deviation", "macd_hist"],
        "description": "布林带宽度 + ATR + 价格乖离率 + MACD"
    },
    "量能组合(量能+动量)": {
        "features": ["volume_change", "obv_slope", "rsi", "stoch_k"],
        "description": "成交量变化 + OBV斜率 + RSI + 随机指标"
    },
    "经典四指标": {
        "features": ["rsi", "macd_hist", "bb_width", "atr_norm"],
        "description": "RSI + MACD + 布林带宽度 + ATR"
    },
    "动量趋势量能": {
        "features": ["rsi", "macd_hist", "price_deviation", "volume_change"],
        "description": "RSI + MACD + 价格乖离率 + 成交量变化"
    },
    "全量8指标": {
        "features": ["rsi", "macd_hist", "bb_width", "price_deviation",
                     "atr_norm", "stoch_k", "obv_slope", "volume_change"],
        "description": "全部8个技术指标"
    },
    "精简5指标": {
        "features": ["rsi", "macd_hist", "bb_width", "price_deviation", "atr_norm"],
        "description": "RSI + MACD + 布林带宽度 + 价格乖离率 + ATR"
    },
    "风险感知组合": {
        "features": ["atr_norm", "bb_width", "volume_change", "price_deviation"],
        "description": "ATR + 布林带宽度 + 成交量变化 + 价格乖离率"
    },
}


class FeatureEngineer:
    """特征工程类 - 计算所有技术指标"""

    def calculate_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算所有技术指标"""
        features_df = pd.DataFrame(index=df.index)

        # 1. RSI (动量)
        features_df["rsi"] = df.ta.rsi(close="close", length=14)

        # 2. MACD (趋势)
        macd_df = df.ta.macd(close="close", fast=12, slow=26, signal=9)
        features_df["macd_hist"] = macd_df["MACDh_12_26_9"]

        # 3. 布林带宽度 (波动)
        bbands_df = df.ta.bbands(close="close", length=20, std=2)
        upper_col = [c for c in bbands_df.columns if c.startswith("BBU_20_")][0]
        middle_col = [c for c in bbands_df.columns if c.startswith("BBM_20_")][0]
        lower_col = [c for c in bbands_df.columns if c.startswith("BBL_20_")][0]
        features_df["bb_width"] = (bbands_df[upper_col] - bbands_df[lower_col]) / bbands_df[middle_col]

        # 4. 价格乖离率 (趋势)
        features_df["price_deviation"] = df["close"] / bbands_df[middle_col] - 1

        # 5. ATR (波动)
        features_df["atr"] = df.ta.atr(high="high", low="low", close="close", length=14)
        features_df["atr_norm"] = features_df["atr"] / df["close"]

        # 6. 随机指标K值 (动量)
        stoch_df = df.ta.stoch(high="high", low="low", close="close", k=14, d=3)
        features_df["stoch_k"] = stoch_df["STOCHk_14_3_3"]

        # 7. OBV斜率 (量能)
        obv = df.ta.obv(close="close", volume="volume")
        features_df["obv_slope"] = obv.rolling(window=20).apply(
            lambda x: np.polyfit(range(len(x)), x, 1)[0], raw=True
        )

        # 8. 成交量变化率 (量能)
        volume_sma = df["volume"].rolling(window=20).mean()
        features_df["volume_change"] = df["volume"] / volume_sma - 1

        return features_df

    def extract_features(self, df: pd.DataFrame, feature_list: List[str]) -> pd.DataFrame:
        """提取指定特征列表"""
        all_features = self.calculate_all_features(df)
        selected = all_features[feature_list].copy()
        return selected.dropna()


class GMMStateDetector:
    """GMM状态检测器"""

    STATE_TREND = "trend"
    STATE_OSCILLATION = "oscillation"
    STATE_RISK = "risk"

    def __init__(self, n_components: int = 3, random_state: int = 42):
        self.n_components = n_components
        self.random_state = random_state
        self.gmm: Optional[GaussianMixture] = None
        self.state_labels: Dict[int, str] = {}
        self.scaler = StandardScaler()
        self.is_fitted = False

    def fit(self, features_df: pd.DataFrame) -> "GMMStateDetector":
        """训练GMM模型"""
        # 标准化
        X = self.scaler.fit_transform(features_df.values)

        # 训练GMM
        self.gmm = GaussianMixture(
            n_components=self.n_components,
            max_iter=200,
            random_state=self.random_state,
            covariance_type="full",
        )
        self.gmm.fit(X)
        self.is_fitted = True

        # 自动标记状态
        self._auto_label_states(features_df)
        return self

    def _auto_label_states(self, features_df: pd.DataFrame) -> None:
        """根据特征统计自动标记状态 - 改进版，确保所有组件都被标记"""
        X = self.scaler.transform(features_df.values)
        labels = self.gmm.predict(X)

        component_stats = []
        for i in range(self.n_components):
            mask = labels == i
            if mask.sum() == 0:
                continue

            component_data = features_df[mask]
            stats = {
                "component": i,
                "mean_price_dev": component_data["price_deviation"].mean() if "price_deviation" in component_data.columns else 0,
                "mean_bb_width": component_data["bb_width"].mean() if "bb_width" in component_data.columns else 0,
                "mean_atr_norm": component_data["atr_norm"].mean() if "atr_norm" in component_data.columns else 0,
                "mean_volume_change": component_data["volume_change"].mean() if "volume_change" in component_data.columns else 0,
                "mean_rsi": component_data["rsi"].mean() if "rsi" in component_data.columns else 50,
                "count": mask.sum(),
            }
            component_stats.append(stats)

        # 标记状态
        self.state_labels = {}

        # 策略1: 按价格乖离率排序（趋势强度）- 如果有该特征
        remaining = component_stats.copy()
        if remaining and "price_deviation" in features_df.columns:
            remaining.sort(key=lambda x: abs(x["mean_price_dev"]), reverse=True)
            self.state_labels[remaining[0]["component"]] = self.STATE_TREND
            remaining = [s for s in remaining if s["component"] not in self.state_labels]

        # 策略2: 按ATR排序（风险）- 如果有该特征且还有未标记的组件
        if remaining and "atr_norm" in features_df.columns:
            remaining.sort(key=lambda x: x["mean_atr_norm"], reverse=True)
            self.state_labels[remaining[0]["component"]] = self.STATE_RISK
            remaining = [s for s in remaining if s["component"] not in self.state_labels]

        # 策略3: 按布林带宽度排序（波动）- 如果有该特征且还有未标记的组件
        if remaining and "bb_width" in features_df.columns:
            remaining.sort(key=lambda x: x["mean_bb_width"], reverse=True)
            self.state_labels[remaining[0]["component"]] = self.STATE_RISK
            remaining = [s for s in remaining if s["component"] not in self.state_labels]

        # 策略4: 按成交量变化排序（活跃度）- 如果有该特征且还有未标记的组件
        if remaining and "volume_change" in features_df.columns:
            remaining.sort(key=lambda x: abs(x["mean_volume_change"]), reverse=True)
            self.state_labels[remaining[0]["component"]] = self.STATE_RISK
            remaining = [s for s in remaining if s["component"] not in self.state_labels]

        # 剩余全部标记为震荡市
        for stats in component_stats:
            comp = stats["component"]
            if comp not in self.state_labels:
                self.state_labels[comp] = self.STATE_OSCILLATION

    def predict_proba(self, features_df: pd.DataFrame) -> np.ndarray:
        """预测状态概率"""
        X = self.scaler.transform(features_df.values)
        return self.gmm.predict_proba(X)

    def predict(self, features_df: pd.DataFrame) -> np.ndarray:
        """预测状态"""
        X = self.scaler.transform(features_df.values)
        return self.gmm.predict(X)

    def get_state_probabilities(self, features_df: pd.DataFrame) -> Dict[str, np.ndarray]:
        """获取各状态概率"""
        probs = self.predict_proba(features_df)
        result = {}
        for comp_idx, state_label in self.state_labels.items():
            result[state_label] = probs[:, comp_idx]
        return result


def create_gmm_strategy(feature_cols: List[str], n_components: int = 3,
                        train_days: int = 252, retrain_freq: int = 63,
                        trade_start_date: pd.Timestamp = None):
    """动态创建GMM策略类（使用滚动窗口训练，避免数据泄露）

    Args:
        feature_cols: 特征列列表
        n_components: GMM组件数
        train_days: 训练窗口天数（默认252天≈1年）
        retrain_freq: 重新训练频率（默认63天≈1季度）
        trade_start_date: 交易开始日期，在此之前只训练不交易
    """

    class DynamicGMMStrategy(Strategy):
        """GMM动态仓位策略 - 滚动训练版本"""

        def init(self):
            """初始化策略 - 只准备数据，不训练模型"""
            # 准备数据
            df = pd.DataFrame({
                "open": self.data.Open,
                "high": self.data.High,
                "low": self.data.Low,
                "close": self.data.Close,
                "volume": self.data.Volume,
            }, index=self.data.index)

            # 计算所有特征
            engineer = FeatureEngineer()
            self.all_features = engineer.calculate_all_features(df)
            self.feature_cols = feature_cols
            self.n_components = n_components
            self.train_days = train_days
            self.retrain_freq = retrain_freq
            self.trade_start_date = trade_start_date

            # 初始化GMM检测器
            self.detector = None
            self.last_train_idx = -1

            # 找到交易开始索引
            if trade_start_date is not None:
                # 找到大于等于trade_start_date的第一个索引
                mask = self.data.index >= trade_start_date
                if mask.any():
                    self.trade_start_idx = mask.argmax()
                else:
                    self.trade_start_idx = len(self.data)  # 如果都在之前，则不交易
            else:
                self.trade_start_idx = 0  # 从头开始交易

        def next(self):
            """交易逻辑 - 滚动训练GMM"""
            current_idx = len(self.data) - 1

            # 如果还没到交易开始日期，不交易（但继续训练模型）
            if current_idx < self.trade_start_idx:
                # 仍然训练模型，但不交易
                need_train = (
                    self.detector is None or
                    current_idx - self.last_train_idx >= self.retrain_freq
                )

                if need_train and current_idx >= self.train_days:
                    train_start = max(0, current_idx - self.train_days)
                    train_end = current_idx
                    train_features = self.all_features.iloc[train_start:train_end][self.feature_cols].dropna()

                    if len(train_features) >= 30:
                        self.detector = GMMStateDetector(n_components=self.n_components)
                        self.detector.fit(train_features)
                        self.last_train_idx = current_idx
                return

            # 检查是否需要重新训练
            need_train = (
                self.detector is None or
                current_idx - self.last_train_idx >= self.retrain_freq
            )

            if need_train and current_idx >= self.train_days:
                # 使用过去train_days天的数据训练GMM
                train_start = max(0, current_idx - self.train_days)
                train_end = current_idx

                # 获取训练数据
                train_features = self.all_features.iloc[train_start:train_end][self.feature_cols].dropna()

                if len(train_features) >= 30:  # 至少需要30个样本
                    # 训练GMM（只用历史数据，无数据泄露）
                    self.detector = GMMStateDetector(n_components=self.n_components)
                    self.detector.fit(train_features)
                    self.last_train_idx = current_idx

            # 如果有训练好的模型，计算当前状态
            target = 0.3  # 默认仓位
            if self.detector is not None:
                try:
                    # 获取当前特征
                    current_features = self.all_features.iloc[[current_idx]][self.feature_cols]

                    # 检查是否有NaN
                    if not current_features.isna().any().any():
                        # 预测状态概率
                        state_probs = self.detector.get_state_probabilities(current_features)
                        trend_prob = state_probs.get("trend", [0])[0] if "trend" in state_probs else 0
                        oscillation_prob = state_probs.get("oscillation", [0])[0] if "oscillation" in state_probs else 0
                        risk_prob = state_probs.get("risk", [0])[0] if "risk" in state_probs else 0

                        # 计算目标仓位（限制在0-1之间）
                        position_trend = 0.8
                        position_oscillation = 0.3
                        position_risk = 0.05

                        target = trend_prob * position_trend + oscillation_prob * position_oscillation + risk_prob * position_risk
                        target = max(0.0, min(1.0, target))  # 确保仓位在0-100%之间
                except Exception:
                    target = 0.3  # 出错时使用默认仓位

            # 执行交易
            current_price = self.data.Close[-1]
            target_value = self.equity * target
            current_value = self.position.size * current_price if self.position else 0

            threshold = 0.03
            diff_pct = abs(target_value - current_value) / self.equity if self.equity > 0 else 0

            if diff_pct > threshold:
                if target_value > current_value:
                    # 买入 - 限制单次不超过20%资金，避免过度集中
                    size = min((target_value - current_value) / self.equity, 0.2)
                    if 0 < size <= 1:
                        self.buy(size=size)
                else:
                    if self.position.size > 0 and current_value > 0:
                        # 卖出 - 限制单次不超过50%持仓
                        size = min((current_value - target_value) / current_value, 0.5)
                        if 0 < size <= 1:
                            self.sell(size=size)

    return DynamicGMMStrategy


def fetch_tencent_data(start_date: str = "20200101", end_date: str = None) -> pd.DataFrame:
    """获取腾讯股票数据 (00700.HK)"""
    print(f"正在获取腾讯股票数据 ({start_date} 至 {end_date or '今天'})...")

    # 尝试使用yfinance获取数据
    try:
        import yfinance as yf
        ticker = yf.Ticker("0700.HK")
        start = pd.to_datetime(start_date)
        end = pd.to_datetime(end_date) if end_date else datetime.now()
        df = ticker.history(start=start, end=end)

        # 标准化列名
        df = df.rename(columns={
            "Open": "open",
            "Close": "close",
            "High": "high",
            "Low": "low",
            "Volume": "volume",
        })

        # 移除时区信息
        df.index = df.index.tz_localize(None)
        df.index.name = "date"

        print(f"从yfinance获取到 {len(df)} 条数据")
        print(f"时间范围: {df.index[0].date()} 至 {df.index[-1].date()}")
        return df

    except Exception as e:
        print(f"yfinance获取失败: {e}")

    raise RuntimeError("无法获取股票数据，请检查网络连接")


def evaluate_indicator_combination(
    data: pd.DataFrame,
    combo_name: str,
    combo_config: Dict,
    n_components: int = 3,
    cash: float = 100000,
    commission: float = 0.001,
    trade_start_date: pd.Timestamp = None,
) -> Optional[BacktestResult]:
    """评估单个指标组合

    Args:
        data: 完整数据（从上市开始）
        combo_name: 组合名称
        combo_config: 组合配置
        n_components: GMM组件数
        cash: 初始资金
        commission: 佣金率
        trade_start_date: 交易开始日期（从这一天开始交易）
    """

    feature_list = combo_config["features"]
    print(f"\n{'='*60}")
    print(f"评估组合: {combo_name}")
    print(f"特征: {combo_config['description']}")
    if trade_start_date:
        print(f"交易开始日期: {trade_start_date.date()}")
    print(f"{'='*60}")

    try:
        # 准备数据
        prepared_data = data.reset_index().rename(columns={
            "date": "Date",
            "open": "Open",
            "high": "High",
            "low": "Low",
            "close": "Close",
            "volume": "Volume",
        }).set_index("Date")

        # 创建策略类（传入交易开始日期）
        StrategyClass = create_gmm_strategy(feature_list, n_components, trade_start_date=trade_start_date)

        # 运行回测（从交易开始日期开始）
        bt = Backtest(
            prepared_data,
            StrategyClass,
            cash=cash,
            commission=commission,
        )

        results = bt.run()

        # 计算状态分布（只用训练期的数据）
        engineer = FeatureEngineer()
        if trade_start_date:
            train_data = data[data.index < trade_start_date]
            if len(train_data) > 100:
                features_df = engineer.extract_features(train_data, feature_list)
            else:
                features_df = engineer.extract_features(data, feature_list)
        else:
            features_df = engineer.extract_features(data, feature_list)

        detector = GMMStateDetector(n_components=n_components)
        detector.fit(features_df)

        states = detector.predict(features_df)
        state_counts = pd.Series(states).value_counts()
        state_dist = {
            detector.state_labels.get(k, f"state_{k}"): v / len(states)
            for k, v in state_counts.items()
        }

        result = BacktestResult(
            indicator_name=combo_name,
            n_components=n_components,
            return_pct=results["Return [%]"],
            sharpe_ratio=results["Sharpe Ratio"] if not pd.isna(results["Sharpe Ratio"]) else 0,
            max_drawdown=results["Max. Drawdown [%]"],
            win_rate=results["Win Rate [%]"] if not pd.isna(results["Win Rate [%]"]) else 0,
            trades=results["# Trades"],
            avg_trade=results["Avg. Trade [%]"] if not pd.isna(results["Avg. Trade [%]"]) else 0,
            equity_final=results["Equity Final [$]"],
            state_distribution=state_dist,
        )

        print(f"回测结果:")
        print(f"  收益率: {result.return_pct:.2f}%")
        print(f"  夏普比率: {result.sharpe_ratio:.3f}")
        print(f"  最大回撤: {result.max_drawdown:.2f}%")
        print(f"  胜率: {result.win_rate:.2f}%")
        print(f"  交易次数: {result.trades}")
        print(f"  平均收益/笔: {result.avg_trade:.2f}%")
        print(f"  状态分布: {state_dist}")

        return result

    except Exception as e:
        print(f"评估失败: {e}")
        import traceback
        traceback.print_exc()
        return None


def run_indicator_comparison(
    train_start_date: str = "20040101",  # 腾讯2004年上市
    trade_start_date: str = None,  # 交易开始日期（默认5年前）
    end_date: str = None,
    output_dir: str = "output/gmm_optimizer"
) -> pd.DataFrame:
    """运行指标组合对比测试

    Args:
        train_start_date: 训练数据开始日期（从上市开始）
        trade_start_date: 交易开始日期（默认5年前）
        end_date: 结束日期
        output_dir: 输出目录
    """

    print("\n" + "="*70)
    print("GMM指标组合优化器 - 腾讯股票(00700.HK)")
    print("="*70)

    # 计算交易开始日期（默认5年前）
    if trade_start_date is None:
        trade_start = datetime.now() - pd.Timedelta(days=5*365)
        trade_start_date = trade_start.strftime("%Y%m%d")

    print(f"训练数据起始: {train_start_date}")
    print(f"交易开始日期: {trade_start_date}")
    print(f"数据结束日期: {end_date or '今天'}")

    # 获取完整数据（从上市到结束）
    data = fetch_tencent_data(train_start_date, end_date)

    # 创建输出目录
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    # 存储所有结果
    all_results: List[BacktestResult] = []

    # 转换交易开始日期为Timestamp
    trade_start_ts = pd.to_datetime(trade_start_date) if trade_start_date else None

    # 测试每个指标组合
    for combo_name, combo_config in INDICATOR_COMBINATIONS.items():
        result = evaluate_indicator_combination(
            data, combo_name, combo_config,
            trade_start_date=trade_start_ts
        )
        if result:
            all_results.append(result)

    # 生成对比报告
    return generate_comparison_report(all_results, output_path)


def generate_comparison_report(results: List[BacktestResult], output_path: Path) -> pd.DataFrame:
    """生成对比报告"""

    if not results:
        print("\n没有有效的回测结果!")
        return pd.DataFrame()

    print("\n" + "="*70)
    print("对比报告汇总")
    print("="*70)

    # 创建结果DataFrame
    df = pd.DataFrame([
        {
            "指标组合": r.indicator_name,
            "收益率(%)": r.return_pct,
            "夏普比率": r.sharpe_ratio,
            "最大回撤(%)": r.max_drawdown,
            "胜率(%)": r.win_rate,
            "交易次数": r.trades,
            "平均收益/笔(%)": r.avg_trade,
            "最终权益": r.equity_final,
            "趋势市占比": r.state_distribution.get("trend", 0) * 100,
            "震荡市占比": r.state_distribution.get("oscillation", 0) * 100,
            "风险市占比": r.state_distribution.get("risk", 0) * 100,
        }
        for r in results
    ])

    # 排序：按夏普比率降序
    df_sorted = df.sort_values("夏普比率", ascending=False)

    print("\n按夏普比率排序:")
    print(df_sorted.to_string(index=False))

    # 找出最佳组合
    best_sharpe = df.loc[df["夏普比率"].idxmax()]
    best_return = df.loc[df["收益率(%)"].idxmax()]
    best_drawdown = df.loc[df["最大回撤(%)"].idxmax()]  # 最大回撤是负数，越大越好

    print("\n" + "="*70)
    print("最佳组合分析")
    print("="*70)
    print(f"\n【最高夏普比率】")
    print(f"  组合: {best_sharpe['指标组合']}")
    print(f"  夏普比率: {best_sharpe['夏普比率']:.3f}")
    print(f"  收益率: {best_sharpe['收益率(%)']:.2f}%")
    print(f"  最大回撤: {best_sharpe['最大回撤(%)']:.2f}%")

    print(f"\n【最高收益率】")
    print(f"  组合: {best_return['指标组合']}")
    print(f"  收益率: {best_return['收益率(%)']:.2f}%")
    print(f"  夏普比率: {best_return['夏普比率']:.3f}")

    print(f"\n【最小回撤(最稳健)】")
    print(f"  组合: {best_drawdown['指标组合']}")
    print(f"  最大回撤: {best_drawdown['最大回撤(%)']:.2f}%")
    print(f"  夏普比率: {best_drawdown['夏普比率']:.3f}")

    # 保存报告
    report_path = output_path / "gmm_indicator_comparison_report.csv"
    df_sorted.to_csv(report_path, index=False, encoding="utf-8-sig")
    print(f"\n报告已保存: {report_path}")

    # 生成详细分析报告
    generate_detailed_analysis(results, output_path)

    return df_sorted


def generate_detailed_analysis(results: List[BacktestResult], output_path: Path) -> None:
    """生成详细分析报告"""

    report_lines = [
        "# GMM指标组合优化报告",
        "",
        f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"测试股票: 腾讯控股 (00700.HK)",
        "",
        "## 测试的指标组合",
        "",
    ]

    for name, config in INDICATOR_COMBINATIONS.items():
        report_lines.append(f"### {name}")
        report_lines.append(f"- {config['description']}")
        report_lines.append("")

    report_lines.extend([
        "## 回测结果对比",
        "",
    ])

    # 按夏普比率排序
    sorted_results = sorted(results, key=lambda x: x.sharpe_ratio, reverse=True)

    for i, r in enumerate(sorted_results, 1):
        report_lines.extend([
            f"### 第{i}名: {r.indicator_name}",
            "",
            f"- **收益率**: {r.return_pct:.2f}%",
            f"- **夏普比率**: {r.sharpe_ratio:.3f}",
            f"- **最大回撤**: {r.max_drawdown:.2f}%",
            f"- **胜率**: {r.win_rate:.2f}%",
            f"- **交易次数**: {r.trades}",
            f"- **平均收益/笔**: {r.avg_trade:.2f}%",
            "",
            "**状态分布**:",
            f"- 趋势市: {r.state_distribution.get('trend', 0)*100:.1f}%",
            f"- 震荡市: {r.state_distribution.get('oscillation', 0)*100:.1f}%",
            f"- 风险市: {r.state_distribution.get('risk', 0)*100:.1f}%",
            "",
        ])

    # 结论
    report_lines.extend([
        "## 结论与建议",
        "",
        "根据回测结果，建议:",
        "",
    ])

    if sorted_results:
        best = sorted_results[0]
        report_lines.extend([
            f"1. **最佳指标组合**: {best.indicator_name}",
            f"   - 该组合在夏普比率和风险调整后收益方面表现最佳",
            f"   - 夏普比率达到 {best.sharpe_ratio:.3f}",
            "",
            "2. **指标选择建议**:",
        ])

        # 分析最佳组合的特征
        best_features = INDICATOR_COMBINATIONS[best.indicator_name]["features"]
        report_lines.append(f"   - 核心指标: {', '.join(best_features)}")

        # 特征分析
        feature_analysis = []
        if "rsi" in best_features:
            feature_analysis.append("RSI用于识别动量变化")
        if "macd_hist" in best_features:
            feature_analysis.append("MACD柱状图捕捉趋势转折")
        if "bb_width" in best_features:
            feature_analysis.append("布林带宽度衡量波动率")
        if "atr_norm" in best_features:
            feature_analysis.append("ATR评估真实波动范围")
        if "price_deviation" in best_features:
            feature_analysis.append("价格乖离率判断超买超卖")
        if "volume_change" in best_features:
            feature_analysis.append("成交量变化确认趋势强度")

        for analysis in feature_analysis:
            report_lines.append(f"   - {analysis}")

    report_lines.extend([
        "",
        "3. **注意事项**:",
        "   - 回测结果基于历史数据，不代表未来表现",
        "   - 建议结合基本面分析使用",
        "   - 实际交易中需考虑滑点和流动性",
        "",
    ])

    # 保存报告
    report_file = output_path / "gmm_indicator_analysis_report.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines))

    print(f"详细分析报告已保存: {report_file}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="GMM指标组合优化器")
    parser.add_argument("--train-start", default="20040101", help="训练数据开始日期 (YYYYMMDD)，默认2004年腾讯上市")
    parser.add_argument("--trade-start", default=None, help="交易开始日期 (YYYYMMDD)，默认5年前")
    parser.add_argument("--end", default=None, help="结束日期 (YYYYMMDD)")
    parser.add_argument("--output", default="output/gmm_optimizer", help="输出目录")

    args = parser.parse_args()

    # 运行对比测试
    results_df = run_indicator_comparison(
        train_start_date=args.train_start,
        trade_start_date=args.trade_start,
        end_date=args.end,
        output_dir=args.output,
    )

    if not results_df.empty:
        print("\n" + "="*70)
        print("测试完成!")
        print(f"最佳指标组合: {results_df.iloc[0]['指标组合']}")
        print(f"夏普比率: {results_df.iloc[0]['夏普比率']:.3f}")
        print("="*70)


if __name__ == "__main__":
    main()
