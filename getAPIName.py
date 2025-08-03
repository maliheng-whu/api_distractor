import re

# 读取文件内容
with open('input.txt', 'r', encoding='utf-8') as file:
    content = file.readlines()

# 提取“差异内容：”后面的部分
diff_contents = []
for line in content:
    match = re.search(r'API声明：(.*)', line)
    if match:
        diff_contents.append(match.group(1).strip())

# 将提取的内容写入新文件
with open('output.txt', 'w', encoding='utf-8') as file:
    for diff in diff_contents:
        file.write(diff + '\n')

print("提取完成，结果已保存到 output.txt")