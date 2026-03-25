import pandas as pd
import numpy as np

class TransactionAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
    
    def analyze_payment_methods(self):
        payment_stats = self.df.groupby('支付方式').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        payment_stats.columns = ['支付方式', '订单数', '销售额']
        
        total_orders = payment_stats['订单数'].sum()
        total_sales = payment_stats['销售额'].sum()
        
        payment_stats['订单占比'] = (payment_stats['订单数'] / total_orders * 100).round(2)
        payment_stats['销售额占比'] = (payment_stats['销售额'] / total_sales * 100).round(2)
        payment_stats['平均订单金额'] = (payment_stats['销售额'] / payment_stats['订单数']).round(2)
        
        payment_stats = payment_stats.sort_values('订单数', ascending=False)
        
        return payment_stats
    
    def calculate_conversion_rate(self):
        total_orders = len(self.df)
        unique_users = self.df['用户ID'].nunique()
        
        avg_orders_per_user = total_orders / unique_users
        
        user_order_counts = self.df.groupby('用户ID')['订单号'].count()
        
        single_order_users = (user_order_counts == 1).sum()
        multi_order_users = (user_order_counts > 1).sum()
        
        first_time_buyer_rate = (single_order_users / unique_users * 100)
        repeat_buyer_rate = (multi_order_users / unique_users * 100)
        
        return {
            '总订单数': total_orders,
            '独立用户数': unique_users,
            '人均订单数': round(avg_orders_per_user, 2),
            '首购用户数': single_order_users,
            '首购用户占比': round(first_time_buyer_rate, 2),
            '复购用户数': multi_order_users,
            '复购用户占比': round(repeat_buyer_rate, 2)
        }
    
    def calculate_repurchase_rate(self):
        self.df['下单时间'] = pd.to_datetime(self.df['下单时间'])
        
        user_stats = self.df.groupby('用户ID').agg({
            '订单号': 'count',
            '下单时间': ['min', 'max'],
            '支付金额': 'sum'
        }).reset_index()
        user_stats.columns = ['用户ID', '购买次数', '首次购买时间', '最近购买时间', '总消费']
        
        total_users = len(user_stats)
        repeat_users = (user_stats['购买次数'] > 1).sum()
        
        overall_repurchase_rate = (repeat_users / total_users * 100)
        
        user_stats['购买周期'] = (user_stats['最近购买时间'] - user_stats['首次购买时间']).dt.days
        
        avg_purchase_cycle = user_stats[user_stats['购买次数'] > 1]['购买周期'].mean()
        
        monthly_repurchase = []
        self.df['年月'] = self.df['下单时间'].dt.to_period('M')
        
        for period in self.df['年月'].unique():
            period_data = self.df[self.df['年月'] == period]
            period_users = period_data['用户ID'].unique()
            
            prev_periods = self.df[self.df['年月'] < period]['用户ID'].unique()
            new_users = set(period_users) - set(prev_periods)
            old_users = set(period_users) & set(prev_periods)
            
            monthly_repurchase.append({
                '月份': str(period),
                '用户数': len(period_users),
                '新用户数': len(new_users),
                '老用户数': len(old_users),
                '老用户占比': round(len(old_users) / len(period_users) * 100, 2) if len(period_users) > 0 else 0
            })
        
        monthly_repurchase_df = pd.DataFrame(monthly_repurchase)
        
        return {
            '整体复购率': round(overall_repurchase_rate, 2),
            '复购用户数': repeat_users,
            '平均购买周期(天)': round(avg_purchase_cycle, 1) if not pd.isna(avg_purchase_cycle) else 0,
            '月度复购情况': monthly_repurchase_df
        }
    
    def analyze_order_amount_distribution(self):
        bins = [0, 50, 100, 200, 500, 1000, 2000, 5000, float('inf')]
        labels = ['0-50', '50-100', '100-200', '200-500', '500-1000', '1000-2000', '2000-5000', '5000以上']
        
        self.df['金额区间'] = pd.cut(self.df['支付金额'], bins=bins, labels=labels)
        
        amount_dist = self.df.groupby('金额区间').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        amount_dist.columns = ['金额区间', '订单数', '销售额']
        
        total_orders = amount_dist['订单数'].sum()
        amount_dist['订单占比'] = (amount_dist['订单数'] / total_orders * 100).round(2)
        
        return amount_dist
    
    def analyze_transaction_trend(self):
        self.df['下单时间'] = pd.to_datetime(self.df['下单时间'])
        self.df['年月'] = self.df['下单时间'].dt.to_period('M')
        
        trend = self.df.groupby('年月').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '用户ID': 'nunique'
        }).reset_index()
        trend.columns = ['年月', '订单数', '销售额', '用户数']
        trend['年月'] = trend['年月'].astype(str)
        
        trend['环比增长(订单)'] = trend['订单数'].pct_change() * 100
        trend['环比增长(销售额)'] = trend['销售额'].pct_change() * 100
        
        trend['环比增长(订单)'] = trend['环比增长(订单)'].round(2)
        trend['环比增长(销售额)'] = trend['环比增长(销售额)'].round(2)
        
        return trend
    
    def get_summary(self):
        payment = self.analyze_payment_methods()
        conversion = self.calculate_conversion_rate()
        repurchase = self.calculate_repurchase_rate()
        amount_dist = self.analyze_order_amount_distribution()
        
        dominant_payment = payment.iloc[0]['支付方式']
        dominant_payment_ratio = payment.iloc[0]['订单占比']
        
        summary = {
            '总订单数': conversion['总订单数'],
            '独立用户数': conversion['独立用户数'],
            '人均订单数': conversion['人均订单数'],
            '主流支付方式': dominant_payment,
            '主流支付方式占比': dominant_payment_ratio,
            '整体复购率': repurchase['整体复购率'],
            '平均购买周期': repurchase['平均购买周期(天)'],
            '首购用户占比': conversion['首购用户占比'],
            '主流金额区间': amount_dist.nlargest(1, '订单数').iloc[0]['金额区间']
        }
        
        return summary
