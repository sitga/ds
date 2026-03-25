"""
交易维度分析模块 - 支付方式占比、转化率、复购率
"""
import pandas as pd
import numpy as np


class TransactionAnalyzer:
    """交易维度分析器"""

    def __init__(self, data):
        self.data = data.copy()

    def payment_method_distribution(self):
        """支付方式占比"""
        payment = self.data.groupby('支付方式').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        payment.columns = ['支付方式', '订单数', '支付金额', '销量']
        
        # 计算占比
        total_orders = payment['订单数'].sum()
        total_amount = payment['支付金额'].sum()
        
        payment['订单占比'] = payment['订单数'] / total_orders * 100
        payment['金额占比'] = payment['支付金额'] / total_amount * 100
        payment = payment.sort_values('订单数', ascending=False)
        
        return payment

    def payment_avg_amount(self):
        """各支付方式平均订单金额"""
        payment_avg = self.data.groupby('支付方式')['支付金额'].agg(['mean', 'median', 'sum', 'count']).reset_index()
        payment_avg.columns = ['支付方式', '平均金额', '中位数金额', '总金额', '订单数']
        payment_avg = payment_avg.sort_values('平均金额', ascending=False)
        return payment_avg

    def calculate_repurchase_rate(self):
        """计算复购率"""
        # 统计每个用户的购买次数
        user_purchases = self.data.groupby('用户ID').size().reset_index(name='购买次数')
        
        total_users = len(user_purchases)
        repurchase_users = len(user_purchases[user_purchases['购买次数'] > 1])
        
        repurchase_rate = (repurchase_users / total_users * 100) if total_users > 0 else 0
        
        result = {
            '总用户数': total_users,
            '复购用户数': repurchase_users,
            '复购率': repurchase_rate,
            '平均购买次数': user_purchases['购买次数'].mean()
        }
        
        return result

    def repurchase_analysis(self):
        """复购深度分析"""
        user_purchases = self.data.groupby('用户ID').size().reset_index(name='购买次数')
        
        # 购买频次分布
        purchase_distribution = user_purchases['购买次数'].value_counts().sort_index().reset_index()
        purchase_distribution.columns = ['购买次数', '用户数']
        
        # 购买频次分组
        bins = [0, 1, 2, 3, 5, 10, float('inf')]
        labels = ['1次', '2次', '3次', '4-5次', '6-10次', '10次以上']
        user_purchases['购买频次分组'] = pd.cut(user_purchases['购买次数'], bins=bins, labels=labels)
        
        freq_dist = user_purchases.groupby('购买频次分组', observed=True).size().reset_index(name='用户数')
        freq_dist['占比'] = freq_dist['用户数'] / len(user_purchases) * 100
        
        return freq_dist

    def conversion_rate_analysis(self):
        """转化率分析（基于现有数据模拟）"""
        # 注意：实际转化率需要浏览数据，这里基于订单数据做分析
        
        # 按时间段统计订单量变化，间接反映转化情况
        self.data['日期'] = pd.to_datetime(self.data['下单时间']).dt.date
        daily_orders = self.data.groupby('日期').agg({
            '订单号': 'count',
            '用户ID': 'nunique',
            '支付金额': 'sum'
        }).reset_index()
        daily_orders.columns = ['日期', '订单数', '用户数', '销售额']
        
        # 计算日均转化率指标（假设访问量为订单数的10倍作为示例）
        daily_orders['假设访问量'] = daily_orders['订单数'] * 10
        daily_orders['转化率'] = daily_orders['订单数'] / daily_orders['假设访问量'] * 100
        
        return daily_orders

    def order_value_distribution(self):
        """订单金额分布"""
        # 订单金额分段
        bins = [0, 50, 100, 200, 500, 1000, 5000, float('inf')]
        labels = ['0-50元', '50-100元', '100-200元', '200-500元', '500-1000元', '1000-5000元', '5000元以上']
        
        self.data['金额区间'] = pd.cut(self.data['支付金额'], bins=bins, labels=labels)
        
        value_dist = self.data.groupby('金额区间', observed=True).agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        value_dist.columns = ['金额区间', '订单数', '销售额']
        
        total_orders = value_dist['订单数'].sum()
        total_amount = value_dist['销售额'].sum()
        
        value_dist['订单占比'] = value_dist['订单数'] / total_orders * 100
        value_dist['金额占比'] = value_dist['销售额'] / total_amount * 100
        
        return value_dist

    def transaction_time_analysis(self):
        """交易时间分析"""
        self.data['小时'] = pd.to_datetime(self.data['下单时间']).dt.hour
        
        hourly = self.data.groupby('小时').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '用户ID': 'nunique'
        }).reset_index()
        hourly.columns = ['小时', '订单数', '销售额', '用户数']
        
        return hourly

    def payment_trend(self):
        """支付方式趋势"""
        self.data['年月'] = pd.to_datetime(self.data['下单时间']).dt.to_period('M').astype(str)
        
        trend = self.data.groupby(['年月', '支付方式']).agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        trend.columns = ['月份', '支付方式', '订单数', '销售额']
        
        return trend

    def get_summary(self):
        """获取交易维度汇总"""
        payment = self.payment_method_distribution()
        repurchase = self.calculate_repurchase_rate()
        order_value = self.order_value_distribution()
        
        summary = {
            '总订单数': len(self.data),
            '总销售额': self.data['支付金额'].sum(),
            '平均订单金额': self.data['支付金额'].mean(),
            '中位数订单金额': self.data['支付金额'].median(),
            '支付方式数量': self.data['支付方式'].nunique(),
            '最常用支付方式': payment.iloc[0]['支付方式'] if len(payment) > 0 else 'N/A',
            '复购率': repurchase['复购率'],
            '复购用户数': repurchase['复购用户数'],
            '主力消费区间': order_value.loc[order_value['订单占比'].idxmax(), '金额区间'] if len(order_value) > 0 else 'N/A'
        }
        return summary
