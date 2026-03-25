"""
用户维度分析模块 - 省份消费分布、客单价计算
"""
import pandas as pd
import numpy as np


class UserAnalyzer:
    """用户维度分析器"""

    def __init__(self, data):
        self.data = data.copy()

    def province_distribution(self):
        """省份消费分布"""
        province = self.data.groupby('省份').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum',
            '用户ID': 'nunique'
        }).reset_index()
        province.columns = ['省份', '总销售额', '订单数', '总销量', '用户数']
        
        # 计算占比
        total_sales = province['总销售额'].sum()
        province['销售额占比'] = province['总销售额'] / total_sales * 100
        province = province.sort_values('总销售额', ascending=False)
        
        return province

    def province_avg_order_value(self):
        """各省份客单价"""
        province = self.data.groupby('省份').agg({
            '支付金额': ['sum', 'mean'],
            '订单号': 'count',
            '用户ID': 'nunique'
        }).reset_index()
        province.columns = ['省份', '总销售额', '平均订单金额', '订单数', '用户数']
        
        # 客单价 = 总销售额 / 用户数
        province['客单价'] = province['总销售额'] / province['用户数']
        province = province.sort_values('客单价', ascending=False)
        
        return province

    def user_order_analysis(self):
        """用户订单分析"""
        user_stats = self.data.groupby('用户ID').agg({
            '订单号': 'count',
            '支付金额': ['sum', 'mean'],
            '销量': 'sum'
        }).reset_index()
        user_stats.columns = ['用户ID', '订单数', '总消费金额', '平均订单金额', '总购买量']
        
        # 计算客单价
        user_stats['客单价'] = user_stats['总消费金额'] / user_stats['订单数']
        
        return user_stats

    def user_segmentation(self):
        """用户分层（RFM模型简化版）"""
        # 计算每个用户的消费频次和金额
        user_stats = self.user_order_analysis()
        
        # 根据消费金额分层
        user_stats['消费层级'] = pd.cut(
            user_stats['总消费金额'],
            bins=[0, 100, 500, 1000, 5000, float('inf')],
            labels=['低消费', '中低消费', '中等消费', '中高消费', '高消费']
        )
        
        # 根据订单频次分层
        user_stats['频次层级'] = pd.cut(
            user_stats['订单数'],
            bins=[0, 1, 3, 5, 10, float('inf')],
            labels=['新客户', '偶尔购买', '常规客户', '活跃客户', '忠实客户']
        )
        
        return user_stats

    def user_value_distribution(self):
        """用户价值分布"""
        user_stats = self.user_segmentation()
        
        # 按消费层级统计
        value_dist = user_stats.groupby('消费层级').agg({
            '用户ID': 'count',
            '总消费金额': 'sum',
            '订单数': 'sum'
        }).reset_index()
        value_dist.columns = ['消费层级', '用户数', '总消费金额', '总订单数']
        
        total_users = value_dist['用户数'].sum()
        total_amount = value_dist['总消费金额'].sum()
        
        value_dist['用户数占比'] = value_dist['用户数'] / total_users * 100
        value_dist['消费金额占比'] = value_dist['总消费金额'] / total_amount * 100
        
        return value_dist

    def top_provinces(self, top_n=10):
        """TOP省份"""
        return self.province_distribution().head(top_n)

    def new_vs_returning_customers(self):
        """新老用户分析"""
        # 计算每个用户的首次购买时间和最后购买时间
        user_time = self.data.groupby('用户ID')['下单时间'].agg(['min', 'max', 'count']).reset_index()
        user_time.columns = ['用户ID', '首次购买', '最后购买', '购买次数']
        
        # 新用户（只购买1次）vs 回头客（购买多次）
        new_customers = user_time[user_time['购买次数'] == 1]
        returning_customers = user_time[user_time['购买次数'] > 1]
        
        result = {
            '新用户数': len(new_customers),
            '回头客数': len(returning_customers),
            '新用户占比': len(new_customers) / len(user_time) * 100,
            '回头客占比': len(returning_customers) / len(user_time) * 100,
            '平均购买次数': user_time['购买次数'].mean()
        }
        
        return result

    def get_summary(self):
        """获取用户维度汇总"""
        province = self.province_distribution()
        province_avg = self.province_avg_order_value()
        user_stats = self.user_order_analysis()
        user_value = self.user_value_distribution()
        new_return = self.new_vs_returning_customers()
        
        summary = {
            '总用户数': self.data['用户ID'].nunique(),
            '总订单数': len(self.data),
            '整体客单价': self.data['支付金额'].sum() / self.data['用户ID'].nunique(),
            '平均订单金额': self.data['支付金额'].mean(),
            '消费最高省份': province.iloc[0]['省份'] if len(province) > 0 else 'N/A',
            '客单价最高省份': province_avg.iloc[0]['省份'] if len(province_avg) > 0 else 'N/A',
            '新用户数': new_return['新用户数'],
            '回头客数': new_return['回头客数'],
            '回头客占比': new_return['回头客占比']
        }
        return summary
