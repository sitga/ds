import pandas as pd
import numpy as np

class ProductAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
    
    def analyze_category_sales(self):
        category_stats = self.df.groupby('商品类别').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        category_stats.columns = ['商品类别', '订单数', '销售额', '销量']
        
        total_sales = category_stats['销售额'].sum()
        total_qty = category_stats['销量'].sum()
        total_orders = category_stats['订单数'].sum()
        
        category_stats['销售额占比'] = (category_stats['销售额'] / total_sales * 100).round(2)
        category_stats['销量占比'] = (category_stats['销量'] / total_qty * 100).round(2)
        category_stats['订单占比'] = (category_stats['订单数'] / total_orders * 100).round(2)
        category_stats['平均客单价'] = (category_stats['销售额'] / category_stats['订单数']).round(2)
        
        category_stats = category_stats.sort_values('销售额', ascending=False)
        
        return category_stats
    
    def get_sales_ranking(self, by='销售额', top_n=5):
        category_stats = self.analyze_category_sales()
        
        if by == '销售额':
            top = category_stats.nlargest(top_n, '销售额')[['商品类别', '销售额', '销售额占比']]
            top['排名'] = range(1, len(top) + 1)
            return top[['排名', '商品类别', '销售额', '销售额占比']]
        elif by == '销量':
            top = category_stats.nlargest(top_n, '销量')[['商品类别', '销量', '销量占比']]
            top['排名'] = range(1, len(top) + 1)
            return top[['排名', '商品类别', '销量', '销量占比']]
        else:
            top = category_stats.nlargest(top_n, '订单数')[['商品类别', '订单数', '订单占比']]
            top['排名'] = range(1, len(top) + 1)
            return top[['排名', '商品类别', '订单数', '订单占比']]
    
    def identify_hot_products(self, threshold_ratio=0.8):
        category_stats = self.analyze_category_sales()
        
        sales_threshold = category_stats['销售额'].quantile(threshold_ratio)
        qty_threshold = category_stats['销量'].quantile(threshold_ratio)
        
        hot_by_sales = category_stats[category_stats['销售额'] >= sales_threshold][['商品类别', '销售额', '销售额占比']]
        hot_by_qty = category_stats[category_stats['销量'] >= qty_threshold][['商品类别', '销量', '销量占比']]
        
        return {
            '热销商品(按销售额)': hot_by_sales.to_dict('records'),
            '热销商品(按销量)': hot_by_qty.to_dict('records')
        }
    
    def identify_slow_products(self, threshold_ratio=0.2):
        category_stats = self.analyze_category_sales()
        
        sales_threshold = category_stats['销售额'].quantile(threshold_ratio)
        qty_threshold = category_stats['销量'].quantile(threshold_ratio)
        
        slow_by_sales = category_stats[category_stats['销售额'] <= sales_threshold][['商品类别', '销售额', '销售额占比']]
        slow_by_qty = category_stats[category_stats['销量'] <= qty_threshold][['商品类别', '销量', '销量占比']]
        
        return {
            '滞销商品(按销售额)': slow_by_sales.to_dict('records'),
            '滞销商品(按销量)': slow_by_qty.to_dict('records')
        }
    
    def analyze_category_trend(self):
        self.df['下单时间'] = pd.to_datetime(self.df['下单时间'])
        self.df['年月'] = self.df['下单时间'].dt.to_period('M')
        
        trend = self.df.groupby(['年月', '商品类别']).agg({
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        trend['年月'] = trend['年月'].astype(str)
        
        return trend
    
    def get_category_performance(self):
        category_stats = self.analyze_category_sales()
        
        avg_sales = category_stats['销售额'].mean()
        avg_qty = category_stats['销量'].mean()
        
        performance = []
        for _, row in category_stats.iterrows():
            if row['销售额'] >= avg_sales * 1.2 and row['销量'] >= avg_qty * 1.2:
                perf = '明星产品'
            elif row['销售额'] >= avg_sales * 1.2 and row['销量'] < avg_qty:
                perf = '高价值产品'
            elif row['销售额'] < avg_sales and row['销量'] >= avg_qty * 1.2:
                perf = '走量产品'
            elif row['销售额'] < avg_sales * 0.5 or row['销量'] < avg_qty * 0.5:
                perf = '待优化产品'
            else:
                perf = '普通产品'
            
            performance.append({
                '商品类别': row['商品类别'],
                '销售额': row['销售额'],
                '销量': row['销量'],
                '表现类型': perf
            })
        
        return pd.DataFrame(performance)
    
    def get_summary(self):
        category_stats = self.analyze_category_sales()
        hot = self.identify_hot_products()
        slow = self.identify_slow_products()
        performance = self.get_category_performance()
        
        summary = {
            '商品类别数': len(category_stats),
            '总销售额': category_stats['销售额'].sum(),
            '总销量': category_stats['销量'].sum(),
            '平均类别销售额': category_stats['销售额'].mean(),
            '销售额最高类别': category_stats.iloc[0]['商品类别'],
            '销售额最高金额': category_stats.iloc[0]['销售额'],
            '销量最高类别': category_stats.nlargest(1, '销量').iloc[0]['商品类别'],
            '销量最高数量': category_stats.nlargest(1, '销量').iloc[0]['销量'],
            '热销商品数': len(hot['热销商品(按销售额)']),
            '滞销商品数': len(slow['滞销商品(按销售额)'])
        }
        
        return summary
