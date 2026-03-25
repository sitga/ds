"""
时间维度分析模块 - 日/周/月销售趋势、高峰时段统计
"""
import pandas as pd
import numpy as np


class TimeAnalyzer:
    """时间维度分析器"""

    def __init__(self, data):
        self.data = data.copy()
        self._prepare_time_data()

    def _prepare_time_data(self):
        """准备时间相关字段"""
        # 确保下单时间是datetime类型
        self.data['下单时间'] = pd.to_datetime(self.data['下单时间'])
        
        # 提取时间维度字段
        self.data['日期'] = self.data['下单时间'].dt.date
        self.data['年份'] = self.data['下单时间'].dt.year
        self.data['月份'] = self.data['下单时间'].dt.month
        self.data['周'] = self.data['下单时间'].dt.isocalendar().week
        self.data['星期'] = self.data['下单时间'].dt.dayofweek  # 0=周一, 6=周日
        self.data['小时'] = self.data['下单时间'].dt.hour
        self.data['年月'] = self.data['下单时间'].dt.to_period('M').astype(str)
        self.data['年周'] = self.data['下单时间'].dt.to_period('W').astype(str)

    def daily_trend(self):
        """日销售趋势"""
        daily = self.data.groupby('日期').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum'
        }).reset_index()
        daily.columns = ['日期', '销售额', '订单数', '销量']
        daily = daily.sort_values('日期')
        return daily

    def weekly_trend(self):
        """周销售趋势"""
        weekly = self.data.groupby('年周').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum'
        }).reset_index()
        weekly.columns = ['周', '销售额', '订单数', '销量']
        return weekly

    def monthly_trend(self):
        """月销售趋势"""
        monthly = self.data.groupby('年月').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum'
        }).reset_index()
        monthly.columns = ['月份', '销售额', '订单数', '销量']
        return monthly

    def peak_hours(self):
        """高峰时段统计"""
        hourly = self.data.groupby('小时').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum'
        }).reset_index()
        hourly.columns = ['小时', '销售额', '订单数', '销量']
        hourly = hourly.sort_values('订单数', ascending=False)
        return hourly

    def weekday_analysis(self):
        """星期分析"""
        weekday_names = {0: '周一', 1: '周二', 2: '周三', 3: '周四', 
                        4: '周五', 5: '周六', 6: '周日'}
        
        weekday = self.data.groupby('星期').agg({
            '支付金额': 'sum',
            '订单号': 'count',
            '销量': 'sum'
        }).reset_index()
        weekday.columns = ['星期', '销售额', '订单数', '销量']
        weekday['星期名称'] = weekday['星期'].map(weekday_names)
        weekday = weekday.sort_values('星期')
        return weekday

    def hourly_heatmap_data(self):
        """生成时段热力图数据（按星期和小时）"""
        heatmap_data = self.data.groupby(['星期', '小时']).agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        heatmap_data.columns = ['星期', '小时', '订单数', '销售额']
        return heatmap_data

    def growth_rate(self, period='month'):
        """计算增长率"""
        if period == 'day':
            trend = self.daily_trend()
        elif period == 'week':
            trend = self.weekly_trend()
        else:
            trend = self.monthly_trend()
        
        if len(trend) < 2:
            return trend
        
        trend['销售额增长率'] = trend['销售额'].pct_change() * 100
        trend['订单增长率'] = trend['订单数'].pct_change() * 100
        return trend

    def get_summary(self):
        """获取时间维度汇总"""
        daily = self.daily_trend()
        monthly = self.monthly_trend()
        peak = self.peak_hours()
        weekday = self.weekday_analysis()
        
        summary = {
            '分析期间': f"{daily['日期'].min()} 至 {daily['日期'].max()}",
            '总天数': len(daily),
            '总月份数': len(monthly),
            '日均销售额': daily['销售额'].mean(),
            '日均订单数': daily['订单数'].mean(),
            '销售高峰时段': f"{peak.iloc[0]['小时']}:00-{peak.iloc[0]['小时']+1}:00",
            '最佳销售日': weekday.loc[weekday['销售额'].idxmax(), '星期名称'],
            '最差销售日': weekday.loc[weekday['销售额'].idxmin(), '星期名称']
        }
        return summary
