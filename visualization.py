"""
可视化模块 - 生成折线图、柱状图、饼图、地域分布图
"""
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
matplotlib.rcParams['axes.unicode_minus'] = False

import numpy as np
import os


class Visualizer:
    """数据可视化器"""

    def __init__(self, output_dir='output/charts'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
                       '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']

    def _save_figure(self, filename):
        """保存图表"""
        filepath = os.path.join(self.output_dir, filename)
        plt.tight_layout()
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        print(f"图表已保存: {filepath}")
        plt.close()

    # ==================== 时间维度图表 ====================
    
    def plot_daily_trend(self, daily_data):
        """日销售趋势折线图"""
        fig, ax1 = plt.subplots(figsize=(14, 6))
        
        x = range(len(daily_data))
        dates = daily_data['日期'].astype(str)
        
        # 销售额折线
        ax1.plot(x, daily_data['销售额'], color='#FF6B6B', linewidth=2, marker='o', markersize=4, label='销售额')
        ax1.set_xlabel('日期', fontsize=12)
        ax1.set_ylabel('销售额（元）', color='#FF6B6B', fontsize=12)
        ax1.tick_params(axis='y', labelcolor='#FF6B6B')
        
        # 订单数折线
        ax2 = ax1.twinx()
        ax2.plot(x, daily_data['订单数'], color='#4ECDC4', linewidth=2, marker='s', markersize=4, label='订单数')
        ax2.set_ylabel('订单数', color='#4ECDC4', fontsize=12)
        ax2.tick_params(axis='y', labelcolor='#4ECDC4')
        
        # 设置x轴标签
        step = max(1, len(daily_data) // 10)
        ax1.set_xticks(x[::step])
        ax1.set_xticklabels(dates[::step], rotation=45, ha='right')
        
        plt.title('日销售趋势分析', fontsize=16, fontweight='bold')
        
        # 图例
        lines1, labels1 = ax1.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        self._save_figure('daily_trend.png')

    def plot_monthly_trend(self, monthly_data):
        """月销售趋势柱状图"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = range(len(monthly_data))
        width = 0.35
        
        bars1 = ax.bar([i - width/2 for i in x], monthly_data['销售额'], width, 
                       label='销售额', color='#FF6B6B', alpha=0.8)
        
        ax2 = ax.twinx()
        bars2 = ax2.bar([i + width/2 for i in x], monthly_data['订单数'], width, 
                        label='订单数', color='#4ECDC4', alpha=0.8)
        
        ax.set_xlabel('月份', fontsize=12)
        ax.set_ylabel('销售额（元）', color='#FF6B6B', fontsize=12)
        ax2.set_ylabel('订单数', color='#4ECDC4', fontsize=12)
        
        ax.set_xticks(x)
        ax.set_xticklabels(monthly_data['月份'], rotation=45, ha='right')
        
        plt.title('月销售趋势分析', fontsize=16, fontweight='bold')
        
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        self._save_figure('monthly_trend.png')

    def plot_peak_hours(self, hourly_data):
        """高峰时段柱状图"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        hours = hourly_data['小时']
        orders = hourly_data['订单数']
        
        colors = ['#FF6B6B' if o == orders.max() else '#4ECDC4' for o in orders]
        
        bars = ax.bar(hours, orders, color=colors, alpha=0.8, edgecolor='white')
        
        ax.set_xlabel('小时', fontsize=12)
        ax.set_ylabel('订单数', fontsize=12)
        ax.set_title('24小时订单分布', fontsize=16, fontweight='bold')
        ax.set_xticks(range(0, 24))
        
        # 标注最高值
        max_idx = orders.idxmax()
        ax.annotate(f'高峰\n{orders[max_idx]}单', 
                    xy=(hours[max_idx], orders[max_idx]),
                    xytext=(hours[max_idx], orders[max_idx] + orders.max() * 0.1),
                    ha='center', fontsize=10, color='#FF6B6B', fontweight='bold')
        
        self._save_figure('peak_hours.png')

    def plot_weekday_analysis(self, weekday_data):
        """星期分析柱状图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        weekdays = weekday_data['星期名称']
        sales = weekday_data['销售额']
        
        colors = ['#FF6B6B' if s == sales.max() else '#96CEB4' if s == sales.min() else '#4ECDC4' 
                  for s in sales]
        
        bars = ax.bar(weekdays, sales, color=colors, alpha=0.8, edgecolor='white')
        
        ax.set_xlabel('星期', fontsize=12)
        ax.set_ylabel('销售额（元）', fontsize=12)
        ax.set_title('星期销售分布', fontsize=16, fontweight='bold')
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}',
                    ha='center', va='bottom', fontsize=9)
        
        self._save_figure('weekday_analysis.png')

    # ==================== 商品维度图表 ====================

    def plot_category_sales(self, category_data, title='商品类别销售排行', filename='category_sales.png'):
        """商品类别销售排行横向柱状图"""
        fig, ax = plt.subplots(figsize=(12, 8))
        
        categories = category_data['商品类别']
        values = category_data['总销售额'] if '总销售额' in category_data.columns else category_data['销售额']
        
        y_pos = range(len(categories))
        colors = self.colors[:len(categories)]
        
        bars = ax.barh(y_pos, values, color=colors, alpha=0.8, edgecolor='white')
        ax.set_yticks(y_pos)
        ax.set_yticklabels(categories)
        ax.invert_yaxis()
        
        ax.set_xlabel('销售额（元）', fontsize=12)
        ax.set_title(title, fontsize=16, fontweight='bold')
        
        # 添加数值标签
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                    f' {int(width):,}',
                    ha='left', va='center', fontsize=9)
        
        self._save_figure(filename)

    def plot_category_pie(self, category_data):
        """商品类别占比饼图"""
        fig, ax = plt.subplots(figsize=(10, 8))
        
        categories = category_data['商品类别']
        values = category_data['销售额占比'] if '销售额占比' in category_data.columns else category_data['总销售额']
        
        # 只显示TOP8，其余归为其他
        if len(categories) > 8:
            top8_values = values[:8]
            other_value = values[8:].sum()
            categories = list(categories[:8]) + ['其他']
            values = list(top8_values) + [other_value]
        
        colors = self.colors[:len(categories)]
        explode = [0.05 if i == 0 else 0 for i in range(len(categories))]
        
        wedges, texts, autotexts = ax.pie(values, labels=categories, autopct='%1.1f%%',
                                           colors=colors, explode=explode,
                                           shadow=True, startangle=90)
        
        ax.set_title('商品类别销售占比', fontsize=16, fontweight='bold')
        
        self._save_figure('category_pie.png')

    # ==================== 用户维度图表 ====================

    def plot_province_map(self, province_data):
        """省份销售分布横向柱状图（替代地图）"""
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # 取TOP15省份
        top15 = province_data.head(15)
        provinces = top15['省份']
        sales = top15['总销售额']
        
        y_pos = range(len(provinces))
        colors = plt.cm.RdYlGn(np.linspace(0.2, 0.8, len(provinces)))[::-1]
        
        bars = ax.barh(y_pos, sales, color=colors, alpha=0.8, edgecolor='white')
        ax.set_yticks(y_pos)
        ax.set_yticklabels(provinces)
        ax.invert_yaxis()
        
        ax.set_xlabel('销售额（元）', fontsize=12)
        ax.set_title('省份销售分布TOP15', fontsize=16, fontweight='bold')
        
        # 添加数值标签
        for i, bar in enumerate(bars):
            width = bar.get_width()
            percentage = top15.iloc[i]['销售额占比']
            ax.text(width, bar.get_y() + bar.get_height()/2.,
                    f' {int(width):,} ({percentage:.1f}%)',
                    ha='left', va='center', fontsize=9)
        
        self._save_figure('province_distribution.png')

    def plot_user_value_distribution(self, value_data):
        """用户价值分布饼图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        # 用户数占比
        labels = value_data['消费层级']
        user_counts = value_data['用户数']
        colors = self.colors[:len(labels)]
        
        ax1.pie(user_counts, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('用户数量分布', fontsize=14, fontweight='bold')
        
        # 消费金额占比
        amounts = value_data['总消费金额']
        ax2.pie(amounts, labels=labels, autopct='%1.1f%%', colors=colors, startangle=90)
        ax2.set_title('消费金额分布', fontsize=14, fontweight='bold')
        
        plt.suptitle('用户价值分层分析', fontsize=16, fontweight='bold')
        self._save_figure('user_value_distribution.png')

    # ==================== 交易维度图表 ====================

    def plot_payment_pie(self, payment_data):
        """支付方式占比饼图"""
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        methods = payment_data['支付方式']
        order_pcts = payment_data['订单占比']
        amount_pcts = payment_data['金额占比']
        colors = self.colors[:len(methods)]
        
        # 订单占比
        ax1.pie(order_pcts, labels=methods, autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('订单数占比', fontsize=14, fontweight='bold')
        
        # 金额占比
        ax2.pie(amount_pcts, labels=methods, autopct='%1.1f%%', colors=colors, startangle=90)
        ax2.set_title('支付金额占比', fontsize=14, fontweight='bold')
        
        plt.suptitle('支付方式分布', fontsize=16, fontweight='bold')
        self._save_figure('payment_distribution.png')

    def plot_order_value_distribution(self, value_data):
        """订单金额分布图"""
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ranges = value_data['金额区间']
        order_pcts = value_data['订单占比']
        
        colors = ['#FF6B6B' if p == order_pcts.max() else '#4ECDC4' for p in order_pcts]
        bars = ax.bar(ranges, order_pcts, color=colors, alpha=0.8, edgecolor='white')
        
        ax.set_xlabel('金额区间', fontsize=12)
        ax.set_ylabel('订单占比（%）', fontsize=12)
        ax.set_title('订单金额分布', fontsize=16, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.1f}%',
                    ha='center', va='bottom', fontsize=9)
        
        self._save_figure('order_value_distribution.png')

    def plot_repurchase_analysis(self, repurchase_data):
        """复购分析柱状图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        
        groups = repurchase_data['购买频次分组']
        users = repurchase_data['用户数']
        
        colors = plt.cm.Blues(np.linspace(0.4, 0.9, len(groups)))
        bars = ax.bar(groups, users, color=colors, alpha=0.8, edgecolor='white')
        
        ax.set_xlabel('购买频次', fontsize=12)
        ax.set_ylabel('用户数', fontsize=12)
        ax.set_title('用户购买频次分布', fontsize=16, fontweight='bold')
        
        # 添加数值标签
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', fontsize=10)
        
        self._save_figure('repurchase_analysis.png')

    # ==================== 综合报表图表 ====================

    def plot_kpi_dashboard(self, kpi_data):
        """KPI指标仪表板"""
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)

        # 核心指标文本展示
        ax1 = fig.add_subplot(gs[0, :])
        ax1.axis('off')

        # 使用RMB代替¥符号避免显示问题
        total_sales = kpi_data.get('总销售额', 0)
        total_orders = kpi_data.get('总订单数', 0)
        total_users = kpi_data.get('总用户数', 0)
        avg_order_value = kpi_data.get('平均客单价', kpi_data.get('整体客单价', 0))
        repurchase_rate = kpi_data.get('复购率', 0)

        kpi_text = (
            f"核心销售指标\n\n"
            f"总销售额: RMB {total_sales:,.2f}\n"
            f"总订单数: {total_orders:,}\n"
            f"总用户数: {total_users:,}\n"
            f"平均客单价: RMB {avg_order_value:,.2f}\n"
            f"复购率: {repurchase_rate:.2f}%"
        )

        ax1.text(0.5, 0.5, kpi_text, transform=ax1.transAxes, fontsize=14,
                verticalalignment='center', horizontalalignment='center',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        ax1.set_title('电商销售数据核心指标看板', fontsize=18, fontweight='bold', pad=20)

        # 添加各维度的小型汇总图表
        # 这里可以添加更多子图来丰富看板内容

        self._save_figure('kpi_dashboard.png')
