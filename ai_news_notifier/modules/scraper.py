#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
新闻采集模块
"""

import time
import logging
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime


class NewsScraper:
    """新闻采集器"""
    
    def __init__(self, news_sources, scraper_config):
        """初始化新闻采集器
        
        Args:
            news_sources: 新闻来源列表
            scraper_config: 采集器配置
        """
        self.news_sources = news_sources
        self.scraper_config = scraper_config
        self.logger = logging.getLogger(__name__)
        self.seen_urls = set()  # 用于去重
    
    def fetch_all_news(self):
        """获取所有新闻来源的新闻
        
        Returns:
            新闻列表
        """
        all_news = []
        
        for source in self.news_sources:
            try:
                if source['type'] == 'rss':
                    news = self._fetch_rss_news(source)
                else:
                    news = self._fetch_web_news(source)
                
                all_news.extend(news)
                
                # 控制请求频率
                time.sleep(2)
                
            except Exception as e:
                self.logger.error(f"采集 {source['name']} 失败: {str(e)}")
        
        # 去重
        unique_news = self._deduplicate_news(all_news)
        return unique_news
    
    def _fetch_rss_news(self, source):
        """从RSS源获取新闻
        
        Args:
            source: 新闻来源配置
            
        Returns:
            新闻列表
        """
        self.logger.info(f"从RSS源 {source['name']} 获取新闻")
        
        retries = 0
        max_retries = self.scraper_config.get('max_retries', 3)
        retry_delay = self.scraper_config.get('retry_delay', 2)
        
        while retries < max_retries:
            try:
                feed = feedparser.parse(source['url'])
                
                if feed.bozo:
                    self.logger.warning(f"RSS解析警告: {feed.bozo_exception}")
                
                news_list = []
                for entry in feed.entries[:20]:  # 只获取最新的20条
                    news = {
                        'title': entry.get('title', ''),
                        'link': entry.get('link', ''),
                        'summary': entry.get('summary', ''),
                        'published': self._parse_date(entry.get('published', '')),
                        'source': source['name'],
                        'category': source.get('category', 'general')
                    }
                    news_list.append(news)
                
                self.logger.info(f"从 {source['name']} 获取到 {len(news_list)} 条新闻")
                return news_list
                
            except Exception as e:
                retries += 1
                self.logger.warning(f"获取RSS新闻失败，重试 {retries}/{max_retries}: {str(e)}")
                if retries < max_retries:
                    time.sleep(retry_delay)
                else:
                    self.logger.error(f"获取RSS新闻最终失败: {str(e)}")
                    return []
    
    def _fetch_web_news(self, source):
        """从网页获取新闻
        
        Args:
            source: 新闻来源配置
            
        Returns:
            新闻列表
        """
        self.logger.info(f"从网页 {source['name']} 获取新闻")
        
        retries = 0
        max_retries = self.scraper_config.get('max_retries', 3)
        retry_delay = self.scraper_config.get('retry_delay', 2)
        timeout = self.scraper_config.get('timeout', 10)
        user_agent = self.scraper_config.get('user_agent', 'Mozilla/5.0')
        
        headers = {
            'User-Agent': user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Connection': 'keep-alive'
        }
        
        while retries < max_retries:
            try:
                response = requests.get(source['url'], headers=headers, timeout=timeout)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'lxml')
                
                # 这里需要根据具体网站结构进行调整
                # 示例：获取所有标题和链接
                news_list = []
                # 实际实现时需要根据具体网站的HTML结构进行解析
                
                self.logger.info(f"从 {source['name']} 获取到 {len(news_list)} 条新闻")
                return news_list
                
            except Exception as e:
                retries += 1
                self.logger.warning(f"获取网页新闻失败，重试 {retries}/{max_retries}: {str(e)}")
                if retries < max_retries:
                    time.sleep(retry_delay)
                else:
                    self.logger.error(f"获取网页新闻最终失败: {str(e)}")
                    return []
    
    def _parse_date(self, date_str):
        """解析日期字符串
        
        Args:
            date_str: 日期字符串
            
        Returns:
            格式化的日期字符串
        """
        if not date_str:
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            # 尝试解析不同格式的日期
            date_formats = [
                '%a, %d %b %Y %H:%M:%S %z',
                '%Y-%m-%dT%H:%M:%S%z',
                '%Y-%m-%d %H:%M:%S',
                '%d %b %Y %H:%M:%S'
            ]
            
            for fmt in date_formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    return date_obj.strftime('%Y-%m-%d %H:%M:%S')
                except ValueError:
                    continue
            
            # 如果所有格式都解析失败，返回当前时间
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
        except Exception as e:
            self.logger.warning(f"日期解析失败: {str(e)}")
            return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def _deduplicate_news(self, news_list):
        """去重新闻列表
        
        Args:
            news_list: 新闻列表
            
        Returns:
            去重后的新闻列表
        """
        unique_news = []
        seen_urls = set()
        
        for news in news_list:
            url = news.get('link', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique_news.append(news)
        
        self.logger.info(f"去重前 {len(news_list)} 条新闻，去重后 {len(unique_news)} 条")
        return unique_news
