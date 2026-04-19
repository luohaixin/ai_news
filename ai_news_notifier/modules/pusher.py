#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
微信通知模块
"""

import time
import logging
import requests


class WeChatPusher:
    """微信推送器"""
    
    def __init__(self, push_config):
        """初始化微信推送器
        
        Args:
            push_config: 推送配置字典
        """
        self.server_chan_key = push_config.get('server_chan_key')
        self.users = push_config.get('users', [])
        self.max_push_per_day = push_config.get('max_push_per_day', 100)
        self.retry_interval = push_config.get('retry_interval', 5)
        self.max_retries = push_config.get('max_retries', 3)
        self.logger = logging.getLogger(__name__)
        self.api_url = "https://sctapi.ftqq.com/{key}.send"
    
    def push_to_all_users(self, content):
        """推送给所有用户
        
        Args:
            content: 推送内容
            
        Returns:
            成功推送的次数
        """
        if not self.users:
            self.logger.warning("没有配置推送用户")
            return 0
        
        if not self.server_chan_key:
            self.logger.error("没有配置Server酱API密钥")
            return 0
        
        success_count = 0
        push_count = 0
        
        for user in self.users:
            # 检查每日推送限制
            if push_count >= self.max_push_per_day:
                self.logger.warning(f"达到每日推送限制 ({self.max_push_per_day}条)")
                break
            
            try:
                success = self._push_to_user(content, user)
                if success:
                    success_count += 1
                push_count += 1
                
                # 控制推送频率
                time.sleep(1)
                
            except Exception as e:
                self.logger.error(f"推送给用户 {user.get('name', '未知')} 失败: {str(e)}")
        
        return success_count
    
    def _push_to_user(self, content, user):
        """推送给单个用户
        
        Args:
            content: 推送内容
            user: 用户信息
            
        Returns:
            是否推送成功
        """
        user_name = user.get('name', '用户')
        openid = user.get('openid', '')
        
        # 构建推送参数
        params = {
            "title": f"AI热点新闻简报 - {user_name}",
            "desp": content
        }
        
        # 如果指定了openid，则添加到参数中
        if openid:
            params["openid"] = openid
        
        # 尝试推送
        retries = 0
        while retries < self.max_retries:
            try:
                url = self.api_url.format(key=self.server_chan_key)
                response = requests.post(url, data=params, timeout=30)
                response.raise_for_status()
                
                # 解析响应
                result = response.json()
                if result.get('code') == 0:
                    self.logger.info(f"推送给用户 {user_name} 成功")
                    return True
                else:
                    self.logger.warning(f"推送给用户 {user_name} 失败: {result.get('message', '未知错误')}")
                    
            except Exception as e:
                self.logger.warning(f"推送失败，重试 {retries+1}/{self.max_retries}: {str(e)}")
            
            retries += 1
            if retries < self.max_retries:
                time.sleep(self.retry_interval)
        
        self.logger.error(f"推送给用户 {user_name} 最终失败")
        return False
    
    def push_error_message(self, error):
        """推送错误消息
        
        Args:
            error: 错误信息
            
        Returns:
            是否推送成功
        """
        from modules.formatter import ContentFormatter
        formatter = ContentFormatter()
        error_content = formatter.format_error_message(error)
        
        success_count = 0
        for user in self.users[:1]:  # 只推送给第一个用户
            try:
                success = self._push_to_user(error_content, user)
                if success:
                    success_count += 1
                break
            except Exception as e:
                self.logger.error(f"推送错误消息失败: {str(e)}")
        
        return success_count
