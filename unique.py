# 读取文件并去除重复行
with open('NewAPIList.txt', 'r', encoding='utf-8') as file:
    lines = file.readlines()  # 读取所有行
    unique_lines = set(lines)  # 使用集合去重

# 将去重后的内容写入新文件
with open('unique.txt', 'w', encoding='utf-8') as file:
    for line in unique_lines:
        file.write(line)

print("去重完成")