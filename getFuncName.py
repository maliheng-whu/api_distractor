import re

# 读取文件并跳过空行
with open('APIList.txt', 'r', encoding='utf-8') as file:
    lines = [line.strip() for line in file if line.strip()]  # 跳过空行并去除空白字符

# 处理每一行
results = []
for line in lines:
    # 查找第一个英文字母到第一个左括号前的部分
    match = re.search(r'([a-zA-Z].*?)[\(<]', line)
    if match:
        results.append(match.group(1).strip())  # 提取匹配内容并去除空白字符
    else:
        results.append(line)  # 如果没有左括号，则原样保留

# 将结果写入新文件
with open('funcList.txt', 'w', encoding='utf-8') as file:
    for result in results:
        file.write(result + '\n')

print("处理完成，结果已保存到 output.txt")