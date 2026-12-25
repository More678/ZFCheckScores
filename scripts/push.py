import requests
import json
import re

# 不推送的行：个人身份信息、教师姓名、内部编号、校验值和版权信息，这些内容与查看成绩无关
EXCLUDED_LINE_PATTERN = re.compile(
    r"^(?:(?:个人信息|学号|班级|姓名|教学班ID|任课教师|提交人姓名|MD5)：|Copyright ).*\n?",
    re.MULTILINE,
)

# 不推送的工作流信息：从“工作流信息：”开始，直到版权信息或内容结尾
WORKFLOW_INFO_PATTERN = re.compile(r"^工作流信息：.*?(?=^Copyright|\Z)", re.MULTILINE | re.DOTALL)

# 未公布成绩的课程中“课程名称 - 任课教师”格式的行
UNGRADED_COURSE_PATTERN = re.compile(r"^(.+) - .*$", re.MULTILINE)

# 删除部分内容后可能出现的连续分隔线
REPEATED_SEPARATOR_PATTERN = re.compile(r"------(?:\s*------)+")


# 定义函数format_content，用于整理需要推送的内容
def format_content(content):
    # 删除不需要推送的内容
    content = WORKFLOW_INFO_PATTERN.sub("", content)
    content = EXCLUDED_LINE_PATTERN.sub("", content)
    # 未公布成绩的课程只保留课程名称
    before, heading, ungraded = content.partition("未公布成绩的课程：")
    content = before + heading + UNGRADED_COURSE_PATTERN.sub(r"\1", ungraded)
    # 将连续的分隔线合并为一条，并删除末尾多余的分隔线
    content = REPEATED_SEPARATOR_PATTERN.sub("------", content).strip()
    content = content.removesuffix("------").strip()
    # 定义一个字典，用于存储需要替换的字符串及其对应的替换值
    replacements = {
        "------": "\n------\n",  # 替换多连字符为换行后的连字符
        "未公布成绩的课程：": "## 未公布成绩的课程\n",  # 替换为Markdown标题
        "成绩信息：": "## 成绩信息\n",  # 替换为Markdown标题
    }
    # 遍历字典中的所有键值对，进行替换操作
    for old, new in replacements.items():
        content = content.replace(old, new)
    return content


# 定义函数send_message，用于发送消息
def send_message(token, title, content):
    # 推送消息的url，格式化字符串以包含token
    url = f"https://push.showdoc.com.cn/server/api/push/{token}"
    # 创建一个字典，包含标题和整理后的内容
    data = {"title": title, "content": format_content(content)}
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
