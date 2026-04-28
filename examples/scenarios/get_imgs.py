import os
import click
import rosbag
import av


# 字典转对象
class Dict2Object(dict):
    def __getattr__(self, key):
        if key not in self:
            return None
        else:
            value = self[key]
            if isinstance(value, dict):
                value = Dict2Object(value)
            return value


# 解析h265格式图像数据
def get_img_from_h265(bag, img_path, topic):
    # 创建编码器上下文对象
    av_tmp = av.codec.CodecContext.create('hevc', 'r')
    for _, msg, t in bag.read_messages(topics=topic):
        if msg.format != 'h265':
            print(f"msg.format is {msg.format}, not h265!!!!")
            break
        seq = msg.header.seq
        img_name = str(seq) + '.jpg'
        path = os.path.join(img_path, img_name)
        try:
            packet = av.packet.Packet(msg.data)
            for frame in av_tmp.decode(packet):
                # 保存图片
                frame.to_image().save(path, format='JPEG', quality=50)
                print("save {} successfully".format(path))
        except av.AVError as e:
            print(e)


@click.command()
@click.option("--bag_path", help="bag path.")
@click.option("--output_path", help="new bag path.")
# 解析h265格式数据保存图片主函数
def main(**kwargs):
    params = Dict2Object(kwargs)
    bag = rosbag.Bag(params.bag_path)

    topics_map = {
        '/sensor/camera_front_far/video': 'sensor_camera_front_far_video',
        '/sensor/camera_front_wide/video': 'sensor_camera_front_wide_video',
        '/sensor/camera_left_fisheye/video': 'sensor_camera_left_fisheye_video',
        '/sensor/camera_right_fisheye/video': 'sensor_camera_right_fisheye_video',
        '/sensor/camera_rear_fisheye/video': 'sensor_camera_rear_fisheye_video'
    }

    for module, topic_name in topics_map.items():
        module_path = os.path.join(params.output_path, 'images', topic_name)
        os.makedirs(module_path, exist_ok=True)
        get_img_from_h265(bag=bag, img_path=module_path, topic=module)

    bag.close()


if __name__ == '__main__':
    main()

