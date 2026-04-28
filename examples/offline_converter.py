import math
import pandas as pd
import rosbag
import sys
import os
import shutil
from lviz_converter import LvizConverter
from scenarios.const import Const
from scenarios.utils import AlignTopic
from scenarios.utils import ProcessConverter
from scenarios.utils import GetJsonFiles

skips = []


def main(source_bag, ppath, target_dir, receive_time_flag, no_truth_flag):
    # 创建/清空 目标目录
    # print('source_bag==============================================', source_bag)
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)  # 删除目录以及目录下的所有文件和文件夹
    os.makedirs(target_dir)

    timing_json = {
        "startTime": 0,
        "endTime": 0,
        "timing": []
    }
    bag = rosbag.Bag(source_bag)
    topic_info = bag.get_type_and_topic_info().topics
    const = Const()
    time_series = []
    ts_msg_dict = []
    ts_dict = []  # for debug
    # 按照优先级选取ego_pose
    ego_pose_topic = LvizConverter.get_topic_name_from_priority(const.ego_pose_topic_priority, topic_info.keys())
    perception_topic = LvizConverter.get_topic_name_from_priority(const.perception_topic_priority, topic_info.keys())
    print(f"**************************************************************************************************")
    print(f"ego pose topic is: {ego_pose_topic}")
    print(f"perception object topic is: {perception_topic}")
    print(
        f"topic_info.keys() is============********************************************************************{topic_info.keys()}")
    if ego_pose_topic not in topic_info.keys():
        print(f"**************************************************************************************************")
        print("Missing required topic: /mla/egopose, lviz cannot convert")
        print(f"**************************************************************************************************")
        bag.close()
        sys.exit()
    if perception_topic in topic_info.keys():
        # align to perception
        for topic, msg, t in bag.read_messages(topics=[perception_topic]):
            if receive_time_flag is True:
                # 选择ros消息的接收时间作为基础时间序列
                base_ts = t.to_sec()
            else:
                # 选择传感器的时间作为基础时间序列
                base_ts = msg.meta.sensor_timestamp_us / 1000000
            if base_ts in time_series:
                continue
                # if base_ts < float(1733983073.12):
            time_series.append(base_ts)
            ts_msg_dict.append({})
            ts_dict.append({
                'base_ts': {
                    'ts': base_ts,
                    'ros_ts': str(t)
                }
            })
        # 对time_series进行升序排序
        time_series.sort()
    else:
        print(f"The following topic is missing: {perception_topic}, the baseline topic use {ego_pose_topic}")
        # 以ego_pose起始时间为第一个时间戳构建标准时间序列
        print(f'bag.get_start_time()====================================================={bag.get_start_time()}')
        print(f'bag.get_end_time()======================================================={bag.get_end_time()}')
        duration = bag.get_end_time() - bag.get_start_time()
        for topic, msg, t in bag.read_messages(topics=ego_pose_topic):
            if receive_time_flag is True:
                # 选择ros消息的接收时间作为基础时间序列
                base_ts = t.to_sec()
            else:
                # 选择header时间作为基础时间序列
                base_ts = msg.header.stamp.to_sec()
            for i in range(int(duration * 10)):
                time_series.append(base_ts)
                ts_msg_dict.append({})
                ts_dict.append({
                    'base_ts': {
                        'ts': base_ts,
                        'ros_ts': str(t)
                    }
                })
                base_ts += 0.1
            break
    print(
        f'time_series==================================================================================================={len(time_series)}')
    msim_bag_flag = False
    # transform_center(经纬度信息), transform_t(xyz坐标), transform_q(旋转矩阵:xyzw)
    # 初始化BootCoordinate的时候需要上面这些信息
    transform_center_list = []
    transform_t_list = []
    transform_q_list = []
    # 获取egopose中转换参数
    # for topic, msg, t in bag.read_messages(topics="/sensor/imu"):
    #     msgimu=msg
    # for topic, msg, t in bag.read_messages(topics="/sensor/camera_front_far/video"):
    #     msgimu = msg
    #     print(f'msgimu================================================{msgimu}')
    # for topic, msg, t in bag.read_messages(topics="/mla/egopose"):
    #     print(f'x================================================{msg}')
    # print(f'y================================================{msg.velocity.velocity_local.vy}')
    # print(f'z================================================{msg.velocity.velocity_local.vz}')
    # for topic, msg, t in bag.read_messages(topics="/mla/egopose"):
    #     print(f'position_local================================================{msg.position.position_local}')
    #     print(f'position_global================================================{msg.position.position_global}')
    # for topic, msg, t in bag.read_messages(topics="/sensor/camera_front_far/video"):
    #     print(f'position_local================================================{msg}')
    # print(f'position_local================================================{msg.acceleration.acceleration_local.ay}')
    # print(f'position_local================================================{msg.acceleration.acceleration_local.az}')
    for topic, msg, t in bag.read_messages(topics=[ego_pose_topic]):
        # print(f'msg================================================{msg.velocity.velocity_local.vx}')
        transform_center = msg.position.position_global
        # print(f'transform_center================================================={transform_center}')
        transform_t = msg.position.position_local
        transform_q = msg.transform.transform_llh_to_boot.transform_q
        # 兼容属性值为nan的异常情况
        for attr in ['latitude', 'longitude', 'altitude']:
            if math.isnan(getattr(transform_center, attr)):
                setattr(transform_center, attr, 0)
        transform_center_list = [transform_center.latitude, transform_center.longitude, 0]
        transform_t_list = [transform_t.x, transform_t.y, transform_t.z]
        transform_q_list = [transform_q.x, transform_q.y, transform_q.z, transform_q.w]
        break
    lviz_converter = LvizConverter(transform_center_list, transform_t_list, transform_q_list, skips=skips)

    # get the topic name from priority
    camera_front_topic = lviz_converter.get_topic_name_from_priority(const.camera_front_topic_priority,
                                                                     topic_info.keys())
    camera_left_topic = lviz_converter.get_topic_name_from_priority(const.camera_left_topic_priority, topic_info.keys())
    camera_right_topic = lviz_converter.get_topic_name_from_priority(const.camera_right_topic_priority,
                                                                     topic_info.keys())

    camera_left_rear_topic = lviz_converter.get_topic_name_from_priority(const.camera_left_rear_topic_priority,
                                                                         topic_info.keys())
    camera_right_rear_topic = lviz_converter.get_topic_name_from_priority(const.camera_right_rear_topic_priority,
                                                                          topic_info.keys())
    camera_front_far_topic = lviz_converter.get_topic_name_from_priority(const.camera_front_far_topic_priority,
                                                                         topic_info.keys())
    rear_fisheye_topic = lviz_converter.get_topic_name_from_priority(const.camera_rear_fisheye_topic_priority,
                                                                     topic_info.keys())
    traffic_light_topic = lviz_converter.get_topic_name_from_priority(const.traffic_light_topic_priority,
                                                                      topic_info.keys())
    worldmodel_topic = lviz_converter.get_topic_name_from_priority(const.worldmodel_topic_priority, topic_info.keys())
    planning_topic = lviz_converter.get_topic_name_from_priority(const.planning_topic_priority, topic_info.keys())
    navi_topic = lviz_converter.get_topic_name_from_priority(const.navi_topic_priority, topic_info.keys())
    lidar_road_edge_topic = lviz_converter.get_topic_name_from_priority(const.lidar_road_edge_topic_priority,
                                                                        topic_info.keys())
    odd_detection_topic = lviz_converter.get_topic_name_from_priority(const.odd_detection_topic_priority,
                                                                      topic_info.keys())
    driver_behavior_topic = lviz_converter.get_topic_name_from_priority(const.driver_behavior_topic_priority,
                                                                        topic_info.keys())
    msd_prediction_topic = lviz_converter.get_topic_name_from_priority(const.msd_prediction_topic_priority,
                                                                       topic_info.keys())
    prediction_log_topic = lviz_converter.get_topic_name_from_priority(const.prediction_log_topic_priority,
                                                                       topic_info.keys())
    state_machine_topic = lviz_converter.get_topic_name_from_priority(const.state_machine_topic_priority,
                                                                      topic_info.keys())
    planning_to_statemachine_topic = lviz_converter.get_topic_name_from_priority(
        const.planning_to_statemachine_topic_priority, topic_info.keys())
    risk_model_topic = lviz_converter.get_topic_name_from_priority(const.risk_model_topic_priority, topic_info.keys())
    camera_front_topic2 = lviz_converter.get_topic_name_from_priority(const.camera_front_topic_priority2,
                                                                      topic_info.keys())
    ground_line_topic = lviz_converter.get_topic_name_from_priority(const.ground_line_topic_priority, topic_info.keys())

    # add topics in const.align_topic_dict()
    const.align_topic_dict[camera_left_rear_topic] = 'left_rear_camera_msg'
    const.align_topic_dict[camera_right_rear_topic] = 'right_rear_camera_msg'
    const.align_topic_dict[camera_front_topic] = 'front_camera_msg'
    const.align_topic_dict[camera_left_topic] = 'left_camera_msg'
    const.align_topic_dict[camera_right_topic] = 'right_camera_msg'
    const.align_topic_dict[rear_fisheye_topic] = 'rear_fisheye_camera_msg'
    const.align_topic_dict[camera_front_far_topic] = 'front_far_camera_msg'
    const.align_topic_dict[traffic_light_topic] = 'traffic_light_msg'
    const.align_topic_dict[worldmodel_topic] = 'worldmodel_msg'
    const.align_topic_dict[planning_topic] = 'plan_msg'
    const.align_topic_dict[navi_topic] = 'navi_msg'
    const.align_topic_dict[lidar_road_edge_topic] = 'mb_road_edge_msg'
    const.align_topic_dict[msd_prediction_topic] = 'prediction_common_msg'
    const.align_topic_dict[prediction_log_topic] = 'prediction_log_msg'
    const.align_topic_dict[risk_model_topic] = 'risk_model_test_msg'
    const.align_topic_dict[ego_pose_topic] = 'ego_pose_msg'
    const.align_topic_dict[ground_line_topic] = 'perception_ground_line_msg'
    const.align_topic_dict[perception_topic] = 'perception_msg'

    # add topics in const.complete_info_align_topic_dict()
    const.complete_info_align_topic_dict[odd_detection_topic] = 'odd_detection_msg'
    const.complete_info_align_topic_dict[planning_to_statemachine_topic] = 'planning_to_statemachine_msg'
    const.complete_info_align_topic_dict[state_machine_topic] = 'state_machine_msg'
    # add topics in const.full_data_topic
    const.full_data_topic.append(driver_behavior_topic)

    lviz_converter.set_variable("left_rear_camera_topic", camera_left_rear_topic)
    lviz_converter.set_variable("right_rear_camera_topic", camera_right_rear_topic)
    lviz_converter.set_variable("front_camera_topic", camera_front_topic)
    lviz_converter.set_variable("left_camera_topic", camera_left_topic)
    lviz_converter.set_variable("right_camera_topic", camera_right_topic)
    lviz_converter.set_variable("rear_fisheye_camera_topic", rear_fisheye_topic)
    lviz_converter.set_variable("front_far_camera_topic", camera_front_far_topic)
    lviz_converter.set_variable("planning_topic", planning_topic)
    lviz_converter.set_variable("navi_topic", navi_topic)
    lviz_converter.set_variable("risk_model_topic", risk_model_topic)
    lviz_converter.set_variable("state_machine_topic", state_machine_topic)
    lviz_converter.set_variable("planning_to_statemachine_topic", planning_to_statemachine_topic)
    lviz_converter.set_variable("odd_detection_topic", odd_detection_topic)
    lviz_converter.set_variable("target_dir", target_dir)
    lviz_converter.set_variable("camera_front_topic2", camera_front_topic2)

    # 获取flag
    if const.msim_pose_topic in topic_info.keys():
        msim_bag_flag = True
        lviz_converter.set_variable("msim_bag_flag", True)

    if const.controller_log_topic in topic_info.keys():
        lviz_converter.set_variable("common_controller_flag", True)

    if const.msim_pose_location_topic in topic_info.keys():
        lviz_converter.set_variable("location_msim_flag", True)

    # 获取topic name
    if const.navi_100c_topic in topic_info.keys():
        lviz_converter.set_variable("navi_100c_topic", const.navi_100c_topic)

    # 生成 mlog tar包
    GetJsonFiles.get_tar_file(target_dir, bag)

    const.align_topic_dict.update(const.complete_info_align_topic_dict)
    align_topics = list(const.align_topic_dict.keys())
    align_topics.extend(const.adas_topic)
    align_topics.extend(const.full_data_topic)
    pcd_dir = ppath if ppath is not None else None
    if pcd_dir is not None:
        pcd_time_serise = []
        pcd_data = []
        pcd_dir = pcd_dir + "/"
        pcd_files = os.listdir(pcd_dir)
        pcd_files.sort()
        for pcd_file in pcd_files:
            file_split = pcd_file.split('.')
            if len(file_split) == 3:
                ts = float(file_split[0] + '.' + file_split[1])
            elif len(file_split) == 2 and '_' in file_split[0]:
                file_split = file_split[0].split('_')[-1]
                ts = float(file_split) / 1000000000
            else:
                file_split = file_split[0].split('_')[-1]
                ts = float(file_split) / 1000000000
            # if ts > float(1733983073.12):
            #     break
            full_path = os.path.join('%s%s' % (pcd_dir, pcd_file))
            tmp = {
                'msg': full_path,
                'ts': ts
            }
            # 记录点云时间戳和文件路径
            pcd_data.append(tmp)
            pcd_time_serise.append(ts)

        # print(f'pcd_time_serise========================={len(pcd_time_serise)}')
        # print(f'time_series========================={len(time_series)}')
        # from collections import Counter
        # # count_dict = Counter(pcd_time_serise)
        # count_dict = Counter(time_series)
        # duplicate_count = 0
        # for value, count in count_dict.items():
        #     if count > 1:
        #         print(f"元素 {value} 重复了 {count - 1} 次")
        #         duplicate_count += count - 1
        # print(f"列表中总共有 {duplicate_count} 个重复元素")

        # pcd点云文件对齐
        # 生成Series序列
        print(f"topic: PCD , start to align with time_series")
        print("Is pcd_time_serise monotonic?", pd.Index(pcd_time_serise).is_monotonic_increasing)
        print("Is time_series monotonic?", pd.Index(time_series).is_monotonic_increasing)
        pcd_time_serise_sorted = sorted(pcd_time_serise)

        if len(pcd_time_serise) != 0:
            series_objects = pd.Series(pcd_data, index=pcd_time_serise_sorted)
            # 以time_series为基准，将time_serise_origin的数据对齐
            align_objs = series_objects.reindex(time_series, method='nearest', tolerance=0.1)
            for i in range(len(align_objs)):
                if str(align_objs.values[i]) == 'nan':
                    continue
                # 将pcd文件的时间戳加入到构造的/sensor/lidar/multi_scan中
                ts_msg_dict[i]['/sensor/lidar/multi_scan'] = align_objs.values[i]
                ts_dict[i]['/sensor/lidar/multi_scan'] = {'sensor_ts': align_objs.values[i]['ts']}
            print(f"topic: PCD's alignment has finished!")
        else:
            print(f"The pcd folder is empty, please check!!!!")

    # 将所有topic时间戳与基准时间戳对齐
    ego_key, perception_key, ts_msg_dict, ts_dict = AlignTopic().align_topic(perception_topic, align_topics, topic_info,
                                                                             skips, bag, receive_time_flag, time_series,
                                                                             const, ts_msg_dict, ts_dict, msim_bag_flag)

    frame_json = {
        'type': 'xviz/state_update',
        'data': {
            'update_type': 'SNAPSHOT',
            'updates': []
        }
    }

    # 去掉ego-pose为空的情况
    ts_msg_dict = [ts_msg for ts_msg in ts_msg_dict if ego_pose_topic in ts_msg]
    ts_dict = [msg for msg in ts_dict if ego_pose_topic in msg]
    # 写第0帧数据
    for i in range(0, len(ts_dict)):
        pose_ts = round(ts_dict[i][ego_pose_topic][ego_key], 3)
        timing_json['timing'].append([pose_ts, pose_ts, i, str(i + 2) + '-frame'])

    # 转换
    used_data_merge = ProcessConverter().process_converter(ts_dict, ts_msg_dict, const, lviz_converter, bag, ego_key,
                                                           perception_key, frame_json, target_dir, no_truth_flag)

    bag.close()

    # 生成 1-frame.json、0-frame.json、debug.json、config.json、bagInfo.json
    GetJsonFiles().get_json_files(timing_json, source_bag, lviz_converter, const, used_data_merge, ts_msg_dict,
                                  target_dir, ts_dict)

    # 生成转换结果json文件压缩包
    GetJsonFiles().create_json_tar(target_dir)


if __name__ == '__main__':
    # source_bag = "/home/wxa/Desktop/work/new_codes/lviz-real-time/bag_moment/momenta.bag"
    # source_bag = "/home/wxa/Desktop/work/new_codes/lviz-real-time/0001.bag"
    # source_bag = "/tmp/rosbag_downloads/0312.bag"
    source_bag = "/home/wxa/Desktop/work/new_codes/lviz-real-time/perception_result.bag"
    # source_bag = "/home/wxa/Desktop/work/new_codes/lviz-real-time/bag/1.bag"
    ppath = "/home/wxa/Desktop/work/new_codes/lviz-real-time/pcd"
    target_dir = "/home/wxa/Desktop/work/new_codes/lviz-real-time/target_dir"
    # 是否有基础时间序列
    receive_time_flag = False
    # receive_time_flag =  True
    # 是否存在感知flag
    no_truth_flag = False
    main(source_bag, ppath, target_dir, receive_time_flag, no_truth_flag)
