#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AI筛选与分析模块
"""

import json
import logging
import requests
from datetime import datetime


class AIFilter:
    """AI新闻筛选器"""
    
    def __init__(self, ai_config):
        """初始化AI筛选器
        
        Args:
            ai_config: AI配置字典
        """
        self.api_key = ai_config.get('api_key')
        self.model = ai_config.get('model', 'deepseek-chat')
        self.max_news = ai_config.get('max_news', 10)
        self.min_score = ai_config.get('min_score', 0.7)
        self.summary_length = ai_config.get('summary_length', 150)
        self.logger = logging.getLogger(__name__)
        self.api_url = "https://api.deepseek.com/v1/chat/completions"
    
    def filter_news(self, news_list):
        """筛选新闻
        
        Args:
            news_list: 新闻列表
            
        Returns:
            筛选后的新闻列表
        """
        self.logger.info(f"开始筛选 {len(news_list)} 条新闻")
        
        # 对每条新闻进行评分
        scored_news = []
        for news in news_list:
            try:
                score, keywords, summary = self._analyze_news(news)
                news['score'] = score
                news['keywords'] = keywords
                news['summary'] = summary
                
                if score >= self.min_score:
                    scored_news.append(news)
                    
            except Exception as e:
                self.logger.error(f"分析新闻失败: {str(e)}")
                # 失败时给予默认分数
                news['score'] = 0.5
                news['keywords'] = []
                news['summary'] = news.get('summary', news.get('title', ''))[:self.summary_length]
                if news['score'] >= self.min_score:
                    scored_news.append(news)
        
        # 按分数排序并取前N条
        scored_news.sort(key=lambda x: x.get('score', 0), reverse=True)
        filtered_news = scored_news[:self.max_news]
        
        self.logger.info(f"筛选完成，共保留 {len(filtered_news)} 条新闻")
        return filtered_news
    
    def _analyze_news(self, news):
        """分析单条新闻
        
        Args:
            news: 新闻字典
            
        Returns:
            (score, keywords, summary): 评分、关键词列表、摘要
        """
        # 构建提示词
        prompt = self._build_prompt(news)
        
        # 调用AI API
        response = self._call_ai_api(prompt)
        
        # 解析响应
        score, keywords, summary = self._parse_response(response)
        
        return score, keywords, summary
    
    def _build_prompt(self, news):
        """构建提示词
        
        Args:
            news: 新闻字典
            
        Returns:
            提示词字符串
        """
        title = news.get('title', '')
        summary = news.get('summary', '')
        content = f"标题: {title}\n摘要: {summary}"
        
        prompt = f"""
        请对以下AI相关新闻进行分析，并返回以下信息：
        1. 重要性评分（0-1之间的小数，越高越重要）
        2. 核心关键词（最多5个）
        3. 简洁摘要（不超过{self.summary_length}字）
        
        分析标准：
        - 技术创新性：是否涉及新技术、新方法或重大突破
        - 行业影响：对AI行业的潜在影响程度
        - 时效性：新闻的新鲜度和及时性
        - 来源权威性：信息来源的可信度
        - 内容质量：信息的完整性和深度
        
        新闻内容：
        {content}
        
        请以JSON格式返回，字段名为：score, keywords, summary
        """
        
        return prompt
    
    def _call_ai_api(self, prompt):
        """调用AI API
        
        Args:
            prompt: 提示词
            
        Returns:
            API响应内容
        """
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "你是一个专业的AI领域新闻分析师，擅长评估新闻的重要性和提取核心信息。请严格按照要求的JSON格式返回结果。"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.3,
            "max_tokens": 500,
            "response_format": {"type": "json_object"}
        }
        
        response = requests.post(self.api_url, headers=headers, json=payload, timeout=30)
        response.raise_for_status()
        
        return response.json()
    
    def _parse_response(self, response):
        """解析API响应
        
        Args:
            response: API响应
            
        Returns:
            (score, keywords, summary): 评分、关键词列表、摘要
        """
        try:
            content = response['choices'][0]['message']['content']
            
            # 尝试解析JSON
            try:
                result = json.loads(content)
                score = float(result.get('score', 0.5))
                keywords = result.get('keywords', [])
                summary = result.get('summary', '')
            except json.JSONDecodeError:
                # 如果响应不是JSON格式，进行简单处理
                self.logger.warning("API响应不是JSON格式，使用默认值")
                score = 0.5
                keywords = []
                summary = content[:self.summary_length]
            
            # 确保评分在0-1之间
            score = max(0, min(1, score))
            
            return score, keywords, summary
            
        except Exception as e:
            self.logger.error(f"解析API响应失败: {str(e)}")
            return 0.5, [], ""
