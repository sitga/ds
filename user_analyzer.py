import pandas as pd
import numpy as np

class UserAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
    
    def analyze_province_distribution(self):
        province_stats = self.df.groupby('省份').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum',
            '用户ID': 'nunique'
        }).reset_index()
        province_stats.columns = ['省份', '订单数', '销售额', '销量', '用户数']
        
        total_sales = province_stats['销售额'].sum()
        total_orders = province_stats['订单数'].sum()
        total_users = province_stats['用户数'].sum()
        
        province_stats['销售额占比'] = (province_stats['销售额'] / total_sales * 100).round(2)
        province_stats['订单占比'] = (province_stats['订单数'] / total_orders * 100).round(2)
        province_stats['用户占比'] = (province_stats['用户数'] / total_users * 100).round(2)
        province_stats['人均消费'] = (province_stats['销售额'] / province_stats['用户数']).round(2)
        
        province_stats = province_stats.sort_values('销售额', ascending=False)
        
        return province_stats
    
    def get_top_provinces(self, top_n=10, by='销售额'):
        province_stats = self.analyze_province_distribution()
        
        top = province_stats.nlargest(top_n, by)[['省份', by, f'{by}占比' if by != '用户数' else '用户占比']]
        top['排名'] = range(1, len(top) + 1)
        
        return top[['排名', '省份', by, f'{by}占比' if by != '用户数' else '用户占比']]
    
    def calculate_customer_unit_price(self):
        user_stats = self.df.groupby('用户ID').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        user_stats.columns = ['用户ID', '订单数', '总消费']
        
        overall_avg = user_stats['总消费'].mean()
        
        user_stats['客单价'] = user_stats['总消费'] / user_stats['订单数']
        
        return {
            '整体客单价': round(overall_avg, 2),
            '平均每单金额': round(user_stats['客单价'].mean(), 2),
            '最高客单价': round(user_stats['客单价'].max(), 2),
            '最低客单价': round(user_stats['客单价'].min(), 2),
            '客单价中位数': round(user_stats['客单价'].median(), 2),
            '用户消费分布': user_stats
        }
    
    def analyze_user_segments(self):
        user_stats = self.df.groupby('用户ID').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        user_stats.columns = ['用户ID', '订单数', '总消费']
        
        amount_25 = user_stats['总消费'].quantile(0.25)
        amount_50 = user_stats['总消费'].quantile(0.50)
        amount_75 = user_stats['总消费'].quantile(0.75)
        
        def segment_user(row):
            if row['总消费'] >= amount_75:
                return '高价值用户'
            elif row['总消费'] >= amount_50:
                return '中高价值用户'
            elif row['总消费'] >= amount_25:
                return '中低价值用户'
            else:
                return '低价值用户'
        
        user_stats['用户分层'] = user_stats.apply(segment_user, axis=1)
        
        segment_stats = user_stats.groupby('用户分层').agg({
            '用户ID': 'count',
            '总消费': ['sum', 'mean'],
            '订单数': 'mean'
        }).reset_index()
        segment_stats.columns = ['用户分层', '用户数', '总消费', '平均消费', '平均订单数']
        
        total_users = segment_stats['用户数'].sum()
        segment_stats['用户占比'] = (segment_stats['用户数'] / total_users * 100).round(2)
        
        segment_order = ['高价值用户', '中高价值用户', '中低价值用户', '低价值用户']
        segment_stats['排序'] = segment_stats['用户分层'].map({v: i for i, v in enumerate(segment_order)})
        segment_stats = segment_stats.sort_values('排序').drop('排序', axis=1)
        
        return {
            '分层统计': segment_stats,
            '用户详情': user_stats
        }
    
    def analyze_user_frequency(self):
        user_stats = self.df.groupby('用户ID').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        user_stats.columns = ['用户ID', '购买次数', '总消费']
        
        freq_distribution = user_stats['购买次数'].value_counts().sort_index().reset_index()
        freq_distribution.columns = ['购买次数', '用户数']
        
        single_purchase = (user_stats['购买次数'] == 1).sum()
        repeat_purchase = (user_stats['购买次数'] > 1).sum()
        total_users = len(user_stats)
        
        return {
            '购买频次分布': freq_distribution,
            '单次购买用户数': single_purchase,
            '复购用户数': repeat_purchase,
            '复购率': round(repeat_purchase / total_users * 100, 2),
            '平均购买次数': round(user_stats['购买次数'].mean(), 2)
        }
    
    def get_summary(self):
        province_stats = self.analyze_province_distribution()
        unit_price = self.calculate_customer_unit_price()
        segments = self.analyze_user_segments()
        frequency = self.analyze_user_frequency()
        
        summary = {
            '总用户数': self.df['用户ID'].nunique(),
            '覆盖省份数': len(province_stats),
            '整体客单价': unit_price['整体客单价'],
            '平均每单金额': unit_price['平均每单金额'],
            '销售额最高省份': province_stats.iloc[0]['省份'],
            '销售额最高省份金额': province_stats.iloc[0]['销售额'],
            '用户数最多省份': province_stats.nlargest(1, '用户数').iloc[0]['省份'],
            '复购率': frequency['复购率'],
            '平均购买次数': frequency['平均购买次数'],
            '高价值用户数': segments['分层统计'][segments['分层统计']['用户分层'] == '高价值用户']['用户数'].values[0] if '高价值用户' in segments['分层统计']['用户分层'].values else 0
        }
        
        return summary
