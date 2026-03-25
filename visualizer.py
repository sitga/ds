import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import pandas as pd
import numpy as np
import os

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

class Visualizer:
    def __init__(self, output_dir='charts'):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', 
                       '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']
    
    def save_chart(self, fig, filename):
        filepath = os.path.join(self.output_dir, filename)
        fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        print(f'图表已保存: {filepath}')
        return filepath
    
    def plot_line_chart(self, data, x_col, y_col, title, xlabel, ylabel, filename):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(data[x_col], data[y_col], marker='o', linewidth=2, markersize=4, color=self.colors[0])
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        
        if len(data) > 20:
            step = len(data) // 10
            ax.set_xticks(range(0, len(data), step))
            ax.set_xticklabels([data[x_col].iloc[i] for i in range(0, len(data), step)], rotation=45)
        else:
            plt.xticks(rotation=45)
        
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def plot_multi_line_chart(self, data, x_col, y_cols, title, xlabel, ylabel, filename, legends=None):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        for i, y_col in enumerate(y_cols):
            color = self.colors[i % len(self.colors)]
            ax.plot(data[x_col], data[y_col], marker='o', linewidth=2, markersize=4, 
                   label=legends[i] if legends else y_col, color=color)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.legend(loc='best')
        
        if len(data) > 20:
            step = len(data) // 10
            ax.set_xticks(range(0, len(data), step))
            ax.set_xticklabels([data[x_col].iloc[i] for i in range(0, len(data), step)], rotation=45)
        else:
            plt.xticks(rotation=45)
        
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def plot_bar_chart(self, data, x_col, y_col, title, xlabel, ylabel, filename, horizontal=False):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        colors = self.colors[:len(data)]
        
        if horizontal:
            bars = ax.barh(data[x_col], data[y_col], color=colors)
            ax.set_xlabel(ylabel, fontsize=12)
            ax.set_ylabel(xlabel, fontsize=12)
            for bar, val in zip(bars, data[y_col]):
                ax.text(val, bar.get_y() + bar.get_height()/2, f'{val:,.0f}', 
                       va='center', ha='left', fontsize=9)
        else:
            bars = ax.bar(data[x_col], data[y_col], color=colors)
            ax.set_xlabel(xlabel, fontsize=12)
            ax.set_ylabel(ylabel, fontsize=12)
            for bar, val in zip(bars, data[y_col]):
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), f'{val:,.0f}', 
                       ha='center', va='bottom', fontsize=9)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def plot_grouped_bar_chart(self, data, x_col, y_cols, title, xlabel, ylabel, filename, legends=None):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = np.arange(len(data))
        width = 0.35
        
        for i, y_col in enumerate(y_cols):
            offset = width * (i - len(y_cols)/2 + 0.5)
            bars = ax.bar(x + offset, data[y_col], width, 
                         label=legends[i] if legends else y_col,
                         color=self.colors[i % len(self.colors)])
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel(xlabel, fontsize=12)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(data[x_col], rotation=45, ha='right')
        ax.legend()
        
        plt.tight_layout()
        return self.save_chart(fig, filename)
    
    def plot_pie_chart(self, data, labels_col, values_col, title, filename):
        fig, ax = plt.subplots(figsize=(10, 8))
        
        values = data[values_col]
        labels = data[labels_col]
        
        colors = self.colors[:len(data)]
        
        wedges, texts, autotexts = ax.pie(values, labels=labels, autopct='%1.1f%%',
                                          colors=colors, startangle=90,
                                          textprops={'fontsize': 10})
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        return self.save_chart(fig, filename)
    
    def plot_province_distribution(self, province_data, title, filename):
        fig, ax = plt.subplots(figsize=(14, 8))
        
        top_provinces = province_data.head(15)
        
        bars = ax.barh(top_provinces['省份'], top_provinces['销售额'], 
                      color=self.colors[:len(top_provinces)])
        
        for bar, val, ratio in zip(bars, top_provinces['销售额'], top_provinces['销售额占比']):
            ax.text(val, bar.get_y() + bar.get_height()/2, 
                   f' {val:,.0f} ({ratio}%)', 
                   va='center', ha='left', fontsize=9)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('销售额', fontsize=12)
        ax.set_ylabel('省份', fontsize=12)
        
        ax.invert_yaxis()
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def plot_hourly_heatmap(self, hourly_data, title, filename):
        fig, ax = plt.subplots(figsize=(14, 6))
        
        hours = hourly_data['小时'].values
        orders = hourly_data['订单数'].values
        
        colors_bar = plt.cm.YlOrRd(orders / orders.max())
        
        bars = ax.bar(hours, orders, color=colors_bar)
        
        for bar, val in zip(bars, orders):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                   f'{val}', ha='center', va='bottom', fontsize=8)
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        ax.set_xlabel('小时', fontsize=12)
        ax.set_ylabel('订单数', fontsize=12)
        ax.set_xticks(range(24))
        
        plt.tight_layout()
        return self.save_chart(fig, filename)
    
    def plot_category_performance(self, category_data, title, filename):
        fig, ax = plt.subplots(figsize=(12, 6))
        
        x = np.arange(len(category_data))
        width = 0.35
        
        bars1 = ax.bar(x - width/2, category_data['销售额'], width, 
                      label='销售额', color=self.colors[0])
        
        ax2 = ax.twinx()
        bars2 = ax2.bar(x + width/2, category_data['销量'], width, 
                       label='销量', color=self.colors[1])
        
        ax.set_xlabel('商品类别', fontsize=12)
        ax.set_ylabel('销售额', fontsize=12, color=self.colors[0])
        ax2.set_ylabel('销量', fontsize=12, color=self.colors[1])
        
        ax.set_xticks(x)
        ax.set_xticklabels(category_data['商品类别'], rotation=45, ha='right')
        
        ax.set_title(title, fontsize=14, fontweight='bold')
        
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
        
        plt.tight_layout()
        return self.save_chart(fig, filename)
    
    def plot_user_segment(self, segment_data, title, filename):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = self.colors[:len(segment_data)]
        
        ax1.bar(segment_data['用户分层'], segment_data['用户数'], color=colors)
        ax1.set_title('用户分层人数', fontsize=12, fontweight='bold')
        ax1.set_xlabel('用户分层')
        ax1.set_ylabel('用户数')
        plt.sca(ax1)
        plt.xticks(rotation=45, ha='right')
        
        ax2.pie(segment_data['用户数'], labels=segment_data['用户分层'], 
               autopct='%1.1f%%', colors=colors, startangle=90)
        ax2.set_title('用户分层占比', fontsize=12, fontweight='bold')
        
        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def plot_payment_analysis(self, payment_data, title, filename):
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
        
        colors = self.colors[:len(payment_data)]
        
        ax1.pie(payment_data['订单数'], labels=payment_data['支付方式'], 
               autopct='%1.1f%%', colors=colors, startangle=90)
        ax1.set_title('支付方式订单占比', fontsize=12, fontweight='bold')
        
        bars = ax2.bar(payment_data['支付方式'], payment_data['平均订单金额'], color=colors)
        ax2.set_title('各支付方式平均订单金额', fontsize=12, fontweight='bold')
        ax2.set_xlabel('支付方式')
        ax2.set_ylabel('平均订单金额')
        plt.sca(ax2)
        plt.xticks(rotation=45, ha='right')
        
        for bar, val in zip(bars, payment_data['平均订单金额']):
            ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                    f'{val:.0f}', ha='center', va='bottom', fontsize=9)
        
        fig.suptitle(title, fontsize=14, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        return self.save_chart(fig, filename)
    
    def generate_all_charts(self, time_analyzer, product_analyzer, 
                           user_analyzer, transaction_analyzer):
        chart_files = []
        
        print('\n生成时间维度图表...')
        monthly = time_analyzer.analyze_monthly_trend()
        chart_files.append(self.plot_multi_line_chart(
            monthly, '年月', ['订单数', '销量'], 
            '月度销售趋势', '月份', '数量', 'monthly_trend.png',
            ['订单数', '销量']
        ))
        
        peak = time_analyzer.analyze_peak_hours()
        chart_files.append(self.plot_hourly_heatmap(
            peak['hourly_stats'], '24小时订单分布', 'hourly_distribution.png'
        ))
        
        weekday = time_analyzer.analyze_weekday_pattern()
        chart_files.append(self.plot_bar_chart(
            weekday, '星期名', '订单数', 
            '周订单分布', '星期', '订单数', 'weekday_distribution.png'
        ))
        
        print('\n生成商品维度图表...')
        category = product_analyzer.analyze_category_sales()
        chart_files.append(self.plot_category_performance(
            category, '商品类别销售表现', 'category_performance.png'
        ))
        
        chart_files.append(self.plot_pie_chart(
            category, '商品类别', '销售额', 
            '商品类别销售额占比', 'category_sales_pie.png'
        ))
        
        print('\n生成用户维度图表...')
        province = user_analyzer.analyze_province_distribution()
        chart_files.append(self.plot_province_distribution(
            province, '省份销售分布TOP15', 'province_distribution.png'
        ))
        
        segments = user_analyzer.analyze_user_segments()
        chart_files.append(self.plot_user_segment(
            segments['分层统计'], '用户价值分层分析', 'user_segments.png'
        ))
        
        print('\n生成交易维度图表...')
        payment = transaction_analyzer.analyze_payment_methods()
        chart_files.append(self.plot_payment_analysis(
            payment, '支付方式分析', 'payment_analysis.png'
        ))
        
        amount_dist = transaction_analyzer.analyze_order_amount_distribution()
        chart_files.append(self.plot_bar_chart(
            amount_dist, '金额区间', '订单数',
            '订单金额区间分布', '金额区间', '订单数', 'amount_distribution.png'
        ))
        
        print(f'\n共生成 {len(chart_files)} 个图表文件')
        return chart_files
