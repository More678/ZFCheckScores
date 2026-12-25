import requests
import json


# 定义函数send_message，用于发送消息
def send_message(token, title, content):
    # 推送消息的url，格式化字符串以包含token
    url = f"https://push.showdoc.com.cn/server/api/push/{token}"
    # 创建一个字典，包含标题和内容
    data = {"title": title, "content": content}
    # 将字典转换为JSON字符串，并编码为UTF-8
    body = json.dumps(data).encode(encoding="utf-8")
    # 定义HTTP请求头，设置内容类型为JSON
    headers = {"Content-Type": "application/json"}
    # 发送POST请求，携带JSON数据和请求头
    response = requests.post(url, data=body, headers=headers)
    # 解析响应的JSON数据，转换为字典
    response_dict = json.loads(response.text)

    # 返回响应字典
    return response_dict
