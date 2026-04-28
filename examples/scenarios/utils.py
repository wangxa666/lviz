import hashlib
import sys
import tarfile
import pandas as pd
import rosbag
import os
import yaml
import base64
from typing import List, Tuple, Callable
import pcl
import pyproj
import math
import numpy as np
import simplejson
from scipy.spatial.transform import Rotation as rot
import subprocess
import json
from scipy.spatial.transform import Rotation


class CommonFunction(object):
    def __init__(self):
        pass


# 四元数（quaternion）转换欧拉角（Euler angles）函数
def quaternionToEuler(quaternion):
    ysqr = quaternion.y * quaternion.y
    t0 = -2.0 * (ysqr + quaternion.z * quaternion.z) + 1.0
    t1 = +2.0 * (quaternion.x * quaternion.y + quaternion.w * quaternion.z)
    t2 = -2.0 * (quaternion.x * quaternion.z - quaternion.w * quaternion.y)
    t3 = +2.0 * (quaternion.y * quaternion.z + quaternion.w * quaternion.x)
    t4 = -2.0 * (quaternion.x * quaternion.x + ysqr) + 1.0
    if t2 > 1.0:
        t2 = 1.0
    if t2 < -1.0:
        t2 = -1.0
    ans = {
        "pitch": math.asin(t2),
        "roll": math.atan2(t3, t4),
        "yaw": math.atan2(t1, t0)
    }

    return ans


# 计算四元数的模
def get_value_from_quaternion(quaternion):
    return math.sqrt(quaternion.x ** 2 + quaternion.y ** 2 + quaternion.z ** 2 + quaternion.w ** 2)


# 判断是否为标准json
def is_json(json_str, key):
    try:
        json.loads(json_str, strict=False)
    except Exception as e:
        print(f"{key}：{e}")
        print(json_str)
        return False
    return True


# 根据关键字获取json字符串
def get_data_from_json_common(entry, key):
    i = entry.data.find(key)
    data = ''
    if i >= 0:
        str_len = len(key)
        data = entry.data[i + str_len + len("][json_str]["):len(entry.data) - 1]
        if not is_json(data, key):
            data = ''
    return data


# 根据关键字获取目标字典数据
def get_data_from_json_spec(entry, key):
    i = entry.data.find(key)
    data = {}
    if i >= 0:
        str_len = len(key)
        tmp = entry.data[i + str_len + 2:len(entry.data)]
        key_end_index = tmp.find("]")
        key_tmp = tmp[0: key_end_index]
        value = tmp[key_end_index + 2:len(tmp) - 1]
        data[key_tmp] = value
    return data


# 获取msg信息
def get_msg(bag, topic, ts):
    msg = None
    for topic, msg_tmp, _ in bag.read_messages(topics=topic, start_time=ts[0], end_time=ts[0]):
        if ts[1] != 0:
            # 校验header和消息里的header是否一致
            if msg_tmp.header.stamp.to_sec() == ts[1]:
                msg = msg_tmp
                break
        else:
            msg = msg_tmp
    # 如果上述取不到msg，通过str(t) == str(ts[0])这种方式判断能取到msg
    if msg is None:
        for topic, msg_supplement, t in bag.read_messages(topics=topic):
            if str(t) == str(ts[0]):
                msg = msg_supplement
                break
    return msg


# 获取plan log的特定信息
def get_plan_custom_meta_dict(bag, topic, ts, decision_lines_key):
    plan_custom_meta_dict = {}
    key_1 = '[lateral_decision_test_info]'
    key_2 = '[ldti]'
    data = ''
    msg = get_msg(bag, topic, ts)
    if msg is None:
        return plan_custom_meta_dict
    else:
        for e in msg.entries:
            if key_1 in e.data:
                data = get_data_from_json_common(e, key_1[1:-1])
                break
            elif key_2 in e.data:
                data = get_data_from_json_common(e, key_2[1:-1])
                break
    if data == '':
        return plan_custom_meta_dict
    plan_decision_test_info = data.replace('\\', '').replace(' ', '')
    try:
        decision_lines = json.loads(plan_decision_test_info, strict=False)['vec.decision_lines']
        if decision_lines is not None and len(decision_lines) > 0:
            for line_group in decision_lines:
                if not line_group['name'] == '':
                    key = '/' + decision_lines_key + line_group['name']
                    # 赋初始值
                    plan_custom_meta_dict[key] = {
                        "coordinate": "VEHICLE_RELATIVE",
                        "category": "PRIMITIVE",
                        "stream_style": {
                            "stroke_color": "#998d8d",
                            "stroke_width": 0.1,
                            "stroke_width_min_pixels": 1,
                            "extruded": True
                        },
                        "primitive_type": "POLYLINE"
                    }
        return plan_custom_meta_dict
    except:
        print("get plan_decision_test_info error, please check")
        return plan_custom_meta_dict


# 获取bag md5值
def calculate_bag_md5(file_path):
    md5_hash = hashlib.md5()
    with open(file_path, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            md5_hash.update(chunk)
    return md5_hash.hexdigest()


class AttributeGenerator(object):
    def __init__(self, variable_list: list, variable_dict: dict, parse_func: Callable):
        self.variable_list = variable_list
        self.variable_dict = variable_dict
        self.parse_func = parse_func


# Wgs转Gcj坐标
class WgsToGcj(object):
    def __init__(self):
        pass

    def wgs2gcj(self, wgslat, wgslng):
        if self.out_of_china(wgslat, wgslng):
            return wgslat, wgslng
        else:
            dlat, dlng = self.delta(wgslat, wgslng)
            return wgslat + dlat, wgslng + dlng

    @staticmethod
    # 判断经纬度是否在中国
    def out_of_china(lat, lng):
        return not (72.004 <= lng <= 137.8347 and 0.8293 <= lat <= 55.8271)

    # WGS84到火星坐标系的转换
    def delta(self, lat, lng):
        earthR = 6378137.0
        ee = 0.00669342162296594323
        dLat, dLng = self.transform_lng_lat(lng - 105.0, lat - 35.0)
        radLat = lat / 180.0 * math.pi
        magic = math.sin(radLat)
        magic = 1 - ee * magic * magic
        sqrtMagic = math.sqrt(magic)
        dLat = (dLat * 180.0) / ((earthR * (1 - ee)) / (magic * sqrtMagic) * math.pi)
        dLng = (dLng * 180.0) / (earthR / sqrtMagic * math.cos(radLat) * math.pi)
        return dLat, dLng

    @staticmethod
    def transform_lng_lat(x, y):
        xy = x * y
        absX = math.sqrt(abs(x))
        xPi = x * math.pi
        yPi = y * math.pi
        d = 20.0 * math.sin(6.0 * xPi) + 20.0 * math.sin(2.0 * xPi)
        lat = d
        lng = d
        lat += 20.0 * math.sin(yPi) + 40.0 * math.sin(yPi / 3.0)
        lng += 20.0 * math.sin(xPi) + 40.0 * math.sin(xPi / 3.0)
        lat += 160.0 * math.sin(yPi / 12.0) + 320 * math.sin(yPi / 30.0)
        lng += 150.0 * math.sin(xPi / 12.0) + 300.0 * math.sin(xPi / 30.0)
        lat *= 2.0 / 3.0
        lng *= 2.0 / 3.0
        lat += -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * xy + 0.2 * absX
        lng += 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * xy + 0.1 * absX
        return lat, lng


class BootCoordinate(object):
    # 初始化操作
    def __init__(self, transform_center, transform_t, transform_q) -> None:
        self.tmerc_2_longlat = None
        self._transform_center = transform_center
        self._transform_t = transform_t
        self._transform_q = transform_q
        original_transform_t = self.get_original_transform_t(transform_t, transform_q)
        self.update_transform(transform_center, original_transform_t)

    # 根据传入的转换中心和转换参数创建投影对象
    def update_transform(self, transform_center: List, transform_t: List) -> None:
        x0, y0, z0 = (
            transform_t[0],
            transform_t[1],
            transform_t[2] - transform_center[2],
        )
        tmerc_proj = pyproj.Proj(
            f"+proj=tmerc +lat_0={transform_center[0]} +lon_0={transform_center[1]} "
            f"+axis=enu +k=1 +x_0={x0} +y_0={y0} +z_0={z0} +datum=WGS84 +no_defs "
        )
        longlat_proj = pyproj.Proj("+proj=longlat +ellps=WGS84 +datum=WGS84 +no_defs")
        # 创建从局部平面坐标系到经纬度坐标系的转换器
        self.tmerc_2_longlat = pyproj.Transformer.from_proj(tmerc_proj, longlat_proj)

    # enu转llh坐标
    def enu_to_llh(self, x: float, y: float, z: float) -> Tuple:
        original_transform_t = self.get_original_transform_t([x, y, z], self._transform_q)
        return self.tmerc_2_longlat.transform(original_transform_t[0], original_transform_t[1], original_transform_t[2])

    # 根据传入的转换参数和旋转参数，计算出原始的转换参数
    def get_original_transform_t(self, transform_t, transform_q):
        r = self.quaternion_to_rotation_matrix(np.array(transform_q))
        transform_q_T = r.transpose()
        original_transform_t = transform_q_T.dot(np.array(transform_t))
        return original_transform_t

    # 将四元数转换为旋转矩阵的形式，用于进行旋转变换
    @staticmethod
    def quaternion_to_rotation_matrix(q: np.ndarray) -> np.ndarray:  # x, y ,z ,w
        rot_matrix = np.array(
            [
                [
                    1.0 - 2 * (q[1] * q[1] + q[2] * q[2]),
                    2 * (q[0] * q[1] - q[3] * q[2]),
                    2 * (q[3] * q[1] + q[0] * q[2]),
                ],
                [
                    2 * (q[0] * q[1] + q[3] * q[2]),
                    1.0 - 2 * (q[0] * q[0] + q[2] * q[2]),
                    2 * (q[1] * q[2] - q[3] * q[0]),
                ],
                [
                    2 * (q[0] * q[2] - q[3] * q[1]),
                    2 * (q[1] * q[2] + q[3] * q[0]),
                    1.0 - 2 * (q[0] * q[0] + q[1] * q[1]),
                ],
            ],
            dtype=q.dtype,
        )
        return rot_matrix


class CalculateTransformQ:
    def __init__(self) -> None:
        print('start to get transform_q')

    # 四元数转换为旋转矩阵
    @staticmethod
    def qua2rotation(q):
        r = rot.from_quat(q)
        return r

    # 旋转矩阵转换为四元数
    @staticmethod
    def rotation2qua(rotation):
        q = rotation.as_quat()
        return q

    # 计算transform_q
    def get_transform_q(self, ori_g, ori_l):
        rot_g = self.qua2rotation(ori_g)
        rot_l = self.qua2rotation(ori_l)
        rot_g_to_l = rot_l * rot_g.inv()
        transform_q = self.rotation2qua(rot_g_to_l)
        return transform_q

    # 计算偏航角
    @staticmethod
    def get_yaw(x, y, z, w):
        y_sqr = y * y
        t0 = -2.0 * (y_sqr + z * z) + 1.0
        t1 = +2.0 * (x * y + w * z)

        return math.atan2(t1, t0)


class TrafficSigns:
    """交通标志牌恢复3D"""

    def __init__(self, oppo_length):
        self.oppo_length = oppo_length
        self.internal_pose = None
        self.ex_pose = None

    # YAML文件中获取相机的内参和外参
    def get_camera_yaml(self, yaml):
        r_s2b = yaml["r_s2b"]
        t_s2b = yaml["t_s2b"]
        R = Rotation.from_rotvec(r_s2b).as_matrix()
        ex_pose = np.concatenate([R, np.array(t_s2b).reshape(3, 1)], axis=1)
        comp = np.array([[0.0, 0.0, 0.0, 1.0]])
        self.ex_pose = np.concatenate([ex_pose, comp], axis=0)

        fx = yaml["fx"]
        fy = yaml["fy"]
        cx = yaml["cx"]
        cy = yaml["cy"]
        self.internal_pose = np.array([fx, 0.0, cx, 0.0, fy, cy, 0.0, 0.0, 1.0]).reshape(3, 3)

    # 计算交通标志牌在车辆坐标系下的三维位置
    def get_traffic_sign_xyz(self, yaml, uv):
        uv1 = [uv.left, uv.top, 1.0]
        uv2 = [uv.right, uv.bottom, 1.0]
        self.get_camera_yaml(yaml)
        if self.ex_pose is not None and self.internal_pose is not None:
            xy_1 = np.dot(np.matrix(self.internal_pose).I, uv1)
            xy_2 = np.dot(np.matrix(self.internal_pose).I, uv2)
            scale = self.oppo_length / np.linalg.norm(xy_2 - xy_1, ord=2)
            mid_xyz = ((xy_1 + xy_2) / 2 * scale).A
            car_mid_xyz = (
                np.dot(np.matrix(self.ex_pose), np.array([mid_xyz[0][0], mid_xyz[0][1], mid_xyz[0][2], 1.0]))).A
            return [car_mid_xyz[0][0], car_mid_xyz[0][1], car_mid_xyz[0][2]]
        else:
            print("traffic_sign: self.ex_pose or self.internal_pose is None!!!")
            return [100, 0, 0]


# topic对齐基准时间戳
class AlignTopic(object):
    def __init__(self):
        pass

    @staticmethod
    def align_topic(perception_topic, align_topics, topic_info, skips, bag, receive_time_flag, time_series, const,
                    ts_msg_dict, ts_dict, msim_bag_flag):
        perception_key = ego_key = 'receive_ts'
        for topic in align_topics:
            if topic == '' or topic not in topic_info.keys() or topic in skips:
                continue
            data = []
            time_serise_origin = []
            last_t_new = 0
            ts_header = 0
            print(f"start to read {topic}'s message")
            try:
                for _, msg_new, t_new in bag.read_messages(topics=topic):
                    if const.module_status_topic == str(topic):
                        if not msg_new.module_type.value == 4:
                            continue
                    # 根据msg是否包含想要的信息决定是否匹配topic
                    if const.controller_log_topic == str(topic):
                        has_data = False
                        for e in msg_new.entries:
                            if e.data.find('[velocity_target_]') >= 0 or e.data.find('ControlLviz') >= 0:
                                has_data = True
                                break
                        if not has_data:
                            continue
                    if topic == const.plan_log_topic or topic == const.np_plan_log_topic:
                        has_data = False
                        # 只读取一个entry
                        for e in msg_new.entries:
                            if '[DBG]' in e.data:
                                has_data = True
                            break
                        if not has_data:
                            continue
                    # 是否全部采用ros接收时间去做时间戳对齐
                    if receive_time_flag is not True:
                        ego_key = 'header_ts'
                        perception_key = 'sensor_timestamp_us'
                        if hasattr(msg_new, 'header') and not isinstance(msg_new.header.stamp, int):
                            ts_align = msg_new.header.stamp.to_sec()
                            ts_debug = {'header_ts': ts_align}
                            ts_header = msg_new.header.stamp.to_sec()
                        else:
                            ts_align = t_new.to_sec()
                            ts_debug = {'receive_ts': ts_align}
                        # 感知topic采用sensor_timestamp_us/timestamp_us时间戳对齐
                        if 'perception' in topic or 'prediction_result' in topic:
                            if hasattr(msg_new, 'meta'):
                                if hasattr(msg_new.meta, 'sensor_timestamp_us'):
                                    ts_align = msg_new.meta.sensor_timestamp_us / 1000000
                                    # ts_align = msg_new.header.stamp.to_sec()
                                    ts_debug = {'sensor_timestamp_us': ts_align}
                                elif hasattr(msg_new.meta, 'timestamp_us'):
                                    ts_align = msg_new.meta.timestamp_us / 1000000
                                    ts_debug = {'timestamp_us': ts_align}
                        # 采用ros接收时间去做时间戳对齐
                        if msim_bag_flag is True and (
                                topic == const.plan_log_topic or topic == const.np_plan_log_topic or topic == const.controller_log_topic):
                            ts_align = t_new.to_sec()
                            ts_debug = {'receive_ts': ts_align}
                        # 针对以下topic, 统一用t去做对齐
                        if topic in [const.risk_model_mlog, const.apa_planning_topic,
                                     const.msim_pose_location_topic] + const.prediction_log_topic_priority + const.driver_behavior_topic_priority:
                            ts_align = t_new.to_sec()
                            ts_debug = {'receive_ts': ts_align}
                    else:
                        ts_align = t_new.to_sec()
                        ts_debug = {'receive_ts': ts_align}
                        if hasattr(msg_new, 'header') and not isinstance(msg_new.header.stamp, int):
                            ts_header = msg_new.header.stamp.to_sec()
                    # 保证时间序列为升序
                    if ts_align in time_serise_origin:
                        continue
                    # 除基准感知topic外去除其它topic中ros_time相同的帧
                    if topic != perception_topic and t_new == last_t_new:
                        continue
                    last_t_new = t_new
                    ts_debug.update({'ros_ts': str(t_new)})
                    data.append([t_new, ts_debug, ts_header])
                    time_serise_origin.append(ts_align)
                if len(time_serise_origin) != 0:
                    # 生成Series序列
                    series_objects = pd.Series(data, index=time_serise_origin)
                    series_objects = series_objects.sort_index()
                    # 以time_series为基准，将time_serise_origin的数据对齐
                    align_objs = series_objects.reindex(time_series, method='nearest', tolerance=0.05)
                    value = None
                    for i in range(len(align_objs)):
                        if str(align_objs.values[i]) == 'nan':
                            continue
                        if str(align_objs.values[i]) == value:
                            continue
                        value = str(align_objs.values[i])
                        ts_msg_dict[i][topic] = [align_objs.values[i][0], align_objs.values[i][2]]
                        ts_dict[i][topic] = align_objs.values[i][1]
                    print(f"topic:{topic}'s alignment has finished!")
                else:
                    print(f"time_serise_origin of {topic} is empty, please check!!!")
            except Exception as e:
                print(f"topic error：{e}")
                return ego_key, perception_key, ts_msg_dict, ts_dict
        return ego_key, perception_key, ts_msg_dict, ts_dict


class ProcessConverter(object):
    def __init__(self):
        pass

    # 转换
    def process_converter(self, ts_dict, ts_msg_dict, const, lviz_converter, bag, ego_key, perception_key, frame_json,
                          target_dir, no_truth_flag):
        count_start = 0
        shared_array = []
        used_data_merge = self.convert_frame(shared_array, ts_dict, ts_msg_dict, ts_msg_dict, const, lviz_converter,
                                             bag, ego_key, perception_key, frame_json, count_start, target_dir,
                                             no_truth_flag)
        return used_data_merge

    # 逐帧解析
    @staticmethod
    def convert_frame(shared_array, ts_dict, ts_msg_sub, ts_msg_dict, const, lviz_converter, bag, ego_key,
                      perception_key, frame_json, count, target_dir, no_truth_flag):
        for ts_msg in ts_msg_sub:
            future_pose_timestamp = []
            future_perception_timestamp = []
            perception_align_timestamp = []
            ego_pose_topic = lviz_converter.get_topic_name_from_priority(const.ego_pose_topic_priority,
                                                                         bag.get_type_and_topic_info().topics.keys())
            perception_topic = lviz_converter.get_topic_name_from_priority(const.perception_topic_priority,
                                                                           bag.get_type_and_topic_info().topics.keys())
            # 如果bag里没有感知topic会报错，所以要加一个判断
            if no_truth_flag is False and perception_topic in ts_msg.keys():
                for i in range(0, 51):
                    if (count + i) > len(ts_msg_dict) - 1:
                        break
                    if ego_pose_topic not in ts_msg_dict[count + i]:
                        continue
                    if i != 0:
                        # 获取egopose和基础感知未来50个点的ros时间戳
                        future_pose_timestamp.append(ts_msg_dict[count + i][ego_pose_topic])
                        future_perception_timestamp.append(ts_msg_dict[count + i][perception_topic])
                    # 获取基础感知当前点和未来50个点的匹配时间戳
                    perception_align_timestamp.append(ts_dict[count + i][perception_topic][perception_key])
            for key, value in ts_msg.items():
                # print(f'key=============================={key}')
                if key in const.adas_topic:
                    # 获取指定topic当前匹配帧和下一匹配帧的ros时间戳，用于后续从bag中读取msg
                    lviz_converter.set_timestamp_for_adas(lviz_converter.adas_msg_dict, key, ts_msg_dict, count)
                elif key in const.full_data_topic:
                    lviz_converter.set_timestamp_for_adas(lviz_converter.full_data_timestamp_dict, key, ts_msg_dict,
                                   count)
                # 针对构造的点云topic进行msg赋值
                elif key == '/sensor/lidar/multi_scan':
                    try:
                        # 将点云数据转换为一个NumPy数组，选择数组中的前四列（通常对应X、Y、Z坐标和强度信息I）
                        import open3d as o3d
                        pcd = o3d.io.read_point_cloud(value['msg'])  # 加载点云
                        msg = np.asarray(pcd.points)  # 转为 NumPy 数组
                        # msg = pcl.load_XYZI(value['msg']).to_array()[:, :4]
                        lviz_converter.set_variable(const.align_topic_dict[key], msg)
                    except Exception:
                        print(value['msg'])
                else:
                    lviz_converter.set_variable(const.align_topic_dict[key], get_msg(bag, key, value))
            lviz_converter.set_variable("topic_timestamp", ts_dict[count])
            pose_ts = round(ts_dict[count][ego_pose_topic][ego_key], 3)
            # 逐帧更新json信息
            update, used_data = lviz_converter.construct_update(const, pose_ts, bag, future_pose_timestamp,
                                                                future_perception_timestamp, perception_align_timestamp)
            frame_json['data']['updates'] = [update]
            print(f"{str(count + 2)} + '-frame.json'")
            with open(os.path.join(target_dir, str(count + 2) + '-frame.json'), 'w') as file_object:
                # 使用simplejson库的ignore_nan = True避免json文件出现nan值前端报错
                file_object.write(simplejson.dumps(frame_json, ignore_nan=True))
            # print("converted frame " + str(count + 2))
            count += 1
            lviz_converter.reset_all_msg()
            shared_array.append(used_data)
        return shared_array


class GetJsonFiles(object):
    def __init__(self):
        pass

    # 生成json文件
    def get_json_files(self, timing_json, source_bag, lviz_converter, const, used_data_merge, ts_msg_dict, target_dir,
                       ts_dict):
        # 生成 1-frame.json
        intervention_time = []
        intervention_time_cpnp = []
        bag = rosbag.Bag(source_bag)
        intervention_conditions = {
            ('NP', 'CP'): 'NP_TO_CP',
            ('NP', 'CP(X-Temporary)'): 'NP_TO_CP(X-Temporary)',
            ('NP', 'ACC(CP)'): 'NP_TO_ACC(CP)',
            ('NP', 'Manual mode'): 'NP_TO_Manual',
            ('CP', 'NP'): 'CP_TO_NP',
            ('CP', 'CP(X-Temporary)'): 'CP_TO_CP(X-Temporary)',
            ('CP', 'ACC(CP)'): 'CP_TO_ACC(CP)',
            ('CP', 'Manual mode'): 'CP_TO_Manual',
            ('ACC(CP)', 'NP'): 'ACC_TO_NP',
            ('ACC(CP)', 'CP'): 'ACC_TO_CP',
            ('ACC(CP)', 'CP(X-Temporary)'): 'ACC_TO_CP(X-Temporary)',
            ('ACC(CP)', 'Manual mode'): 'ACC_TO_Manual',
            ('ACC(FT)', 'NP'): 'ACC_TO_NP',
            ('ACC(FT)', 'CP'): 'ACC_TO_CP',
            ('ACC(FT)', 'CP(X-Temporary)'): 'ACC_TO_CP(X-Temporary)',
            ('ACC(FT)', 'Manual mode'): 'ACC_TO_Manual'
        }
        for i in range(0, len(used_data_merge) - 1):
            if used_data_merge[i + 1]['current_status'] == 'manual' and used_data_merge[i][
                'current_status'] == 'autonomous':
                intervention_time.append(used_data_merge[i + 1]['timestamp'])
            e2e_mode_current = used_data_merge[i]['e2e_mode']
            e2e_mode_next = used_data_merge[i + 1]['e2e_mode']
            # 根据e2e_mode判断接管类型放入intervention_time_cpnp
            if (e2e_mode_current, e2e_mode_next) in intervention_conditions:
                intervention_time_cpnp.append({'time': used_data_merge[i + 1]['timestamp'],
                                               'tooltip': intervention_conditions[(e2e_mode_current, e2e_mode_next)]})
        meta_data = lviz_converter.get_metadata(const)
        # print(f'meta_data============================={meta_data}')
        if len(timing_json['timing']) == 0:
            print("timing_json['timing'] is empty, please check")
            sys.exit()
        else:
            timing_json['startTime'] = timing_json['timing'][0][0]
            timing_json['endTime'] = timing_json['timing'][-1][0]
        self.update_meta_data(meta_data, timing_json, intervention_time, intervention_time_cpnp, ts_msg_dict)
        with open(os.path.join(target_dir, '1-frame.json'), 'w') as file_object:
            file_object.write(json.dumps(meta_data))

        # 生成 config.json
        config_json = {}
        for topic, msg, t in bag.read_messages(topics=const.config_topic):
            for config in msg.config_array:
                if config.name in ['maf_interface', 'ota_version']:
                    config_json[config.name] = config.data
                elif config.name.split('/')[-1] == 'lidar.yaml':
                    try:
                        decode_str = base64.decodebytes(config.data.encode('utf-8'))  # b'hello world!'
                        lidar_yaml = yaml.load('#' + decode_str.decode(),
                                               Loader=yaml.SafeLoader)  # 默认以utf8解码，结果 hello world!
                        lviz_converter.set_variable("lidar_yaml", lidar_yaml)
                    except Exception as e:
                        print(f"lidar_yaml error：{e}")
                elif config.name.find('vehicle_info.yaml') >= 0:
                    decode_str = base64.decodebytes(config.data.encode('utf-8'))
                    vehicle_yaml = yaml.load('#' + decode_str.decode(), Loader=yaml.SafeLoader)
                    lviz_converter.set_vehicle_yaml(vehicle_yaml)
        config_json.update({
            'bag_name': os.path.basename(source_bag),
            'md5': calculate_bag_md5(source_bag),
            'egopose_start_time': timing_json['startTime'],
            'egopose_end_time': timing_json['endTime'],
            'intervention_time': intervention_time,
            'intervention_time_cpnp': intervention_time_cpnp,
            'rosbag_start_time': round(bag.get_start_time(), 3),
            'rosbag_end_time': round(bag.get_end_time(), 3),
            'rosbag_duration': round(bag.get_end_time() - bag.get_start_time(), 3)
        })
        with open(os.path.join(target_dir, 'config.json'), 'w') as file_object:
            file_object.write(json.dumps(config_json))

        # 生成 0-frame.json
        with open(os.path.join(target_dir, '0-frame.json'), 'w') as file_object:
            file_object.write(json.dumps(timing_json))

        # 生成 debug.json
        with open(os.path.join(target_dir, 'debug.json'), 'w') as file_object:
            file_object.write(json.dumps(ts_dict))

        # 生成 bagInfo.json
        topics = []
        topic_info = bag.get_type_and_topic_info().topics
        for name in topic_info.keys():
            topics.append({
                "topic": name,
                "type": topic_info[name][0],
                "count": topic_info[name][1],
                "frequency": topic_info[name][3]
            })
        with open(os.path.join(target_dir, 'bagInfo.json'), 'w') as file_object:
            file_object.write(json.dumps(topics))

    # meta_data['data']['log_info']补充
    @staticmethod
    def update_meta_data(meta_data, timing_json, intervention_time, intervention_time_cpnp, ts_msg_dict):
        meta_data['data']['log_info'] = {
            'start_time': timing_json['startTime'],
            'end_time': timing_json['endTime'],
            'intervention_time': intervention_time,
            'intervention_time_cpnp': intervention_time_cpnp,
            'frame_cnt': len(ts_msg_dict) + 1,
            'version': '2.0',
            'look_ahead_list': {
                'Trajectory1': {
                    'ego': '/look_ahead/ego_space_time',
                    'obs': '/look_ahead/obs_space_time_trajectory1'
                },
                'Trajectory2': {
                    'ego': '/look_ahead/ego_space_time',
                    'obs': '/look_ahead/obs_space_time_trajectory2'
                },
                'Trajectory3': {
                    'ego': '/look_ahead/ego_space_time',
                    'obs': '/look_ahead/obs_space_time_trajectory3'
                },
                'True_trajectory': {
                    'ego': '/look_ahead/ego_space_time',
                    'obs': '/look_ahead/obs_true_trajectory'
                }
            }
        }

    # 生成 mlog tar包
    @staticmethod
    def get_tar_file(target_dir, bag):
        # 批量下载指定topic中的信息并压缩
        with tarfile.open(os.path.join(target_dir, 'log.tar.gz'), "w:gz") as tar:
            topic_name = "/mlog/logs/planning"
            file = os.path.join(target_dir, topic_name.replace('/', '_') + '.glog')
            with open(file, 'w') as file_object:
                for topic, msg, t in bag.read_messages(topics=topic_name):
                    for entry in msg.entries:
                        file_object.write(entry.data + '\n')
            tar.add(file, arcname=os.path.basename(file))
            os.remove(file)

    # 生成转换结果json文件压缩包
    @staticmethod
    def create_json_tar(folder_path, output_name='json.tar.gz'):
        # 构造文件的完整路径
        output_path = os.path.join(folder_path, output_name)
        # 创建一个新的 tar.gz 文件
        with tarfile.open(output_path, 'w:gz') as tar:
            # 遍历目标文件夹中的所有文件和子文件夹
            for root, dirs, files in os.walk(folder_path):
                for file in files:
                    # 只选择扩展名为 .json 的文件
                    if not file.endswith('.json'):
                        continue
                    file_path = os.path.join(root, file)
                    # 将文件添加到压缩包中
                    tar.add(file_path, arcname=os.path.relpath(file_path, folder_path))
        print(f"json压缩文件已创建：{output_path}")
