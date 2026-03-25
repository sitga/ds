"""
商品维度分析模块 - 类别销量/销售额排行、热销/滞销商品识别
"""
import pandas as pd
import numpy as np


class ProductAnalyzer:
    """商品维度分析器"""

    def __init__(self, data):
        self.data = data.copy()

    def category_sales_volume(self, top_n=10):
        """商品类别销量排行"""
        category = self.data.groupby('商品类别').agg({
            '销量': 'sum',
            '支付金额': 'sum',
            '订单号': 'count'
        }).reset_index()
        category.columns = ['商品类别', '总销量', '总销售额', '订单数']
        category = category.sort_values('总销量', ascending=False)
        return category.head(top_n)

    def category_sales_amount(self, top_n=10):
        """商品类别销售额排行"""
        category = self.data.groupby('商品类别').agg({
            '销量': 'sum',
            '支付金额': 'sum',
            '订单号': 'count'
        }).reset_index()
        category.columns = ['商品类别', '总销量', '总销售额', '订单数']
        category = category.sort_values('总销售额', ascending=False)
        return category.head(top_n)

    def hot_products(self, top_n=20):
        """热销商品识别（基于销量）"""
        # 这里假设数据中可以通过商品类别+其他维度识别商品
        # 实际场景中可能需要商品ID字段
        hot = self.data.groupby('商品类别').agg({
            '销量': 'sum',
            '支付金额': 'sum',
            '订单号': 'count',
            '用户ID': 'nunique'
        }).reset_index()
        hot.columns = ['商品类别', '总销量', '总销售额', '订单数', '购买用户数']
        hot = hot.sort_values('总销量', ascending=False)
        
        # 计算热销指数（综合考虑销量和销售额）
        hot['销量排名'] = hot['总销量'].rank(ascending=False)
        hot['销售额排名'] = hot['总销售额'].rank(ascending=False)
        hot['热销指数'] = (hot['销量排名'] + hot['销售额排名']) / 2
        hot = hot.sort_values('热销指数')
        
        return hot.head(top_n)

    def slow_moving_products(self, bottom_n=10):
        """滞销商品识别"""
        slow = self.data.groupby('商品类别').agg({
            '销量': 'sum',
            '支付金额': 'sum',
            '订单号': 'count',
            '用户ID': 'nunique'
        }).reset_index()
        slow.columns = ['商品类别', '总销量', '总销售额', '订单数', '购买用户数']
        slow = slow.sort_values('总销量', ascending=True)
        
        # 筛选销量极低的商品
        avg_sales = slow['总销量'].mean()
        slow_moving = slow[slow['总销量'] < avg_sales * 0.1]  # 销量低于平均10%
        
        if len(slow_moving) == 0:
            slow_moving = slow.head(bottom_n)
        
        return slow_moving

    def product_price_analysis(self):
        """商品价格分析"""
        # 计算每个类别的平均客单价
        price_analysis = self.data.groupby('商品类别').agg({
            '支付金额': ['mean', 'median', 'min', 'max', 'std'],
            '销量': 'sum',
            '订单号': 'count'
        }).reset_index()
        
        price_analysis.columns = ['商品类别', '平均单价', '中位数单价', '最低单价', '最高单价', '价格标准差', '总销量', '订单数']
        price_analysis = price_analysis.sort_values('平均单价', ascending=False)
        return price_analysis

    def category_proportion(self):
        """各类别销售占比"""
        total_sales = self.data['支付金额'].sum()
        total_quantity = self.data['销量'].sum()
        
        proportion = self.data.groupby('商品类别').agg({
            '支付金额': 'sum',
            '销量': 'sum',
            '订单号': 'count'
        }).reset_index()
        proportion.columns = ['商品类别', '销售额', '销量', '订单数']
        
        proportion['销售额占比'] = proportion['销售额'] / total_sales * 100
        proportion['销量占比'] = proportion['销量'] / total_quantity * 100
        proportion = proportion.sort_values('销售额占比', ascending=False)
        
        return proportion

    def category_growth(self):
        """各类别增长趋势（需要有时间序列数据）"""
        self.data['年月'] = pd.to_datetime(self.data['下单时间']).dt.to_period('M').astype(str)
        
        # 计算每个类别每月的销售额
        monthly_category = self.data.groupby(['年月', '商品类别'])['支付金额'].sum().reset_index()
        
        # 计算增长率
        growth_data = []
        for category in monthly_category['商品类别'].unique():
            cat_data = monthly_category[monthly_category['商品类别'] == category].sort_values('年月')
            if len(cat_data) >= 2:
                cat_data['增长率'] = cat_data['支付金额'].pct_change() * 100
                growth_data.append(cat_data)
        
        if growth_data:
            return pd.concat(growth_data, ignore_index=True)
        return pd.DataFrame()

    def get_summary(self):
        """获取商品维度汇总"""
        category_sales = self.category_sales_amount()
        hot = self.hot_products()
        slow = self.slow_moving_products()
        proportion = self.category_proportion()
        
        summary = {
            '商品类别总数': self.data['商品类别'].nunique(),
            '最热销类别': hot.iloc[0]['商品类别'] if len(hot) > 0 else 'N/A',
            '最滞销类别': slow.iloc[0]['商品类别'] if len(slow) > 0 else 'N/A',
            '销售额最高类别': category_sales.iloc[0]['商品类别'] if len(category_sales) > 0 else 'N/A',
            'TOP3类别销售额占比': proportion.head(3)['销售额占比'].sum(),
            'TOP5类别销售额占比': proportion.head(5)['销售额占比'].sum()
        }
        return summary
