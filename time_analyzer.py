import pandas as pd
import numpy as np

class TimeAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
        self._prepare_time_features()
    
    def _prepare_time_features(self):
        self.df['下单时间'] = pd.to_datetime(self.df['下单时间'])
        self.df['日期'] = self.df['下单时间'].dt.date
        self.df['年份'] = self.df['下单时间'].dt.year
        self.df['月份'] = self.df['下单时间'].dt.month
        self.df['周'] = self.df['下单时间'].dt.isocalendar().week
        self.df['星期'] = self.df['下单时间'].dt.dayofweek
        self.df['小时'] = self.df['下单时间'].dt.hour
        self.df['年月'] = self.df['下单时间'].dt.to_period('M')
        self.df['年周'] = self.df['下单时间'].dt.to_period('W')
    
    def analyze_daily_trend(self):
        daily_stats = self.df.groupby('日期').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        daily_stats.columns = ['日期', '订单数', '销售额', '销量']
        daily_stats['日期'] = pd.to_datetime(daily_stats['日期'])
        
        return daily_stats
    
    def analyze_weekly_trend(self):
        weekly_stats = self.df.groupby('年周').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        weekly_stats.columns = ['年周', '订单数', '销售额', '销量']
        weekly_stats['年周'] = weekly_stats['年周'].astype(str)
        
        return weekly_stats
    
    def analyze_monthly_trend(self):
        monthly_stats = self.df.groupby('年月').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        monthly_stats.columns = ['年月', '订单数', '销售额', '销量']
        monthly_stats['年月'] = monthly_stats['年月'].astype(str)
        
        return monthly_stats
    
    def analyze_peak_hours(self):
        hourly_stats = self.df.groupby('小时').agg({
            '订单号': 'count',
            '支付金额': 'sum'
        }).reset_index()
        hourly_stats.columns = ['小时', '订单数', '销售额']
        
        peak_order_hour = hourly_stats.loc[hourly_stats['订单数'].idxmax(), '小时']
        peak_amount_hour = hourly_stats.loc[hourly_stats['销售额'].idxmax(), '小时']
        
        time_periods = {
            '凌晨(0-6点)': (0, 6),
            '早晨(6-9点)': (6, 9),
            '上午(9-12点)': (9, 12),
            '中午(12-14点)': (12, 14),
            '下午(14-18点)': (14, 18),
            '傍晚(18-21点)': (18, 21),
            '夜晚(21-24点)': (21, 24)
        }
        
        period_stats = []
        for period_name, (start, end) in time_periods.items():
            period_data = hourly_stats[(hourly_stats['小时'] >= start) & (hourly_stats['小时'] < end)]
            if len(period_data) > 0:
                period_stats.append({
                    '时段': period_name,
                    '订单数': period_data['订单数'].sum(),
                    '销售额': period_data['销售额'].sum()
                })
        
        period_df = pd.DataFrame(period_stats)
        
        return {
            'hourly_stats': hourly_stats,
            'peak_order_hour': peak_order_hour,
            'peak_amount_hour': peak_amount_hour,
            'period_stats': period_df
        }
    
    def analyze_weekday_pattern(self):
        weekday_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
        weekday_stats = self.df.groupby('星期').agg({
            '订单号': 'count',
            '支付金额': 'sum',
            '销量': 'sum'
        }).reset_index()
        weekday_stats.columns = ['星期', '订单数', '销售额', '销量']
        weekday_stats['星期名'] = weekday_stats['星期'].map(lambda x: weekday_names[x])
        
        return weekday_stats
    
    def get_summary(self):
        daily = self.analyze_daily_trend()
        monthly = self.analyze_monthly_trend()
        peak = self.analyze_peak_hours()
        weekday = self.analyze_weekday_pattern()
        
        summary = {
            '时间范围': f"{self.df['下单时间'].min().strftime('%Y-%m-%d')} 至 {self.df['下单时间'].max().strftime('%Y-%m-%d')}",
            '总天数': len(daily),
            '总月数': len(monthly),
            '日均订单数': daily['订单数'].mean(),
            '日均销售额': daily['销售额'].mean(),
            '最高单日订单数': daily['订单数'].max(),
            '最高单日销售额': daily['销售额'].max(),
            '订单高峰时段': f"{peak['peak_order_hour']}点",
            '销售高峰时段': f"{peak['peak_amount_hour']}点",
            '周末订单占比': (weekday[weekday['星期'].isin([5, 6])]['订单数'].sum() / weekday['订单数'].sum() * 100)
        }
        
        return summary
