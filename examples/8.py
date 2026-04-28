import rosbag
# from carla2momenta.msg import MLALocalization
source_bag = './bag_carla/calar.bag'

# 打开 rosbag 文件
bag = rosbag.Bag(source_bag)

# 获取话题信息并打印
topic_info = bag.get_type_and_topic_info().topics
# print(f"topic_info============================================={topic_info}")
print("=== Bag Topics Info ===")
for topic, msg, t in bag.read_messages(topics="/mla/egopose"):
    print(f"topic==========================={topic}")
    print(f"msg==========================={msg}")
    print(f"t==========================={t}")
# for topic, info in topic_info.items():
#     print(f"Topic: {topic}")
#     print(f"  Type: {info.msg_type}")
#     print(f"  Message Count: {info.message_count}")
#     print(f"  Frequency: {info.frequency:.2f} Hz")
#     print("-" * 40)
#
# # 打印所有消息内容
# print("\n=== Bag Messages ===")
# for topic, msg, t in bag.read_messages():
#     print(f"Time: {t}")
#     print(f"Topic: {topic}")
#     print(f"Message:\n{msg}")
#     print("=" * 60)

bag.close()

