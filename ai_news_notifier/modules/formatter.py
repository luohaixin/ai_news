#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
内容整理与格式化模块
"""

import logging
from datetime import datetime


class ContentFormatter:
    """内容格式化器"""
    
    def __init__(self):
        """初始化内容格式化器"""
        self.logger = logging.getLogger(__name__)
    
    def format_news(self, news_list):
        """格式化新闻列表
        
        Args:
            news_list: 新闻列表
            
        Returns:
            格式化后的内容字符串
        """
        if not news_list:
            return "今日暂无AI热点新闻"
        
        # 构建标题
        today = datetime.now().strftime('%Y年%m月%d日')
        content = f"【AI热点新闻简报】{today}\n\n"
        
        # 构建新闻列表
        for i, news in enumerate(news_list, 1):
            content += self._format_single_news(news, i)
            content += "\n"
        
        # 添加结尾信息
        content += "\n---\n"
        content += "本简报由AI自动生成，每日定时推送"
        
        # 控制内容长度，适应Server酱接口限制
        max_length = 5000  # Server酱的大致限制
        if len(content) > max_length:
            # 截断内容
            content = content[:max_length - 100] + "\n...（内容过长，已截断）"
            self.logger.warning("内容过长，已截断")
        
        return content
    
    def _format_single_news(self, news, index):
        """格式化单条新闻
        
        Args:
            news: 新闻字典
            index: 新闻序号
            
        Returns:
            格式化后的单条新闻字符串
        """
        title = news.get('title', '无标题')
        link = news.get('link', '')
        source = news.get('source', '未知来源')
        published = news.get('published', '未知时间')
        summary = news.get('summary', '无摘要')
        keywords = news.get('keywords', [])
        
        # 构建新闻内容
        if link:
            news_content = f"{index}. **[{title}]({link})**\n"
        else:
            news_content = f"{index}. **{title}**\n"
        
        # 添加来源和时间
        news_content += f"   来源：{source}\n"
        
        news_content += f"   时间：{published}\n"
        
        # 添加关键词
        if keywords:
            keywords_str = "、".join(keywords)
            news_content += f"   关键词：{keywords_str}\n"
        
        # 添加摘要
        news_content += f"   摘要：{summary}\n"
        
        return news_content
    
    def format_error_message(self, error):
        """格式化错误消息
        
        Args:
            error: 错误信息
            
        Returns:
            格式化后的错误消息
        """
        today = datetime.now().strftime('%Y年%m月%d日')
        content = f"【AI热点新闻简报】{today}\n\n"
        content += f"❌ 今日新闻推送失败\n"
        content += f"错误信息：{str(error)}\n"
        content += "\n系统将在下次定时任务时重新尝试"
        
        return content
