#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
AI热点新闻通知项目主脚本
"""

import os
import sys
import logging
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.scraper import NewsScraper
from modules.ai_filter import AIFilter
from modules.formatter import ContentFormatter
from modules.pusher import WeChatPusher
from utils.config import Config
from utils.logger import setup_logger


def main():
    """主函数"""
    try:
        # 初始化配置
        config = Config()
        
        # 初始化日志
        setup_logger(config.logging)
        logger = logging.getLogger(__name__)
        
        logger.info(f"[{datetime.now()}] AI热点新闻通知任务开始")
        
        # 1. 采集新闻
        logger.info("开始采集新闻...")
        scraper = NewsScraper(config.news_sources, config.scraper)
        news_list = scraper.fetch_all_news()
        logger.info(f"采集完成，共获取 {len(news_list)} 条新闻")
        
        # 2. AI筛选
        if news_list:
            logger.info("开始AI筛选...")
            ai_filter = AIFilter(config.ai_filter)
            filtered_news = ai_filter.filter_news(news_list)
            logger.info(f"筛选完成，共保留 {len(filtered_news)} 条热点新闻")
            
            # 3. 内容格式化
            if filtered_news:
                logger.info("开始内容格式化...")
                formatter = ContentFormatter()
                formatted_content = formatter.format_news(filtered_news)
                logger.info("内容格式化完成")
                
                # 4. 微信推送
                logger.info("开始微信推送...")
                pusher = WeChatPusher(config.push)
                success_count = pusher.push_to_all_users(formatted_content)
                logger.info(f"推送完成，成功推送 {success_count} 次")
            else:
                logger.warning("没有筛选出符合条件的热点新闻")
        else:
            logger.warning("未采集到任何新闻")
        
        logger.info(f"[{datetime.now()}] AI热点新闻通知任务完成")
        
    except Exception as e:
        logger.error(f"任务执行失败: {str(e)}", exc_info=True)
        # 尝试推送错误消息
        try:
            config = Config()
            pusher = WeChatPusher(config.push)
            pusher.push_error_message(e)
        except Exception as push_error:
            logger.error(f"推送错误消息失败: {str(push_error)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
