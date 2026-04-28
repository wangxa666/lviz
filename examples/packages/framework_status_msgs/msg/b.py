import os

def replace_import_statement(file_path):
    """
    替换文件中指定的 import 语句
    :param file_path: 文件的完整路径
    """
    with open(file_path, 'r', encoding='utf-8') as file:
        lines = file.readlines()

    new_lines = []
    for line in lines:
        if line.strip() == 'import endpoint_msgs.msg':
            new_lines.append('from packages import endpoint_msgs\n')
        else:
            new_lines.append(line)

    with open(file_path, 'w', encoding='utf-8') as file:
        file.writelines(new_lines)

def traverse_directory(directory):
    """
    遍历指定目录下的所有 .py 文件
    :param directory: 要遍历的目录
    """
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                replace_import_statement(file_path)

if __name__ == "__main__":
    # 指定要遍历的目录
    target_directory = '/home/rayan/work/lviz-real-time/examples/packages/endpoint_msgs/msg/'  # 当前目录，你可以修改为实际的目录路径
    traverse_directory(target_directory)
    print("替换完成！")
