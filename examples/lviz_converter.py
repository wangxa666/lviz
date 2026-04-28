import copy
import itertools
import json
import re
from collections import defaultdict, deque

import cv2
import simplejson
import base64
import os
import traceback
import rospy
import time
import random
import scenarios.utils as utils
from datetime import datetime
from scenarios.utils import BootCoordinate
from scenarios.utils import CalculateTransformQ
from scenarios.utils import TrafficSigns
from scenarios.utils import WgsToGcj
from scenarios.const import Const
from rospy_message_converter import message_converter
from packages.mla_localization_msgs.msg import MLALocalization
from packages.planning_msgs.msg import Planning
from packages.perception_interface_msgs.msg import PerceptionFusionObjectResult
from packages.state_machine_msgs.msg import SMInfo
from packages.worldmodel_msgs.msg import PredictionResult
from packages.framework_status_msgs.msg import ModuleStatus
from packages.perception_interface_msgs.msg import TrafficLightPerception
from packages.endpoint_msgs.msg import ChassisReport
from packages.endpoint_msgs.msg import WheelReport
from packages.perception_interface_msgs.msg import RoadLinePerception
from packages.perception_interface_msgs.msg import MLocPerception
import av
import math
import numpy as np
from PIL import Image
from io import BytesIO
import ast


class LvizConverter(object):
    def __init__(self, transform_center, transform_t, transform_q, live=False, skips=[]):
        self.video_av_dict = {}
        self.packet_cache = defaultdict(lambda: deque(maxlen=10))
        self._BootCoordinate = BootCoordinate(transform_center, transform_t, transform_q)
        self._CalculateTransformQ = CalculateTransformQ()
        self._WgsToGcj = WgsToGcj()
        self._const = Const()
        self._traffic_signs = TrafficSigns(0.8)
        self.skips = skips
        self._live = live
        self._timestamp = time.time()

        # 字符串数据初始化
        self._car_name = 'common'
        self._state_machine = "None"
        self._front_camera_topic = ''
        self._left_camera_topic = ''
        self._right_camera_topic = ''
        self._CURRENT_STATE = 'unknown'
        self._traffic_light_right = 'unknown'
        self._traffic_light_left = 'unknown'
        self._traffic_light_middle = 'unknown'
        self._obs_static_info = ''
        self._obs_static_info_fusion = ''
        self._obs_static_info_predition = ''
        self._plan_decision_test_info = ''
        self._lon_st_graph_info = ''
        self._online_checker_info = ''

        self._np_plan_acc_log = ''
        self._np_plan_decision_info = ''
        self._np_plan_decision_debug = ''
        self._np_plan_hmi_info = ''
        self._np_plan_decision_test_info = ''
        self._np_lon_st_graph_info = ''
        self._np_plan_map_planning_info = ''
        self._np_plan_prediction_object_info = ''
        self._np_plan_data_mining_log = ''

        self._pose_log = ''
        self._controller_log = ''
        self._turn_signal = 'unknown'
        self._lc_request = 'unknown'
        self._current_e2e_mode = 'Unknown'
        self._state_machine_topic = ''
        self._planning_to_statemachine_topic = ''
        self._odd_detection_topic = ''
        # 数组类数据初始化
        self._obs_space_time_info = []
        self._camera_topic_for_meta = []
        self._road_edge = []
        self._obs_trajectory_point = []
        self._plan_point_indexes = []
        self._plan_ic_target_gap_obs = []
        self._np_plan_ic_target_gap_obs = []
        self._plan_vec_avoid_obs_id = []
        self._np_plan_vec_avoid_obs_id = []
        self._risky_objects_id = []
        self._RISK_LEVEL_MAP = ['NO_RISK', 'NEED_DRIVER_EYES_ON', 'NEED_DRIVER_HANDS_ON', 'NEED_DRIVER_TAKEOVER']
        # 字典类数据初始化
        self._traffic_light_info = {}
        self.adas_msg_dict = {}
        self.full_data_timestamp_dict = {}
        self._video_av_dict = {}
        self._ego_space_time_info = {}
        self._curvature_graph_info = {}
        self._common_prediction_data = {}
        self._prediction_log = {}
        self._lidar_yaml = {'r_s2b': [0.002642861, 0.003150873, 1.592054],
                            't_s2b': [1.1878809, -0.010876418900000016, 2.092985]}
        self.speed_num_dict = {0: 'UNKNOWN', 1: '5', 2: '10', 3: '15', 4: '20', 5: '25', 6: '30', 7: '35', 8: '40',
                               9: '50', 10: '60',
                               11: '70', 12: '80', 13: '90', 14: '100', 15: '110', 16: '120', 17: '130'}
        self.speed_type_dict = {0: 'UNKNOWN', 1: 'HIGH', 2: 'LOW', 3: 'CANCEL'}
        self.traffic_sign_type_dict = {2: 'STOP', 3: 'GIVE_WAY', 4: 'NO_OVERTAKING', 5: 'END_OF_NO_OVERTAKING',
                                       6: 'NO_ENTRANCE', 7: 'NO_VEHICLE_ENTRANCE'}
        self._camera_front_far_yaml = {'r_s2b': [-1.2091995477676392, 1.2091995477676392, -1.2091995477676392],
                                       't_s2b': [2.0282340000000003, -0.03346170000000004, 1.498245],
                                       'fx': 1910.81005859375, 'fy': 1910.81005859375, 'cx': 512.0, 'cy': 384.0}
        # msg初始化
        self._pose = None
        self._ego_pose_msg = None
        self._plan_msg = None
        self._perception_new_msg = None
        self._perception_radar_result_front_msg = None
        self._perception_radar_result_lc_msg = None
        self._perception_radar_result_lr_msg = None
        self._perception_radar_result_rc_msg = None
        self._perception_radar_result_rr_msg = None
        self._mpc_traj_msg = None
        self._prediction_common_msg = None
        self._perception_msg = None
        self._perception_smooth_object_msg = None
        self._bev_detection_raw_msg = None
        self._bev_detection_front_raw_msg = None
        self._bev_detection_fisheye_raw_msg = None
        self._detection_raw_msg = None
        self._perception_vision_object_msg = None
        self._worldmodel_msg = None
        self._module_status_msg = None
        self._control_command_msg = None
        self._traffic_light_msg = None
        self._plan_log_msg = None
        self._prediction_log_msg = None
        self._np_plan_log_msg = None
        self._chassis_report_msg = None
        self._msim_pose_msg = None
        self._wheel_report_msg = None
        self._apa_planning_msg = None
        self._adas_in_perception_msg = None
        self._body_report_msg = None
        self._adas_in_perception_orin_msg = None
        self._adas_in_rte_msg = None
        self._adas_in_rte_orin_msg = None
        self._adas_out_rte_msg = None
        self._adas_out_rte_orin_msg = None
        self._controller_log_msg = None
        self._multi_scan_msg = None
        self._lidar_concat_msg = None
        self._lidar_mb_msg = None
        self._risk_model_test_msg = None
        self._perception_lidar_msg = None
        self._objects_tracking_msg = None
        self._perception_truth_msg = None
        self._msim_ego_lane_msg = None
        self._gnss_rtk_msg = None
        self._gnss_spp_msg = None
        self._gnss_data_msg = None
        self._navi_msg = None
        self._navi_100c_msg = None
        self._imu_msg = None
        self._slave_imu_msg = None
        self._imu_backup_msg = None
        self._egopose_error_msg = None
        self._ins_error_msg = None
        self._objects_interface_msg = None
        self._roadline_perception_msg = None
        self._lts_mono3D_detection_msg = None
        self._front_camera_msg = None
        self._left_camera_msg = None
        self._right_camera_msg = None
        self._msim_pose_location_msg = None
        self._render_lane_result_msg = None
        self._render_tsi_result_msg = None
        self._perception_vision_localization_sign_pole_lane = None
        self._truth_vision_msg = None
        self._truth_lidar_rb_msg = None
        self._perception_vision_lane_msg = None
        self._perception_fusion_lane_msg = None
        self._broker_mapinfo2adas = None
        self._perception_ground_line_msg = None
        self._perception_parking_slot_msg = None

        # adas camera topic
        self._front_fisheye_camera_topic = ''
        self._front_fisheye_camera_msg = None
        self._front_far_camera_topic = ''
        self._front_far_camera_msg = None
        self._left_front_camera_topic = ''
        self._left_front_camera_msg = None
        self._left_rear_camera_topic = ''
        self._left_rear_camera_msg = None
        self._right_front_camera_topic = ''
        self._right_front_camera_msg = None
        self._right_rear_camera_topic = ''
        self._right_rear_camera_msg = None
        self._rear_mid_camera_topic = ''
        self._rear_mid_camera_msg = None
        self._rear_fisheye_camera_topic = ''
        self._rear_fisheye_camera_msg = None
        self._camera_front_topic2 = ''
        self._navi_topic = None
        self._risk_model_topic = None
        self._navi_100c_topic = None
        self._risk_model_mlog_msg = None
        self._road_edge_msg = None
        self._mb_road_edge_msg = None
        self._np_planning_info_msg = None
        self._topic_timestamp = None
        self._state_machine_sminfo_msg = None
        self._driver_behavior_msg = None

        # 数字变量初始化
        self._ROUND_NUMBER = 6
        self._relative_time = 0
        self._POINT_SPACE_THRESHOLD = 0.1
        self._TRAFFIC_LIGHT_PATTERN_SOLID_CIRCLE = 0
        self._TRAFFIC_LIGHT_PATTERN_LEFT_ARROW = 1
        self._TRAFFIC_LIGHT_PATTERN_RIGHT_ARROW = 2
        self._TRAFFIC_LIGHT_PATTERN_STRAIGHT_ARROW = 3

        self._TRAFFIC_LIGHT_STATUS_RED = 0
        self._TRAFFIC_LIGHT_STATUS_YELLOW = 1
        self._TRAFFIC_LIGHT_STATUS_YELLOW_BLINKING = 3
        self._TRAFFIC_LIGHT_STATUS_GREEN_BLINKING = 4
        self._TRAFFIC_LIGHT_STATUS_GREEN = 2
        self._TRAFFIC_LIGHT_STATUS_UNKNOWN = 7
        self._PLAN_POINTS_TIME_INTERVAL = 0.025
        self._PREDICTION_POINTS_TIME_INTERVAL = 0.2
        self._vehicle_height = 1.638
        self._vehicle_width = 2.06
        self._vehicle_length = 5.103
        # self._vehicle_offset = 1.447
        self._vehicle_offset = 0

        # 其他
        self._vehicle_yaml = None
        self._msim_bag_flag = False
        self._common_controller_flag = False
        self._location_msim_flag = False
        self._np_processed_map = None
        self._cp_processed_map = None
        self._metadata = None

        if live:
            print("******************start lviz online mode**************************")
            rospy.init_node('lviz', anonymous=True)
            rospy.Subscriber(self._const.ego_pose_topic, MLALocalization, self.callback_location)
            rospy.Subscriber(self._const.plan_topic, Planning, self.callback_plan)
            rospy.Subscriber(self._const.perception_topic, PerceptionFusionObjectResult, self.callback_perception,
                             queue_size=1, buff_size=1024000)
            rospy.Subscriber(self._const.prediction_commom_topic, PredictionResult, self.callback_prediction_common,
                             queue_size=1, buff_size=1024000)
            rospy.Subscriber(self._const.module_status_topic, ModuleStatus, self.callback_module_status)
            rospy.Subscriber(self._const.chassis_report_topic, ChassisReport, self.callback_chassis_report,
                             queue_size=1, buff_size=10000)
            rospy.Subscriber(self._const.wheel_report_topic, WheelReport, self.callback_wheel_report, queue_size=1,
                             buff_size=10000)
            rospy.Subscriber(self._const.perception_vision_lane, RoadLinePerception, self.callback_vision_lane,
                             queue_size=1, buff_size=10000)
            rospy.Subscriber(self._const.state_machine_sminfo_topic, SMInfo, self.callback_state_machine_sminfo,
                             queue_size=1, buff_size=10000)
            rospy.Subscriber(self._const.traffic_light_online, TrafficLightPerception, self.callback_traffic_light,
                             queue_size=1, buff_size=10000)

    # 设置全局变量
    def set_variable(self, variable, value):
        setattr(self, f'_{variable}', value)

    # 获取指定topic当前匹配帧和下一匹配帧的ros时间戳
    @staticmethod
    def set_timestamp_for_adas(item, key, data, index):
        item[key] = []
        start_time = data[index][key][0]
        end_time = start_time
        if index <= len(data) - 2 and key in data[index + 1]:
            end_time = data[index + 1][key][0]
        item[key].extend([start_time, end_time])

    # 按照优先级获取topic
    @staticmethod
    def get_topic_name_from_priority(topic_priority, all_topics):
        # 设置初始topic_name
        topic_name = topic_priority[0]
        for topic in topic_priority:
            if topic in all_topics:
                topic_name = topic
                return topic_name
        return topic_name

    # 创建编码器上下文对象
    def set_video_av_dict(self, topic):
        if topic not in self._video_av_dict:
            self._video_av_dict[topic] = av.codec.CodecContext.create('h264', 'r')

    # 重置消息
    def reset_all_msg(self):
        self._ego_pose_msg = None
        self._perception_lidar_msg = None
        self._objects_tracking_msg = None
        self._worldmodel_msg = None
        self._np_processed_map = None
        self._cp_processed_map = None
        self._plan_msg = None
        self._mpc_traj_msg = None
        self._prediction_common_msg = None
        self._module_status_msg = None
        self._plan_log_msg = None
        self._np_plan_log_msg = None
        self._chassis_report_msg = None
        self._msim_pose_msg = None
        self._wheel_report_msg = None
        self._apa_planning_msg = None
        self._adas_in_perception_msg = None
        self._body_report_msg = None
        self._adas_in_perception_orin_msg = None
        self._adas_in_rte_msg = None
        self._adas_in_rte_orin_msg = None
        self._adas_out_rte_msg = None
        self._adas_out_rte_orin_msg = None
        self._controller_log_msg = None
        self._multi_scan_msg = None
        self._lidar_concat_msg = None
        self._lidar_mb_msg = None
        self._risk_model_test_msg = None
        self._perception_truth_msg = None
        self._msim_ego_lane_msg = None
        self._front_camera_msg = None
        self._left_camera_msg = None
        self._right_camera_msg = None
        self._front_fisheye_camera_msg = None
        self._front_far_camera_msg = None
        self._left_front_camera_msg = None
        self._left_rear_camera_msg = None
        self._right_front_camera_msg = None
        self._right_rear_camera_msg = None
        self._rear_mid_camera_msg = None
        self._rear_fisheye_camera_msg = None
        self._traffic_light_msg = None
        self._obs_space_time_info = []
        self._ego_space_time_info = {}
        self._risky_objects_id = []
        self._gnss_rtk_msg = None
        self._gnss_spp_msg = None
        self._gnss_data_msg = None
        self._navi_msg = None
        self._navi_100c_msg = None
        self._imu_msg = None
        self._slave_imu_msg = None
        self._imu_backup_msg = None
        self._msim_pose_location_msg = None
        self._egopose_error_msg = None
        self._ins_error_msg = None
        self._objects_interface_msg = None
        self._roadline_perception_msg = None
        self._risk_model_mlog_msg = None
        self._common_prediction_data = {}
        self._topic_timestamp = None
        self._road_edge_msg = None
        self._mb_road_edge_msg = None
        self._np_planning_info_msg = None
        self._perception_vision_lane_msg = None
        self._perception_fusion_lane_msg = None
        self._perception_vision_localization_sign_pole_lane = None
        self._truth_vision_msg = None
        self._truth_lidar_rb_msg = None
        self._state_machine_sminfo_msg = None
        self._lts_mono3D_detection_msg = None
        self._lc_request = 'unknown'
        self._plan_decision_test_info = ''
        self._lon_st_graph_info = ''
        self._np_plan_decision_test_info = ''
        self._np_lon_st_graph_info = ''
        self._perception_vision_object_msg = None
        self._broker_mapinfo2adas = None
        self._perception_msg = None
        self._perception_new_msg = None
        self._perception_smooth_object_msg = None
        self._bev_detection_raw_msg = None
        self._bev_detection_front_raw_msg = None
        self._bev_detection_fisheye_raw_msg = None
        self._detection_raw_msg = None
        self._perception_ground_line_msg = None
        self._perception_parking_slot_msg = None

    # 设置车辆的参数
    def set_vehicle_yaml(self, vehicle):
        self._vehicle_yaml = vehicle
        self._vehicle_height = vehicle['vehicle_height']
        self._vehicle_width = vehicle['vehicle_width_with_rearview_mirror']
        self._vehicle_length = vehicle['vehicle_length']
        self._vehicle_offset = vehicle['distance_from_rear_axle_mid_to_vehicle_mid']

    # 构建polyline格式
    @staticmethod
    def construct_polyline_for_meta(name, coordinate, extruded, stroke_color, stroke_width, opacity) -> dict:
        return {
            f'{name}': {
                "coordinate": coordinate,
                "category": "PRIMITIVE",
                "stream_style": {
                    "extruded": extruded,
                    "stroke_color": stroke_color,
                    "stroke_width": stroke_width,
                    "stroke_width_min_pixels": 1,
                    "opacity": opacity
                },
                "primitive_type": "POLYLINE"
            }
        }

    # 构建point cloud格式
    @staticmethod
    def construct_point_for_meta(name, coordinate, radius_pixels) -> dict:
        return {
            f'{name}': {
                "category": "PRIMITIVE",
                "stream_style": {
                    "radius_pixels": radius_pixels,
                    "point_color_mode": "DISTANCE_TO_VEHICLE"
                },
                "coordinate": coordinate,
                "primitive_type": "POINT"
            }
        }

    # 构建circle格式
    @staticmethod
    def construct_circle_for_meta(name, coordinate, radius, stroke_width, fill_color) -> dict:
        return {
            f'{name}': {
                "category": "PRIMITIVE",
                "stream_style": {
                    "radius": radius,
                    "stroke_width": stroke_width,
                    "fill_color": fill_color
                },
                "coordinate": coordinate,
                "primitive_type": "CIRCLE"
            }
        }

    # 构建polygon格式
    @staticmethod
    def construct_polygon_for_meta(name, coordinate, fill_color, stroke_color, height, extruded, filled=True) -> dict:
        return {
            f'{name}': {
                "category": "PRIMITIVE",
                "stream_style": {
                    "fill_color": fill_color,
                    "stroke_color": stroke_color,
                    "height": height,
                    "extruded": extruded,
                    "filled": filled
                },
                "coordinate": coordinate,
                "primitive_type": "POLYGON"
            }
        }

    # 构建object polygon格式
    @staticmethod
    def construct_obj_polygon_for_meta(name, coordinate, extruded, fill_color, fill_color_1, stroke_color_1,
                                       fill_color_2, stroke_color_2,
                                       fill_color_3, stroke_color_3, fill_color_4, stroke_color_4) -> dict:
        return {
            f'{name}': {
                "category": "PRIMITIVE",
                "stream_style": {
                    "extruded": extruded,
                    "fill_color": fill_color
                },
                # 不同object类型的type
                "style_classes": [
                    {
                        "name": "vehicle",
                        "style": {
                            "fill_color": fill_color_1,
                            "stroke_color": stroke_color_1
                        }
                    },
                    {
                        "name": "vru",
                        "style": {
                            "fill_color": fill_color_2,
                            "stroke_color": stroke_color_2
                        }
                    },
                    {
                        "name": "traffic_barrier",
                        "style": {
                            "fill_color": fill_color_3,
                            "stroke_color": stroke_color_3
                        }
                    },
                    {
                        "name": "Unknown",
                        "style": {
                            "fill_color": fill_color_4,
                            "stroke_color": stroke_color_4
                        }
                    }
                ],
                "coordinate": coordinate,
                "primitive_type": "POLYGON"
            }
        }

    # 构建label格式
    @staticmethod
    def construct_text_for_meta(name, coordinate, text_size, fill_color, font_weight) -> dict:
        return {
            f'{name}': {
                "category": "PRIMITIVE",
                "stream_style": {
                    "text_size": text_size,
                    "fill_color": fill_color,
                    "font_weight": font_weight
                },
                "coordinate": coordinate,
                "primitive_type": "TEXT"
            }
        }

    # 构建虚线实线格式
    @staticmethod
    def construct_mixed_data_config_for_meta(name, dashline_parameter=[], solidline_parameter=[]) -> dict:
        meta = {
            f'{name}': {
                "category": "TIME_SERIES",
                "scalar_type": "FLOAT",
                "data_config": []
            }
        }
        if len(dashline_parameter) != 0:
            for parameter in dashline_parameter:
                meta[f'{name}']["data_config"].append({
                    "is_dash": True,
                    "line_width": parameter[0],
                    "line_color": parameter[1],
                    "opts": {
                        "dash_array": parameter[2]
                    }
                })
        if len(solidline_parameter) != 0:
            for parameter in solidline_parameter:
                meta[f'{name}']["data_config"].append({
                    "is_dash": False,
                    "line_width": parameter[0],
                    "line_color": parameter[1]
                })
        return meta

    # 构建TIME_SERIES自定义格式
    @staticmethod
    def construct_scalar_type_for_meta(name, scalar_type) -> dict:
        return {
            f'{name}': {
                "category": "TIME_SERIES",
                "scalar_type": scalar_type
            }
        }

    # 更新每一帧消息
    def construct_update(self, const, timestamp, bag, future_pose_timestamp, future_perception_timestamp,
                         perception_align_timestamp):
        update = {
            "timestamp": timestamp,
            'primitives': {},
            'time_series': []
        }
        used_data = {
            'current_status': 'unknown',
            'e2e_mode': 'unknown',
            'timestamp': timestamp
        }
        self._set_latest_pose(update, timestamp, self._ego_pose_msg)
        self._construct_pose_relative(update, timestamp, bag)
        self._construct_pointcloud_points(update, self._multi_scan_msg, '/pointCloud/multi_scan/point')
        self._construct_gnss(update, timestamp, self._gnss_rtk_msg, bag, "rtk")
        self._construct_gnss(update, timestamp, self._gnss_spp_msg, bag, "spp")
        self._construct_gnss(update, timestamp, self._gnss_data_msg, bag, "data")
        self._construct_navi(update, timestamp, self._navi_msg, self._navi_topic, bag, "navi")
        self._construct_navi(update, timestamp, self._navi_100c_msg, self._navi_100c_topic, bag, "navi_100c")
        self._construct_imu(update, timestamp, self._imu_msg, "imu")
        # self._construct_imu(update, timestamp, self._slave_imu_msg, "slave_imu")
        # self._construct_imu(update, timestamp, self._imu_backup_msg, "imu_backup")
        # self._construct_error_info(update, timestamp, self._egopose_error_msg, "egopose_error")
        # self._construct_error_info(update, timestamp, self._ins_error_msg, "ins_error")
        self._construct_localization(update, timestamp, self._msim_pose_location_msg,
                                     "/vehicle/msim_pose_location_point", self._const.msim_pose_location_topic, bag)
        self._construct_msim_pose(update, timestamp, self._msim_pose_msg, "msim_pose")
        self._construct_msim_pose(update, timestamp, self._msim_pose_location_msg, "msim_pose_location")
        self._construct_plan_relative(update, timestamp, self._plan_msg)
        self._construct_mpc_traj(update, self._mpc_traj_msg)
        self._construct_prediction_common(update, timestamp)
        self._construct_plan_log_relative(update, timestamp, self._plan_log_msg, True)
        self._construct_plan_log_relative(update, timestamp, self._np_plan_log_msg, False)
        self._construct_risk_model_log(update, timestamp, self._risk_model_test_msg, self._risk_model_topic)
        self._construct_risk_model_mlog(update, timestamp, self._risk_model_mlog_msg)
        self._construct_tracklets(update, self._perception_msg)
        self._construct_tracklets_operator_add(update, self._perception_new_msg)
        self._construct_tracklets_detection(update, self._bev_detection_front_raw_msg, flag='bev_front_')
        self._construct_tracklets_detection(update, self._bev_detection_fisheye_raw_msg, flag='bev_fisheye_')
        # self._construct_tracklets_detection(update, self._detection_raw_msg, flag='detection_raw_')
        self._construct_tracklets_detection(update, self._perception_vision_object_msg)
        self._construct_tracklets_with_lidar(update, self._perception_lidar_msg)
        self._construct_tracklets_with_lidar(update, self._objects_tracking_msg, flag1='vision_obs/fusion')
        self._construct_tracklets_truth(update, self._perception_truth_msg)
        self._construct_lane(update, timestamp, self._worldmodel_msg, '/worldmodel/processed_map')
        self._construct_control_command(update, timestamp, self._control_command_msg)
        self._construct_traffic_light_relative(update, timestamp, self._traffic_light_msg)
        self._construct_camera(update, self._front_camera_topic, self._front_camera_msg)
        self._construct_camera(update, self._left_camera_topic, self._left_camera_msg)
        self._construct_camera(update, self._right_camera_topic, self._right_camera_msg)
        self._construct_camera(update, self._front_fisheye_camera_topic, self._front_fisheye_camera_msg)
        self._construct_camera(update, self._front_far_camera_topic, self._front_far_camera_msg)
        self._construct_camera(update, self._left_front_camera_topic, self._left_front_camera_msg)
        self._construct_camera(update, self._left_rear_camera_topic, self._left_rear_camera_msg)
        self._construct_camera(update, self._right_front_camera_topic, self._right_front_camera_msg)
        self._construct_camera(update, self._right_rear_camera_topic, self._right_rear_camera_msg)
        self._construct_camera(update, self._rear_mid_camera_topic, self._rear_mid_camera_msg)
        self._construct_camera(update, self._rear_fisheye_camera_topic, self._rear_fisheye_camera_msg)
        self._construct_adas(update, timestamp, bag)
        self._construct_full_data(update, timestamp, bag)
        self._construct_prediction_log(update, timestamp, self._prediction_log_msg)
        self._construct_chassis_report(update, timestamp, self._chassis_report_msg)
        self._construct_wheel_report_log(update, timestamp, self._wheel_report_msg)
        self._construct_controller_log_relative(update, timestamp, self._controller_log_msg)
        self._construct_state(update, timestamp, self._state_machine_sminfo_msg)
        self._construct_map_limit(update, timestamp, self._driver_behavior_msg)
        self._construct_turn_signal(update, timestamp, self._plan_msg)
        self._construct_time_traversing(update, timestamp)
        self._construct_apa_planning(timestamp, update, self._apa_planning_msg)
        self.construct_radar_point(update, '/perception/radar/result_front', self._perception_radar_result_front_msg)
        self.construct_radar_point(update, '/perception/radar/result_lc', self._perception_radar_result_lc_msg)
        self.construct_radar_point(update, '/perception/radar/result_lr', self._perception_radar_result_lr_msg)
        self.construct_radar_point(update, '/perception/radar/result_rc', self._perception_radar_result_rc_msg)
        self.construct_radar_point(update, '/perception/radar/result_rr', self._perception_radar_result_rr_msg)
        # 传True用于标识msg，msg为self._road_edge_msg/self._mb_road_edge_msg时不用判断lane.index数值
        # self._construct_road_edge(update, timestamp, self._mb_road_edge_msg, '/vehicle/mb_lidar_road_edge', True)
        # self._construct_lane_line(update, timestamp, self._mb_road_edge_msg, '/vehicle/mb_lidar_lane', '/vehicle/mb_lidar_center_line')
        self._construct_road_edge(update, timestamp, self._road_edge_msg, '/vehicle/lidar_road_edge', True)
        self._construct_lane_line(update, timestamp, self._road_edge_msg, '/vehicle/lidar_lane',
                                  '/vehicle/lidar_center_line')
        self._construct_road_edge(update, timestamp, self._perception_vision_lane_msg, '/vehicle/vision_road_edge',
                                  False)
        self._construct_lane_line(update, timestamp, self._perception_vision_lane_msg, '/vehicle/vision_lane',
                                  '/vehicle/vision_center_line', '/vehicle/vision_stop_line')
        self._construct_origin_lane_line(update, timestamp, self._perception_vision_lane_msg)
        self._construct_road_edge(update, timestamp, self._perception_fusion_lane_msg, '/vehicle/fusion_road_edge',
                                  False)
        self._construct_lane_line(update, timestamp, self._perception_fusion_lane_msg, '/vehicle/fusion_lane',
                                  '/vehicle/fusion_center_line')
        self._construct_road_edge(update, timestamp, self._truth_vision_msg, '/truth/vision_road_edge', False)
        self._construct_lane_line(update, timestamp, self._truth_vision_msg, '/truth/vision_lane',
                                  '/truth/vision_center_line')
        self._construct_road_edge(update, timestamp, self._truth_lidar_rb_msg, '/truth/lidar_rb_road_edge', False)
        self._construct_lane_line(update, timestamp, self._truth_lidar_rb_msg, '/truth/lidar_rb_lane')
        # self._construct_roadline(update, timestamp, self._msim_ego_lane_msg, '/vehicle/msim_ego/vision_lane')
        self._construct_np_planning_info(update, timestamp, self._np_planning_info_msg)
        self._construct_adas_objects(update, timestamp, self._objects_interface_msg,
                                     '/info/adas_adapter/objectsinterface')
        self._construct_road_edge(update, timestamp, self._roadline_perception_msg, '/vehicle/adas_adapter/roadline',
                                  False)
        self._construct_lane_line(update, timestamp, self._roadline_perception_msg, '/vehicle/adas_adapter/vision_lane')
        self._construct_e2e_mode_state(update, timestamp, self._state_machine_sminfo_msg)
        self._construct_perception_vision_traffic_sign(update, timestamp,
                                                       self._perception_vision_localization_sign_pole_lane)
        self._construct_broker_mapinfo2adas(update, timestamp, self._broker_mapinfo2adas)
        self._construct_topic_timestamp(update, timestamp)
        # self._construct_perception_ground_line(update, self._perception_ground_line_msg)
        self._construct_fusion_parking_slot_local(update, self._perception_parking_slot_msg)
        # 构造未来的egopose的真实轨迹
        self.construct_future_pose(bag, update, future_pose_timestamp)
        # 构造未来的障碍物的真实轨迹
        self.construct_future_tracklets_trajectory(bag, update, future_perception_timestamp, perception_align_timestamp)
        # construct_complete_info
        for topic, msg_name in const.complete_info_align_topic_dict.items():
            msg = getattr(self, f'_{msg_name}', None)
            self._construct_complete_info(update, timestamp, msg, f'/info{topic}')
        used_data.update({'current_status': self._CURRENT_STATE})
        used_data.update({'e2e_mode': self._current_e2e_mode})
        return update, used_data

    # 前端展示流的名字及其格式定义
    def get_metadata(self, const):
        if not self._metadata:
            self._metadata = {
                "type": "xviz/metadata",
                "data": {
                    "version": "2.0.1",
                    "streams": {
                        "/vehicle_pose": {"category": "POSE"},
                        "/vehicle_msim_pose": {"category": "POSE"},
                        "/vehicle_msim_pose_location": {"category": "POSE"},
                        "/vehicle/velocity": {"category": "TIME_SERIES", "units": "m/s", "scalar_type": "FLOAT"},
                        "/vehicle/acceleration-y": {"category": "TIME_SERIES", "units": "m/s^2",
                                                    "scalar_type": "FLOAT"},
                        "/vehicle/acceleration-x": {"category": "TIME_SERIES", "units": "m/s^2", "scalar_type": "FLOAT"}
                    },
                    "ui_config": {
                        "Metrics": {
                            "name": "Metrics",
                            "config": {
                                "type": "PANEL",
                                "children": [{
                                    "type": "METRIC",
                                    "streams": ["/vehicle/acceleration-x"],
                                    "title": "Acceleration-x",
                                    "description": "The x acceleration of the vehicle"
                                },
                                    {
                                        "type": "METRIC",
                                        "streams": ["/vehicle/acceleration-y"],
                                        "title": "Acceleration-y",
                                        "description": "The y acceleration of the vehicle"
                                    },
                                    {
                                        "type": "METRIC",
                                        "streams": ["/vehicle/velocity"],
                                        "title": "Velocity",
                                        "description": "The velocity of the vehicle"
                                    }],
                                "name": "Metrics"
                            }
                        },
                        "Vehicle": {
                            "name": "Vehicle",
                            "config": {
                                "height": self._vehicle_height,
                                'width': self._vehicle_width,
                                'length': self._vehicle_length,
                                'offset': self._vehicle_offset
                            }
                        }
                    }
                }
            }
            # vehicle相关
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/planning", "VEHICLE_RELATIVE", False, "#47B27588", 1.4, 1))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/planning_point", "VEHICLE_RELATIVE", 0.15, 0, "#6cff43"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/apa_planning_point", "VEHICLE_RELATIVE", 0.15, 0, "#d2691e"))
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/vehicle/planning_polygons", "VEHICLE_RELATIVE", "#6cff4380",
                                                "#6cff4380", 0.2, True))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/true_pose_points", "VEHICLE_RELATIVE", 0.15, 0, "#CAE1FF"))
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/vehicle/true_pose_polygons", "VEHICLE_RELATIVE", "#CAE1FF80",
                                                "#CAE1FF", self._vehicle_height, True))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/pose_point", "GEOGRAPHIC", 0.1, 0, "#fb0"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/common_pose_point", "GEOGRAPHIC", 0.1, 0, "#1E90FF"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/gnss_rtk_point", "GEOGRAPHIC", 0.15, 0, "#d2691e"))
            # self._metadata['data']['streams'].update(self.construct_circle_for_meta("/vehicle/gnss_spp_point", "GEOGRAPHIC", 0.15, 0, "#0000CD"))
            # self._metadata['data']['streams'].update(self.construct_circle_for_meta("/vehicle/gnss_data_point", "GEOGRAPHIC", 0.15, 0, "#d2691e"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/navi_point", "GEOGRAPHIC", 0.1, 0, "#FF00FF"))
            # self._metadata['data']['streams'].update(self.construct_circle_for_meta("/vehicle/navi_100c_point", "GEOGRAPHIC", 0.1, 0, "#FFE4C4"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/msim_pose_location_point", "GEOGRAPHIC", 0.1, 0, "#7FFF00"))
            # self._metadata['data']['streams'].update(self.construct_polyline_for_meta("/vehicle/perception_ground_line", "VEHICLE_RELATIVE", False, "#ffffff", 0.3, 1))
            # 点云相关
            self._metadata['data']['streams'].update(
                self.construct_point_for_meta("/pointCloud/multi_scan/point", "VEHICLE_RELATIVE", 0.5))

            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/reference_line", "VEHICLE_RELATIVE", False, "#ffffff", 0.3,
                                                 1))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/left_lane_boundary",
                                                          dashline_parameter=[[1, [240, 230, 140, 200], [30, 40]],
                                                                              [1, [144, 238, 144, 200], [30, 40]]],
                                                          solidline_parameter=[[1, [151, 255, 255, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/right_lane_boundary",
                                                          dashline_parameter=[[1, [240, 230, 140, 200], [30, 40]],
                                                                              [1, [144, 238, 144, 200], [30, 40]]],
                                                          solidline_parameter=[[1, [151, 255, 255, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/left_road_edge", "VEHICLE_RELATIVE", True, "#ffffff", 0.1,
                                                 1))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/right_road_edge", "VEHICLE_RELATIVE", True, "#ffffff", 0.1,
                                                 1))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/lidar_continuous_RB", solidline_parameter=[[1, [127, 255, 212, 200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/lidar_discontinuous_RB", solidline_parameter=[[1, [173, 255, 47, 200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/lidar_obstacle_RB", solidline_parameter=[[1, [255, 215, 0, 200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/lidar_height_limit_RB", solidline_parameter=[[1, [238, 233, 233, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/lidar_road_edge",
                                                          solidline_parameter=[[1, [148, 0, 211, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/lidar_center_line",
                                                          solidline_parameter=[[1, [187, 255, 255, 255]]]))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/lidar_lane",
                                                                                               dashline_parameter=[[1, [
                                                                                                   173, 255, 47, 200],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [
                                                                                                                         173,
                                                                                                                         255,
                                                                                                                         47,
                                                                                                                         200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/mb_lidar_road_edge", solidline_parameter=[[1, [118, 238, 198, 200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/mb_lidar_center_line", solidline_parameter=[[1, [255, 245, 238, 255]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/mb_lidar_lane", dashline_parameter=[[1, [230, 230, 250, 200], [30, 40]]], solidline_parameter=[[1, [173, 255, 47, 200]]]))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/vision_lane",
                                                                                               dashline_parameter=[[1,
                                                                                                                    [0,
                                                                                                                     255,
                                                                                                                     255,
                                                                                                                     200],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [0,
                                                                                                                      255,
                                                                                                                      255,
                                                                                                                      200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_road_edge",
                                                          solidline_parameter=[[1, [30, 144, 255, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_center_line",
                                                          solidline_parameter=[[1, [255, 222, 173, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_stop_line",
                                                          solidline_parameter=[[1.5, [255, 255, 0, 255]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/origin_lane_line",
                                                          dashline_parameter=[[1, [240, 230, 140, 200], [30, 40]]],
                                                          solidline_parameter=[[1, [240, 230, 140, 200]],
                                                                               [1, [144, 238, 144, 200]],
                                                                               [1, [151, 255, 255, 200]]]))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/fusion_lane",
                                                                                               dashline_parameter=[[1, [
                                                                                                   253, 245, 230, 200],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [
                                                                                                                         253,
                                                                                                                         245,
                                                                                                                         230,
                                                                                                                         200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/fusion_road_edge",
                                                          solidline_parameter=[[1, [187, 255, 255, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/fusion_center_line",
                                                          solidline_parameter=[[1, [144, 238, 144, 200]]]))
            # self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/msim_ego/vision_lane", dashline_parameter=[[1, [240, 230, 140, 200], [30, 40]]], solidline_parameter=[[1, [240, 230, 140, 200]], [1, [144, 238, 144, 200]], [1, [255, 228, 196, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/true_pose_trajectory", "FLOAT"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/steering_wheel", "FLOAT"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/autonomy_state", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/vehicle/vMap", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/driverSetCruiseSpeed", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_left", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_left/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_right", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_right/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_middle", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_middle/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/turn_signal", "STRING"))
            # radar相关
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/radar/result_front/points", "VEHICLE_RELATIVE", 0.6, 0, "#00ff00"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/radar/result_front/label", "VEHICLE_RELATIVE", 11, "#000000", 400))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/radar/result_lc/points", "VEHICLE_RELATIVE", 0.3, 0, "#00ff00"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/radar/result_lc/label", "VEHICLE_RELATIVE", 11, "#000000", 400))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/radar/result_lr/points", "VEHICLE_RELATIVE", 0.3, 0, "#00ff00"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/radar/result_lr/label", "VEHICLE_RELATIVE", 11, "#000000", 400))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/radar/result_rc/points", "VEHICLE_RELATIVE", 0.3, 0, "#00ff00"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/radar/result_rc/label", "VEHICLE_RELATIVE", 11, "#000000", 400))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/radar/result_rr/points", "VEHICLE_RELATIVE", 0.3, 0, "#00ff00"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/radar/result_rr/label", "VEHICLE_RELATIVE", 11, "#000000", 400))
            # lidar_obs相关
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/lidar_obs/objects/polygons", "VEHICLE_RELATIVE", True,
                                                    "rgba(152,251,152,0.5)", "#00ffff80", "#00ffff", "#00ffff80",
                                                    "#00ffff", "#00ffff80", "#00ffff", "#00ffff80", "#00ffff"))
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/lidar_obs/objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(152,251,152,0.5)", "#00ffff80", "#00ffff", "#00ffff80",
                                                    "#00ffff", "#00ffff80", "#00ffff", "#00ffff80", "#00ffff"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/lidar_obs/tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#ffc0cb"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/lidar_obs/label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/vision_obs/fusion/objects/polygons", "VEHICLE_RELATIVE", True,
                                                    "rgba(255,99,71,0.5)", "#FFE1FF80", "#FFE1FF", "#FFE1FF80",
                                                    "#FFE1FF", "#FFE1FF80", "#FFE1FF", "#FFE1FF80", "#FFE1FF"))
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/vision_obs/fusion/objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(255,99,71,0.5)", "#FFE1FF80", "#FFE1FF", "#FFE1FF80",
                                                    "#FFE1FF", "#FFE1FF80", "#FFE1FF", "#FFE1FF80", "#FFE1FF"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vision_obs/fusion/tracking_point", "VEHICLE_RELATIVE", 0.01, 0,
                                               "#9B30FF"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/vision_obs/fusion/label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))
            # vision_obs相关
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/vision_obs/objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(255,99,71,0.5)", "#da70d680", "#da70d6", "#da70d680",
                                                    "#da70d6", "#da70d680", "#da70d6", "#da70d680", "#da70d6"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vision_obs/tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#7fffd4"))
            # self._metadata['data']['streams'].update(self.construct_obj_polygon_for_meta("/vision_obs/detection_raw_objects/bbox", "VEHICLE_RELATIVE", True, "rgba(255,99,71,0.5)", "#FFA50080", "#FFA500", "#FFA50080", "#FFA500", "#FFA50080", "#FFA500", "#FFA50080", "#FFA500"))
            # self._metadata['data']['streams'].update(self.construct_circle_for_meta("/vision_obs/detection_raw_tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#7fffd4"))
            # tracklets相关
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/tracklets/objects/polygons", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#80808080", "#50B3FF", "#957FCE80",
                                                    "#957FCE", "#FF000080", "#FF0000", "#E2E2E280", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/tracklets/objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#50B3FF80", "#50B3FF", "#957FCE80",
                                                    "#957FCE", "#FF000080", "#FF0000", "#E2E2E280", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#FFC043"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/tracklets/label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))
            # self._metadata['data']['streams'].update(self.construct_obj_polygon_for_meta("/tracklets/smooth_objects/polygons", "VEHICLE_RELATIVE", True, "rgba(224,16,16,0.5)", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00"))
            # self._metadata['data']['streams'].update(self.construct_obj_polygon_for_meta("/tracklets/smooth_objects/bbox", "VEHICLE_RELATIVE", True, "rgba(205,205,0,0.5)", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00", "#CDCD0080", "#CDCD00"))
            # self._metadata['data']['streams'].update(self.construct_circle_for_meta("/tracklets/smooth_tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#FFC043"))
            # self._metadata['data']['streams'].update(self.construct_text_for_meta("/tracklets/smooth_label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory1", "VEHICLE_RELATIVE", False, "#7FFF00",
                                                 0.1, 1))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/common_trajectory_points", "VEHICLE_RELATIVE", 0.15, 0,
                                               "#ba55d3"))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory2", "VEHICLE_RELATIVE", False, "#FFFF00",
                                                 0.1, 1))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory3", "VEHICLE_RELATIVE", False, "#FFB6C1",
                                                 0.1, 1))
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/tracklets/common_trajectory1_polygons", "VEHICLE_RELATIVE",
                                                "#ba55d380", "#ba55d3", 0.2, True))
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/tracklets/common_trajectory2_polygons", "VEHICLE_RELATIVE",
                                                "#FFFF0080", "#FFFF00", 0.2, True))
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/tracklets/common_trajectory3_polygons", "VEHICLE_RELATIVE",
                                                "#FFB6C180", "#FFB6C1", 0.2, True))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/tracklets/true_tracking_trajectory", "FLOAT"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/true_trajectory_points", "VEHICLE_RELATIVE", 0.15, 0,
                                               "#ffff00"))
            # operator_add的障碍物
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/tracklets/operator_add_objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#50B3FF80", "#50B3FF", "#957FCE80",
                                                    "#957FCE", "#FF000080", "#FF0000", "#E2E2E280", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/operator_add_tracking_point", "VEHICLE_RELATIVE", 0.01, 0,
                                               "#FFC043"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/tracklets/operator_add_label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))

            # truth相关
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/truth/tracklets_objects", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#FAFAD2C8", "#FAFAD2", "#FA8072C8",
                                                    "#FA8072", "#E01010C8", "#E01010", "#E2E2E2C8", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/truth/tracklets_tracking_point", "VEHICLE_RELATIVE", 0.2, 0,
                                               "#FFC043"))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/truth/vision_lane",
                                                                                               dashline_parameter=[[1, [
                                                                                                   152, 251, 152, 200],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [
                                                                                                                         152,
                                                                                                                         251,
                                                                                                                         152,
                                                                                                                         200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/truth/vision_center_line",
                                                          solidline_parameter=[[1, [255, 130, 71, 256]]]))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/truth/lidar_rb_lane",
                                                                                               dashline_parameter=[[1, [
                                                                                                   238, 233, 199, 256],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [
                                                                                                                         238,
                                                                                                                         233,
                                                                                                                         199,
                                                                                                                         256]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/truth/vision_road_edge",
                                                          solidline_parameter=[[1, [147, 112, 219, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/truth/lidar_rb_road_edge",
                                                          solidline_parameter=[[1, [255, 165, 0, 256]]]))
            # info相关
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/acc_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/prediction/log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/lateral_decision", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/plan/hmi", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/lateral_decision_debug", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/map_planning", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/prediction_object", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/plan/data_mining", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/risk_model/log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/pose_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/msim_pose_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/msim_pose_location_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/chassis_report_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/wheel_report_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/driver_behavior/driver_behavior_info", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/datacollector/driver_behavior", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/topic/timestamp", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/np_planning", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/gnss/rtk", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/apa_planning", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/gnss/spp", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/gnss/data", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/navi", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/navi_100c", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/imu", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/slave_imu", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/imu_backup", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/egopose_error", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/ins_error", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/msd/endpoint/control_command", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/e2e_mode", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/controller/log", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/hermes/risk_model/risk", "STRING"))
            # self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/risk_model/risk_model", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/map_limit_speed", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta(f"/info{self._state_machine_topic}", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta(f"/info{self._odd_detection_topic}", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta(f"/info{self._planning_to_statemachine_topic}", "STRING"))

            # 批量生成meta
            for topic in (const.adas_topic + const.full_data_topic + list(const.complete_info_align_topic_dict.keys())):
                self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta(f"/info{topic}", "STRING"))
            # pas相关
            self._metadata['data']['streams'].update(
                self.construct_polygon_for_meta("/pas/fusion_parking_slot_local", "VEHICLE_RELATIVE", "#6cff4380",
                                                "#98fb98", 0, True, False))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/pas/fusion_parking_slot_local/label", "VEHICLE_RELATIVE", 12, "#ffffff",
                                             1000))
            # inner info, inner开头的流为前后端内部使用，不在前端展示开关
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/traffic_signs", "STRING"))
            # control相关
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/controller/mpc_traj", "VEHICLE_RELATIVE", False, "#00FFFF", 0.3, 1))
            # look_ahead相关的
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/look_ahead/obs_space_time_trajectory1", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/look_ahead/obs_space_time_trajectory2", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/look_ahead/obs_space_time_trajectory3", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/look_ahead/obs_true_trajectory", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/look_ahead/ego_space_time", "STRING"))
            # graph相关
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/graph/trajectory/curvature_graph", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/graph/obstacle/coordinate_graph", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/graph/obstacle/velocity_graph", "STRING"))
            for camera_topic in [self._front_camera_topic, self._left_camera_topic, self._right_camera_topic,
                                 self._front_fisheye_camera_topic,
                                 self._front_far_camera_topic, self._left_front_camera_topic,
                                 self._left_rear_camera_topic, self._right_front_camera_topic,
                                 self._right_rear_camera_topic, self._rear_mid_camera_topic,
                                 self._rear_fisheye_camera_topic]:
                if camera_topic != '' and camera_topic not in self.skips:
                    self._camera_topic_for_meta.append(f'/camera{camera_topic}')
            for key in self._video_av_dict:
                if key in self._camera_topic_for_meta:
                    continue
                self._camera_topic_for_meta.append(key)
            camera_config = {
                "Camera": {
                    "name": "Camera",
                    "config": {
                        "type": "PANEL",
                        "children": [],
                        "name": "Camera"
                    }
                }
            }
            for camera in self._camera_topic_for_meta:
                # 输出不同camera的图像尺寸
                if 'render' in camera:
                    size = [1920, 2160]
                elif 'cylinder/image_raw' in camera:
                    size = [1024, 768]
                elif 'fisheye' in camera:
                    size = [1920, 1200]
                else:
                    size = [3840, 2160]
                # front、left、right、rear摄像头名称保持统一
                for camera_flag in ['camera_front_wide', 'camera_front_far', 'camera_left_fisheye',
                                    'camera_right_fisheye', 'camera_rear_fisheye']:
                    if camera_flag in camera:
                        camera = f'/camera/sensor/{camera_flag}/image_desensitized/compressed'
                        break
                camera_dict = {
                    "type": "VIDEO",
                    "cameras": camera,
                    "size": {'width': size[0], 'height': size[1]}
                }
                camera_config["Camera"]["config"]["children"].append(camera_dict)
                self._metadata['data']['streams'].update({camera: {"category": "PRIMITIVE", "primitive_type": "IMAGE"}})
            self._metadata['data']['ui_config'].update(camera_config)
            # 仿真bag存在自研定位时，bag包原始车颜色调整为黄色，仿真车颜色调整为灰白色
            if self._location_msim_flag:
                self._metadata['data']['streams']["/vehicle_msim_pose_location"].update(
                    {'stream_style': {'color': [255, 255, 0, 100]}})
        return self._metadata

    def get_metadata_online(self):
        if not self._metadata:
            self._metadata = {
                "type": "xviz/metadata",
                "data": {
                    "version": "2.0.1",
                    "streams": {
                        "/vehicle_pose": {"category": "POSE"},
                        "/vehicle/velocity": {"category": "TIME_SERIES", "units": "m/s", "scalar_type": "FLOAT"},
                        "/vehicle/acceleration-y": {"category": "TIME_SERIES", "units": "m/s^2",
                                                    "scalar_type": "FLOAT"},
                        "/vehicle/acceleration-x": {"category": "TIME_SERIES", "units": "m/s^2", "scalar_type": "FLOAT"}
                    },
                    "ui_config": {
                        "Metrics": {
                            "name": "Metrics",
                            "config": {
                                "type": "PANEL",
                                "children": [{
                                    "type": "METRIC",
                                    "streams": ["/vehicle/acceleration-x"],
                                    "title": "Acceleration-x",
                                    "description": "The x acceleration of the vehicle"
                                }, {
                                    "type": "METRIC",
                                    "streams": ["/vehicle/acceleration-y"],
                                    "title": "Acceleration-y",
                                    "description": "The y acceleration of the vehicle"
                                },
                                    {
                                        "type": "METRIC",
                                        "streams": ["/vehicle/velocity"],
                                        "title": "Velocity",
                                        "description": "The velocity of the vehicle"
                                    }],
                                "name": "Metrics"
                            }
                        },
                        "Vehicle": {
                            "name": "Vehicle",
                            "config": {
                                "height": self._vehicle_height,
                                'width': self._vehicle_width,
                                'length': self._vehicle_length,
                                'offset': self._vehicle_offset
                            }
                        }
                    }
                }
            }
            # vehicle相关
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/planning", "VEHICLE_RELATIVE", False, "#47B27588", 1.4, 1))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/planning_point", "VEHICLE_RELATIVE", 0.15, 0, "#6cff43"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/vehicle/pose_point", "VEHICLE_RELATIVE", 0.1, 0, "#fb0"))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/reference_line", "VEHICLE_RELATIVE", False, "#ffffff", 0.3,
                                                 1))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/left_lane_boundary", "VEHICLE_RELATIVE", False, "#998d8d",
                                                 0.05, 0.6))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/right_lane_boundary", "VEHICLE_RELATIVE", False, "#998d8d",
                                                 0.05, 0.6))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/left_road_edge", "VEHICLE_RELATIVE", True, "#ffffff", 0.1,
                                                 1))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/vehicle/right_road_edge", "VEHICLE_RELATIVE", True, "#ffffff", 0.1,
                                                 1))
            self._metadata['data']['streams'].update(self.construct_mixed_data_config_for_meta("/vehicle/vision_lane",
                                                                                               dashline_parameter=[[1,
                                                                                                                    [0,
                                                                                                                     255,
                                                                                                                     255,
                                                                                                                     200],
                                                                                                                    [30,
                                                                                                                     40]]],
                                                                                               solidline_parameter=[[1,
                                                                                                                     [0,
                                                                                                                      255,
                                                                                                                      255,
                                                                                                                      200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_road_edge",
                                                          solidline_parameter=[[1, [30, 144, 255, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_center_line",
                                                          solidline_parameter=[[1, [255, 222, 173, 200]]]))
            self._metadata['data']['streams'].update(
                self.construct_mixed_data_config_for_meta("/vehicle/vision_stop_line",
                                                          solidline_parameter=[[1.5, [255, 255, 0, 255]]]))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/steering_wheel", "FLOAT"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/autonomy_state", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_left", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_left/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_right", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_right/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/traffic_light_middle", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/vehicle/traffic_light_middle/count_number", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/vehicle/turn_signal", "STRING"))
            # tracklets相关
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/tracklets/objects/polygons", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#80808080", "#50B3FF", "#957FCE80",
                                                    "#957FCE", "#FF000080", "#FF0000", "#E2E2E280", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_obj_polygon_for_meta("/tracklets/objects/bbox", "VEHICLE_RELATIVE", True,
                                                    "rgba(224,16,16,0.5)", "#50B3FF80", "#50B3FF", "#957FCE80",
                                                    "#957FCE", "#FF000080", "#FF0000", "#E2E2E280", "#E2E2E2"))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/tracking_point", "VEHICLE_RELATIVE", 0.01, 0, "#FFC043"))
            self._metadata['data']['streams'].update(
                self.construct_text_for_meta("/tracklets/label", "VEHICLE_RELATIVE", 15, "#ffffff", 1000))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory1", "VEHICLE_RELATIVE", False, "#7FFF00",
                                                 0.1, 1))
            self._metadata['data']['streams'].update(
                self.construct_circle_for_meta("/tracklets/common_trajectory_points", "VEHICLE_RELATIVE", 0.15, 0,
                                               "#ba55d3"))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory2", "VEHICLE_RELATIVE", False, "#FFFF00",
                                                 0.1, 1))
            self._metadata['data']['streams'].update(
                self.construct_polyline_for_meta("/tracklets/common_trajectory3", "VEHICLE_RELATIVE", False, "#FFB6C1",
                                                 0.1, 1))
            # perception相关
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/inner/traffic_signs", "STRING"))
            # info相关
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/pose_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/chassis_report_log", "STRING"))
            self._metadata['data']['streams'].update(
                self.construct_scalar_type_for_meta("/info/vehicle/wheel_report_log", "STRING"))
            self._metadata['data']['streams'].update(self.construct_scalar_type_for_meta("/info/e2e_mode", "STRING"))
        return self._metadata

    # 构建自车未来轨迹点
    def construct_future_pose(self, bag, update, future_pose_timestamp):
        if len(future_pose_timestamp) != 0 and self._live is not True:
            points = []
            pose_line = []
            polygons = []
            pose = update['poses']['/vehicle_pose']['pose']
            ego_pose_topic = self.get_topic_name_from_priority(self._const.ego_pose_topic_priority,
                                                               bag.get_type_and_topic_info().topics.keys())
            for i in range(0, len(future_pose_timestamp)):
                # true_pose_points和true_pose_points 每隔500ms画一次
                if i % 5 != 0:
                    continue
                # 读取每一帧egopose的消息
                future_pose_msg = utils.get_msg(bag, ego_pose_topic, future_pose_timestamp[i])
                if future_pose_msg is None:
                    continue
                r = self._transfer2relative_offset(future_pose_msg.position.position_local.x,
                                                   future_pose_msg.position.position_local.y, pose['x'], pose['y'],
                                                   pose['yaw_new'])
                pose_line.extend([r['x'], r['y'], 0])
                rotation, diff_yaw, new_transform_q = self.get_rotation_diff_yaw(future_pose_msg)
                yaw_new = rotation['yaw'] + diff_yaw
                future_pose_dict = {
                    'x': future_pose_msg.position.position_local.x,
                    'y': future_pose_msg.position.position_local.y
                }
                vertices = self._calculate_shape_vertex_dict(
                    self._vehicle_length,
                    self._vehicle_width,
                    future_pose_dict,
                    yaw_new,
                    pose)
                polygons.append({
                    'vertices': vertices,
                })
                points.append({
                    'center': [r['x'], r['y'], 0.05]
                })
            update['primitives']['/vehicle/true_pose_points'] = {
                'circles': points
            }
            update['primitives']["/vehicle/true_pose_polygons"] = {
                "polygons": polygons
            }
            update['time_series'].append({
                "timestamp": update['poses']['/vehicle_pose']['timestamp'],
                "streams": [
                    "/vehicle/true_pose_trajectory"
                ],
                "values": {
                    "doubles": [pose_line]
                }
            })
            return update

    # 构建障碍物未来轨迹点
    def construct_future_tracklets_trajectory(self, bag, update, future_perception_timestamp,
                                              perception_align_timestamp):
        if len(future_perception_timestamp) != 0 and self._live is not True:
            tracklet_lines = {}
            trajectory_circles = []
            trajectory_point = {}
            line_coordinate = []
            line_velocity = []
            true_trajectory = {}
            pose = update['poses']['/vehicle_pose']['pose']
            cur_tracking_polygons = update['primitives']['/tracklets/objects/polygons']['polygons']
            cur_tracking_bbox = update['primitives']['/tracklets/objects/bbox']['polygons']
            for polygon in cur_tracking_polygons:
                if polygon['base']['classes'] == 'Unknown':
                    continue
                r = self._transfer2relative_offset(polygon['base']['x'], polygon['base']['y'], pose['x'], pose['y'],
                                                   pose['yaw_new'])
                tracklet_lines[polygon['base']['object_id']] = [r['x'], r['y'], 0]
                trajectory_point[polygon['base']['object_id']] = {
                    "coordinate": [{'x': polygon['base']['x'], 'y': polygon['base']['y'],
                                    'tooltip': {"index": 0, "timestamp_diff": "0ms"}}],
                    "velocity": [
                        {'x': 0, 'y': polygon['base']['vel'], 'tooltip': {"index": 0, "timestamp_diff": "0ms"}}]
                }
                true_trajectory.update({
                    f'true_polygon_{polygon["base"]["object_id"]}': {
                        'height': polygon['base']['style']['height'],
                        'vertices': [polygon['vertices']]
                    }
                })
            for bbox in cur_tracking_bbox:
                if bbox['base']['classes'] == 'Unknown':
                    continue
                true_trajectory.update({
                    f'true_bbox_{bbox["base"]["object_id"]}': {
                        'height': bbox['base']['style']['height'],
                        'vertices': [bbox['vertices']]
                    }
                })

            index = 0
            for timestamp in future_perception_timestamp:
                index = index + 1
                # 读取每一帧perception的消息
                future_perception_msg = utils.get_msg(bag, '/perception/fusion/object', timestamp)
                if future_perception_msg is None:
                    continue
                timestamp_diff = round(
                    perception_align_timestamp[index] * 1000 - perception_align_timestamp[index - 1] * 1000)
                for tracklet in future_perception_msg.perception_fusion_objects_data:
                    id = str(tracklet.track_id)
                    if id in tracklet_lines:
                        r = self._transfer2relative_offset(tracklet.position.x, tracklet.position.y, pose['x'],
                                                           pose['y'], pose['yaw_new'])
                        vel = round(math.hypot(tracklet.velocity.x, tracklet.velocity.y), self._ROUND_NUMBER)
                        tracklet_lines[id].extend([r['x'], r['y'], 0])
                        trajectory_point[id]["coordinate"].append({'x': tracklet.position.x, 'y': tracklet.position.y,
                                                                   'tooltip': {"index": index,
                                                                               "timestamp_diff": f'{timestamp_diff}ms'}})
                        trajectory_point[id]["velocity"].append({'x': index, 'y': vel, 'tooltip': {"index": index,
                                                                                                   "timestamp_diff": f'{timestamp_diff}ms'}})
                        trajectory_circles.append(
                            {'center': [r['x'], r['y'], 0], 'base': {'object_id': str(id) + "_" + str(index)}})
                        # 未来5s polygon真实轨迹
                        if len(tracklet.polygon_bottom.points) > 0 and index % 2 == 0:
                            vertices_polygon = self._batch_transfer2relative_offset2(tracklet.polygon_bottom.points)
                            true_trajectory[f'true_polygon_{id}']['vertices'].append(vertices_polygon)
                    # 未来5s bbox真实轨迹
                    if index % 2 == 0 and f'true_bbox_{id}' in true_trajectory.keys():
                        vertices_bbox = self._calculate_shape_vertex(
                            tracklet.shape.length,
                            tracklet.shape.width,
                            tracklet.position,
                            tracklet.heading_yaw,
                            self._pose)
                        true_trajectory[f'true_bbox_{id}']['vertices'].append(vertices_bbox)
            polylines = []
            for object_id in tracklet_lines:
                polylines.append(tracklet_lines[object_id])
            update['time_series'].append({
                "timestamp": update['poses']['/vehicle_pose']['timestamp'],
                "streams": [
                    "/tracklets/true_tracking_trajectory"
                ],
                "values": {
                    "doubles": [polylines]
                }
            })
            update['time_series'].append({
                "timestamp": update['poses']['/vehicle_pose']['timestamp'],
                "streams": [
                    "/look_ahead/obs_true_trajectory"
                ],
                "values": {
                    "strings": [true_trajectory]
                }
            })
            update['primitives']['/tracklets/true_trajectory_points'] = {
                "circles": trajectory_circles
            }
            if len(trajectory_point) != 0:
                for key, value in trajectory_point.items():
                    line_coordinate.append(
                        self._construct_line_style(str(key) + f'_true', '#00FFFF', value['coordinate']))
                    line_velocity.append(self._construct_line_style(str(key) + f'_true', '#00FFFF', value['velocity']))
                for item in update['time_series']:
                    # 添加障碍物未来坐标数据
                    if item['streams'] == ['/graph/obstacle/coordinate_graph']:
                        item['values']['strings'][0] = json.loads(item['values']['strings'][0])
                        item['values']['strings'][0]['line_seq_msg'].extend(line_coordinate)
                        item['values']['strings'][0] = json.dumps(item['values']['strings'][0])
                    # 添加障碍物未来速度数据
                    if item['streams'] == ['/graph/obstacle/velocity_graph']:
                        item['values']['strings'][0] = json.loads(item['values']['strings'][0])
                        item['values']['strings'][0]['line_seq_msg'].extend(line_velocity)
                        item['values']['strings'][0] = json.dumps(item['values']['strings'][0])
                        break
            return update

    def get_real_time_message(self, time_offset):
        timestamp = self._timestamp + time_offset
        data = self._construct_real_time_data(timestamp)
        if data is None:
            return None
        result = {
            'type': 'xviz/state_update',
            'data': data
        }
        return result

    def _construct_real_time_data(self, timestamp):
        update, used_data = self.construct_update(self._const, timestamp, None, [], [], [])
        if "poses" not in update:
            return None
        data = {
            "update_type": "INCREMENTAL",
            "updates": [update]
        }
        return data

    def callback_location(self, msg):
        self._ego_pose_msg = msg

    def callback_plan(self, msg):
        self._plan_msg = msg

    def callback_perception(self, msg):
        self._perception_msg = msg

    def callback_prediction_common(self, msg):
        self._prediction_common_msg = msg

    def callback_module_status(self, msg):
        self._module_status_msg = msg

    def callback_vision_lane(self, msg):
        self._perception_vision_lane_msg = msg

    def callback_state_machine_sminfo(self, msg):
        self._state_machine_sminfo_msg = msg

    def callback_traffic_light(self, msg):
        self._traffic_light_msg = msg

    def callback_chassis_report(self, msg):
        self._chassis_report_msg = msg

    def callback_wheel_report(self, msg):
        self._wheel_report_msg = msg

    def listener(self):
        rospy.spin()

    # 计算偏转角
    def get_rotation_diff_yaw(self, msg):
        transform_q = None
        quaternion_global = msg.orientation.quaternion_global
        # 兼容属性值为nan的异常情况
        for attr in ['x', 'y', 'z', 'w']:
            if math.isnan(getattr(quaternion_global, attr)):
                setattr(quaternion_global, attr, 0)
        quaternion_local = msg.orientation.quaternion_local
        rotation = utils.quaternionToEuler(msg.orientation.quaternion_global)
        diff_rotation = utils.quaternionToEuler(msg.transform.transform_llh_to_boot.transform_q)
        diff_yaw = diff_rotation['yaw']
        # 定位状态小于等于3时transform_llh_to_boot.transform_q不对，需要重新计算transform_q
        if msg.status.status_info.common <= 3:
            if utils.get_value_from_quaternion(quaternion_global) != 0 and utils.get_value_from_quaternion(
                    quaternion_local) != 0:
                # 重新计算下transform_q
                g_q = np.asarray([quaternion_global.x, quaternion_global.y, quaternion_global.z, quaternion_global.w])
                l_q = np.asarray([quaternion_local.x, quaternion_local.y, quaternion_local.z, quaternion_local.w])
                transform_q = self._CalculateTransformQ.get_transform_q(g_q, l_q)
                diff_yaw = self._CalculateTransformQ.get_yaw(transform_q[0], transform_q[1], transform_q[2],
                                                             transform_q[3])
            else:
                rotation = utils.quaternionToEuler(msg.orientation.quaternion_local)
        return rotation, diff_yaw, transform_q

    # 构建定位信息
    def _set_latest_pose(self, update, timestamp, msg):
        if msg is not None:
            position = msg.position.position_local
            rotation, diff_yaw, new_transform_q = self.get_rotation_diff_yaw(msg)
            self._pose = {
                'x': position.x,
                'y': position.y,
                'z': position.z,
                'yaw': rotation['yaw'],
                'roll': rotation['roll'],
                'pitch': rotation['pitch'],
                'yaw_new': rotation['yaw'] + diff_yaw
            }
            lon_lat = self._BootCoordinate.enu_to_llh(position.x, position.y, position.z)
            # 添加定位log
            tmp_pose_log = {
                'header': message_converter.convert_ros_message_to_dictionary(msg.header),
                'meta': message_converter.convert_ros_message_to_dictionary(msg.meta),
                'diff_yaw': diff_yaw,
                'status.status_info': message_converter.convert_ros_message_to_dictionary(msg.status.status_info),
                'transform_llh_to_boot': message_converter.convert_ros_message_to_dictionary(
                    msg.transform.transform_llh_to_boot),
                'orientation': message_converter.convert_ros_message_to_dictionary(msg.orientation),
                'orientation.euler_global.yaw': msg.orientation.euler_global.yaw,
                'orientation.euler_global.yaw_to_degree': math.degrees(msg.orientation.euler_global.yaw),
                'orientation.euler_local.yaw': msg.orientation.euler_local.yaw,
                'orientation.euler_local.yaw_to_degree': math.degrees(msg.orientation.euler_local.yaw),
                'angular_velocity.angvelocity_local.vx': msg.angular_velocity.angvelocity_local.vx,
                'angular_velocity.angvelocity_local.vy': msg.angular_velocity.angvelocity_local.vy,
                'angular_velocity.angvelocity_local.vz': msg.angular_velocity.angvelocity_local.vz,
                'velocity.velocity_local.vx': msg.velocity.velocity_local.vx,
                'velocity.velocity_local.vy': msg.velocity.velocity_local.vy,
                'velocity.velocity_local.vz': msg.velocity.velocity_local.vz,
                'acceleration.acceleration_local.ax*9.8': round(msg.acceleration.acceleration_local.ax * 9.8, 3),
                'acceleration.acceleration_local.ax': msg.acceleration.acceleration_local.ax,
                'acceleration.acceleration_local.ay': msg.acceleration.acceleration_local.ay,
                'acceleration.acceleration_local.az': msg.acceleration.acceleration_local.az,
                'position_local.x': msg.position.position_local.x,
                'position_local.y': msg.position.position_local.y,
                'position_local.z': msg.position.position_local.z,
                'position': json.dumps({
                    'position_global': {
                        'latitude': msg.position.position_global.latitude,
                        'longitude': msg.position.position_global.longitude,
                        'altitude': msg.position.position_global.altitude
                    }
                }),
                'position_transform': {
                    'latitude': lon_lat[1],
                    'longitude': lon_lat[0]
                }
            }
            if new_transform_q is not None:
                tmp_pose_log.update({"new_transform_q_when_common<=3": list(new_transform_q)})
            if hasattr(msg, "road_lane_id_info"):
                tmp_pose_log.update(message_converter.convert_ros_message_to_dictionary(msg.road_lane_id_info))
            if hasattr(msg.header, "frame_id"):
                tmp_pose_log.update({"frame_id": msg.header.frame_id})
            if msg.reserved.reserved_data:
                signal_log = self._get_signal_log(msg.reserved.reserved_data)
                tmp_pose_log.update(signal_log)
            if self._msim_bag_flag is True and self._msim_pose_msg is not None:
                position_msim = self._msim_pose_msg.position.position_local
                lon_lat_msim = self._BootCoordinate.enu_to_llh(position_msim.x, position_msim.y, position_msim.z)
                tmp_pose_log.update({
                    'position_msim': json.dumps({
                        'position_global': {
                            'latitude': self._msim_pose_msg.position.position_global.latitude,
                            'longitude': self._msim_pose_msg.position.position_global.longitude,
                            'altitude': self._msim_pose_msg.position.position_global.altitude
                        }
                    }),
                    'position_msim_transform': {
                        'latitude': lon_lat_msim[1],
                        'longitude': lon_lat_msim[0]
                    },
                    'msim.status.status_info.common': self._msim_pose_msg.status.status_info.common,
                    'msim.orientation.euler_global.yaw': self._msim_pose_msg.orientation.euler_global.yaw
                })
            self._pose_log = simplejson.dumps(tmp_pose_log, ignore_nan=True)
        if not self._pose_log == '':
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/vehicle/pose_log"
                ],
                "values": {
                    "strings": [self._pose_log]
                }
            })

    # 根据reserved_data数据映射定位log
    @staticmethod
    def _get_signal_log(reserved_data):
        signal_log = {}
        # 列举不同状态位的状态log
        status_log = {
            0: [
                'road/lane connectivity error in hdmap;',
                'road lane Id invalild;',
                'position error(gnss_rtk/fusion diff > 30m);',
                'velocity error(>100m/s);',
                'imu bias error;',
                'yaw error;',
                'roll pitch error;',
                'global pose jump;',
                'lane is wrong;'
            ],
            1: [
                'gnss rtk false fixed;',
                'main imu msg missing > 3s;',
                'main imu accelerator error;',
                'main imu gyroscope error;',
                'main imu time delay < -10ms;',
                'main imu time delay > 400ms;',
                'main imu msg missing;',
                'using SRS-imu;',
                'hdmap is empty;',
                'perc_spl delay time is wrong;',
                'odo delay time is wrong;',
                'gnss delay time is wrong;',
                'imu delay time is wrong;',
                'perc_spl Frequence is wrong;',
                'odo Frequence is wrong;',
                'gnss Frequence is wrong;',
                'imu Frequence is wrong;'
            ],
            2: [
                'egopose dismatch with reloc in past 9 frames;',
                'lack longitude correction in past 2km;',
                'num of hdmap lanes error;',
                'reloc 5s no message;',
                'reloc on map failed for long distance;',
                'hdmap lane width error;'
            ]
        }
        for i in range(len(reserved_data)):
            output_log = ''
            if reserved_data[i] != 0:
                try:
                    # 将reserved_data[i]转为len(fail_safe_log[i]位二进制，以便对应状态log
                    if len(bin(reserved_data[i])[2:]) <= len(status_log[i]):
                        binary = bin(reserved_data[i])[2:].zfill(len(status_log[i]))
                        output_log = ' '.join(status_log[i][index] for index, num in enumerate(binary) if num == str(1))
                except Exception as e:
                    traceback.print_exc()
                    print(f"error：{e}")
            signal_log[f'reserved_data[{i}]'] = json.dumps({
                bin(reserved_data[i]): output_log
            })
        return signal_log

    # 获取障碍物类别
    @staticmethod
    def _get_object_type_str(type_info):
        if type_info.type.value == 1:  # vehicle
            name_list = ["Unknown vehicle", "Car", "Truck", "Bus"]  # 细分枚举，对应index数值
            if type_info.vehicle_type.value < len(name_list):
                return "vehicle", name_list[type_info.vehicle_type.value]
            else:
                return "vehicle", "Undefined"
        elif type_info.type.value == 2:  # vru
            name_list = ["Unknown VRU", "Pedestrian", "Bicyclist", "Tricyclist", "Trolley", "Animal"]  # 细分枚举，对应index数值
            if type_info.vru_type.value < len(name_list):
                return "vru", name_list[type_info.vru_type.value]
            else:
                return "vru", "Undefined"
        elif type_info.type.value == 3:  # traffic_barrier
            name_list = ["Unknown traffic barrier", "Cone", "Warining triangle", "Bollard sleeve",
                         "Lock of parking slot", "Aframe sign", "Anticrash bucket", "Dustbin(Garbage Can)",
                         "Stone barrier", "The water horse", "The parking stopper",
                         "Unmarked type traffic barrier", "The construction sign"]  # 细分枚举，对应index数值
            if type_info.traffic_barrier_type.value < len(name_list):
                return "traffic_barrier", name_list[type_info.traffic_barrier_type.value]
            else:
                return "traffic_barrier", "Undefined"
        return "Unknown", "Unknown"

    # 同get_object_type_str函数， 区别在于取值字段type_info.type
    @staticmethod
    def _get_object_type_str_adas(type_info):
        if type_info.type == 1:
            name_list = ["Unknown vehicle", "Car", "Truck", "Bus"]
            if type_info.vehicle_type < len(name_list):
                return "vehicle", name_list[type_info.vehicle_type]
            else:
                return "vehicle", "Undefined"
        elif type_info.type == 2:
            name_list = ["Unknown VRU", "Pedestrian", "Bicyclist", "Tricyclist", "Trolley", "Animal"]
            if type_info.vru_type < len(name_list):
                return "vru", name_list[type_info.vru_type]
            else:
                return "vru", "Undefined"
        elif type_info.type == 3:
            name_list = ["Unknown traffic barrier", "Cone", "Warining triangle", "Bollard sleeve",
                         "Lock of parking slot", "Aframe sign", "Anticrash bucket", "Dustbin(Garbage Can)",
                         "Stone barrier", "The water horse", "The parking stopper",
                         "Unmarked type traffic barrier", "The construction sign"]
            if type_info.traffic_barrier_type < len(name_list):
                return "traffic_barrier", name_list[type_info.traffic_barrier_type]
            else:
                return "traffic_barrier", "Undefined"
        return "Unknown", "Unknown"

    # enu坐标转自车坐标
    @staticmethod
    def _transfer2relative_offset(x, y, pose_x, pose_y, pose_yaw):
        start = {
            'x': x - pose_x,
            'y': y - pose_y
        }
        return {
            'x': start['x'] * math.cos(-pose_yaw) - start['y'] * math.sin(-pose_yaw),
            'y': start['x'] * math.sin(-pose_yaw) + start['y'] * math.cos(-pose_yaw)
        }

    # 自车坐标转enu坐标
    @staticmethod
    def _relative_offset2transfer(relative_car_x, relative_car_y, pose_x, pose_y, pose_yaw):
        return {
            'x': pose_x + relative_car_y * math.sin(-pose_yaw) + relative_car_x * math.cos(-pose_yaw),
            'y': pose_y + relative_car_y * math.cos(-pose_yaw) - relative_car_x * math.sin(-pose_yaw)
        }

    # 批量enu坐标转自车坐标，返回一个数组
    def _batch_transfer2relative_offset(self, points):
        result = []
        for p in points:
            r = self._transfer2relative_offset(p.x, p.y, self._pose['x'], self._pose['y'], self._pose['yaw_new'])
            result.extend([r['x'], r['y'], 0])
        return result

    # 批量enu坐标转自车坐标，返回多个数组
    def _batch_transfer2relative_offset2(self, points):
        result = []
        for p in points:
            r = self._transfer2relative_offset(p.x, p.y, self._pose['x'], self._pose['y'], self._pose['yaw_new'])
            result.append([r['x'], r['y'], 0])
        return result

    # 计算自车坐标系下的polygon的顶点坐标
    def _calculate_polygon_shape(self, center_absolute, deviation_points, deviation_yaw):
        center_relative = self._transfer2relative_offset(center_absolute['x'], center_absolute['y'], self._pose['x'],
                                                         self._pose['y'], self._pose['yaw_new'])
        result = self._rotate(deviation_points[0], deviation_points[1], center_relative['x'], center_relative['y'],
                              -deviation_yaw)
        return [result['x'], result['y'], 0]

    # 绕中心点旋转yaw角坐标计算
    def _rotate(self, x, y, center_x, center_y, yaw):
        return {
            'x': (x - center_x) * math.cos(-yaw) - (y - center_y) * math.sin(-yaw) + center_x,
            'y': (x - center_x) * math.sin(-yaw) + (y - center_y) * math.cos(-yaw) + center_y
        }

    # 计算自车坐标系下的bbox的顶点坐标
    def _calculate_shape_vertex(self, length, width, center, headingYaw, pose):
        # len_cut代表倒角剪切的直角边长度
        len_cut = width / 7
        # 倒角后六个顶点的enu坐标
        left_up1 = {
            'x': center.x + length / 2,
            'y': center.y + width / 2 - len_cut
        }
        left_up2 = {
            'x': center.x + length / 2 - len_cut,
            'y': center.y + width / 2
        }
        left_down = {
            'x': center.x - length / 2,
            'y': center.y + width / 2
        }
        right_up1 = {
            'x': center.x + length / 2,
            'y': center.y - width / 2 + len_cut
        }
        right_up2 = {
            'x': center.x + length / 2 - len_cut,
            'y': center.y - width / 2
        }
        right_down = {
            'x': center.x - length / 2,
            'y': center.y - width / 2
        }
        result = []
        result.extend(self._transfer2relative_offset_with_yaw(right_up1, pose, center, headingYaw))
        result.extend(self._transfer2relative_offset_with_yaw(right_up2, pose, center, headingYaw))
        result.extend(self._transfer2relative_offset_with_yaw(right_down, pose, center, headingYaw))
        result.extend(self._transfer2relative_offset_with_yaw(left_down, pose, center, headingYaw))
        result.extend(self._transfer2relative_offset_with_yaw(left_up2, pose, center, headingYaw))
        result.extend(self._transfer2relative_offset_with_yaw(left_up1, pose, center, headingYaw))
        return result

    # 计算自车坐标系下倒角后的bbox的顶点坐标
    def _transfer2relative_offset_with_yaw(self, position_absolute, pose, center_absolute, yaw):
        position_relative = self._transfer2relative_offset(position_absolute['x'], position_absolute['y'], pose['x'],
                                                           pose['y'], pose['yaw_new'])
        center_relative = self._transfer2relative_offset(center_absolute.x, center_absolute.y, pose['x'], pose['y'],
                                                         pose['yaw_new'])
        result = self._rotate(position_relative['x'], position_relative['y'], center_relative['x'],
                              center_relative['y'], -yaw)
        return [result['x'], result['y'], 0]

    # 参考calculate_shape_vertex函数，区别在于数据类型不同，z坐标支持传参调整
    def _calculate_shape_vertex_dict(self, length, width, center, headingYaw, pose, z=0):
        # len_cut代表倒角剪切的直角边长度
        len_cut = width / 7
        left_up1 = {
            'x': center['x'] + length / 2,
            'y': center['y'] + width / 2 - len_cut
        }
        left_up2 = {
            'x': center['x'] + length / 2 - len_cut,
            'y': center['y'] + width / 2
        }
        left_down = {
            'x': center['x'] - length / 2,
            'y': center['y'] + width / 2
        }
        right_up1 = {
            'x': center['x'] + length / 2,
            'y': center['y'] - width / 2 + len_cut
        }
        right_up2 = {
            'x': center['x'] + length / 2 - len_cut,
            'y': center['y'] - width / 2
        }
        right_down = {
            'x': center['x'] - length / 2,
            'y': center['y'] - width / 2
        }
        result = []
        result.append(self._transfer2relative_offset_with_yaw_dict(right_up1, pose, center, headingYaw, z))
        result.append(self._transfer2relative_offset_with_yaw_dict(right_up2, pose, center, headingYaw, z))
        result.append(self._transfer2relative_offset_with_yaw_dict(right_down, pose, center, headingYaw, z))
        result.append(self._transfer2relative_offset_with_yaw_dict(left_down, pose, center, headingYaw, z))
        result.append(self._transfer2relative_offset_with_yaw_dict(left_up2, pose, center, headingYaw, z))
        result.append(self._transfer2relative_offset_with_yaw_dict(left_up1, pose, center, headingYaw, z))
        return result

    # 参考transfer2relative_offset_with_yaw函数，区别在于数据类型不同
    def _transfer2relative_offset_with_yaw_dict(self, position_absolute, pose, center_absolute, yaw, z):
        position_relative = self._transfer2relative_offset(position_absolute['x'], position_absolute['y'], pose['x'],
                                                           pose['y'], pose['yaw_new'])
        center_relative = self._transfer2relative_offset(center_absolute['x'], center_absolute['y'], pose['x'],
                                                         pose['y'], pose['yaw_new'])
        result = self._rotate(position_relative['x'], position_relative['y'], center_relative['x'],
                              center_relative['y'], -yaw)
        return [result['x'], result['y'], z]

    # 已经有障碍物中心点相对自车坐标了，计算得出bbox四个顶点相对自车坐标
    def _calculate_relative_shape_vertex(self, width, len, center_relative, yaw):
        result = []
        right_up = self._rotate(center_relative['x'] + width / 2, center_relative['y'] + len / 2, center_relative['x'],
                                center_relative['y'], -yaw)
        result.extend([right_up['x'], right_up['y'], 0])
        right_down = self._rotate(center_relative['x'] + width / 2, center_relative['y'] - len / 2,
                                  center_relative['x'], center_relative['y'], -yaw)
        result.extend([right_down['x'], right_down['y'], 0])
        left_down = self._rotate(center_relative['x'] - width / 2, center_relative['y'] - len / 2, center_relative['x'],
                                 center_relative['y'], -yaw)
        result.extend([left_down['x'], left_down['y'], 0])
        left_up = self._rotate(center_relative['x'] - width / 2, center_relative['y'] + len / 2, center_relative['x'],
                               center_relative['y'], -yaw)
        result.extend([left_up['x'], left_up['y'], 0])
        return result

    # 检查坐标点数值是否异常超大
    def _check_point_valid(self, x, y):
        if -100000 <= x <= 10000000 and -1000000 <= y <= 1000000:
            return True
        return False

    # 构建自车定位相关信息
    def _construct_pose(self, timestamp):
        if self._live is True:
            lon = self._ego_pose_msg.position.position_global.longitude
            lat = self._ego_pose_msg.position.position_global.latitude
        else:
            if self._ego_pose_msg.status.status_info.common >= 3:
                lon = self._ego_pose_msg.position.position_global.longitude if not math.isnan(
                    self._ego_pose_msg.position.position_global.longitude) else 0
                lat = self._ego_pose_msg.position.position_global.latitude if not math.isnan(
                    self._ego_pose_msg.position.position_global.latitude) else 0
            else:  # common小于3，经纬度不准，用enu转经纬度使用
                position = self._ego_pose_msg.position.position_local
                lon_lat = self._BootCoordinate.enu_to_llh(position.x, position.y, position.z)
                lon = lon_lat[0]
                lat = lon_lat[1]

        return {
            "/vehicle_pose": {
                "timestamp": timestamp,
                "map_origin": {
                    "longitude": lon,
                    "latitude": lat,
                    "altitude": 0
                },
                "orientation": [
                    self._pose["roll"],
                    self._pose["pitch"],
                    self._pose["yaw"]
                ],
                "pose": {
                    'x': self._pose['x'],
                    'y': self._pose['y'],
                    'z': self._pose['z'],
                    'yaw': self._pose['yaw'],
                    'yaw_new': self._pose['yaw_new']
                }
            }
        }

    # 构建仿真定位信息
    def _construct_msim_pose(self, update, timestamp, msg, flag):
        if msg is not None:
            info = {}
            try:
                info = message_converter.convert_ros_message_to_dictionary(msg)
            except Exception as e:
                print(f"{flag} error：{e}")
            if msg.reserved.reserved_data:
                signal_log = self._get_signal_log(msg.reserved.reserved_data)
                info.update(signal_log)
            if msg.status.status_info.common >= 3:
                lon = msg.position.position_global.longitude
                lat = msg.position.position_global.latitude
            else:  # common小于3，经纬度不准，用enu转经纬度使用
                position = msg.position.position_local
                lon_lat = self._BootCoordinate.enu_to_llh(position.x, position.y, position.z)
                lon = lon_lat[0]
                lat = lon_lat[1]
            rotation = utils.quaternionToEuler(msg.orientation.quaternion_global)
            if (msg.status.status_info.common == 3 and abs(
                    rotation['roll']) > 0.1) or msg.status.status_info.common <= 2:
                rotation = utils.quaternionToEuler(msg.orientation.quaternion_local)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    f'/info/vehicle/{flag}_log'
                ],
                "values": {
                    "strings": [json.dumps(info)]
                }
            })
            update['poses'][f'/vehicle_{flag}'] = {
                "timestamp": timestamp,
                "map_origin": {
                    "longitude": lon,
                    "latitude": lat,
                    "altitude": 0
                },
                "orientation": [
                    rotation['roll'],
                    rotation['pitch'],
                    rotation['yaw']
                ]
            }

    # 构建自车速度信息
    def _construct_acc_vel(self, timestamp):
        vx = self._ego_pose_msg.velocity.velocity_local.vx
        vy = self._ego_pose_msg.velocity.velocity_local.vy
        vz = self._ego_pose_msg.velocity.velocity_local.vz
        # 加速度单位由g转换为m/s²
        return {
            "timestamp": timestamp,
            "streams": [
                "/vehicle/velocity",
                "/vehicle/acceleration-y",
                "/vehicle/acceleration-x"
            ],
            "values": {
                "doubles": [
                    math.sqrt(vx * vx + vy * vy + vz * vz),
                    self._ego_pose_msg.acceleration.acceleration_local.ay * 9.8,
                    self._ego_pose_msg.acceleration.acceleration_local.ax * 9.8
                ]
            }
        }

    # 构建自车未来两秒轨迹坐标
    def _construct_pose_point(self, topic, bag, transform=False, duration=2):
        if self._live:
            point = [{
                'center': [0, 0, 0.5]
            }]
        else:
            point = []
            if topic in self._topic_timestamp.keys():
                current_rostime = rospy.Time(0, int(self._topic_timestamp[topic]['ros_ts']))
                # 判断是否需要进行坐标转换
                if transform:
                    for topic, msg, t in bag.read_messages(topics=topic, start_time=rospy.Time.from_sec(
                            max(0, current_rostime.to_sec() - duration)), end_time=current_rostime):
                        lat_transform, lon_transform = self._WgsToGcj.wgs2gcj(
                            math.degrees(msg.info.gnss_data_basic.lat), math.degrees(msg.info.gnss_data_basic.lon))
                        point.append({
                            "center": [lon_transform, lat_transform, 0.5]
                        })
                else:
                    for topic, msg, t in bag.read_messages(topics=topic, start_time=rospy.Time.from_sec(
                            max(0, current_rostime.to_sec() - duration)), end_time=current_rostime):
                        point.append({
                            "center": [msg.position.position_global.longitude, msg.position.position_global.latitude,
                                       0.5]
                        })
        return {
            "circles": point
        }

    # 构建控制mpc轨迹
    def _construct_mpc_traj(self, update, msg):
        if self._pose is not None and msg is not None:
            mpc_traj = []
            pre_polyline_vertice = None
            for i in range(0, len(msg.mpc_trajectory.path_points)):
                p = msg.mpc_trajectory.path_points[i]
                r = self._transfer2relative_offset(p.position_enu.x, p.position_enu.y, self._pose['x'], self._pose['y'],
                                                   self._pose['yaw_new'])
                if (pre_polyline_vertice is not None \
                        and round(math.hypot(pre_polyline_vertice['x'] - r['x'], pre_polyline_vertice['y'] - r['y']),
                                  self._ROUND_NUMBER) <= self._POINT_SPACE_THRESHOLD):
                    continue
                mpc_traj.extend([r['x'], r['y'], 0.2])
                pre_polyline_vertice = {
                    'x': r['x'],
                    'y': r['y']
                }
            update['primitives']['/controller/mpc_traj'] = {
                "polylines": [{
                    "vertices": mpc_traj
                }]
            }

    # 构建时空穿梭功能所需坐标信息
    def _construct_time_traversing(self, update, timestamp):
        if self._pose is not None and self._live is not True:
            space_time_info = {"yaw": [], "points": []}
            quaternion_global = self._ego_pose_msg.orientation.quaternion_global
            # 兼容属性值为nan的异常情况
            for attr in ['x', 'y', 'z', 'w']:
                if math.isnan(getattr(quaternion_global, attr)):
                    setattr(quaternion_global, attr, 0)
            quaternion_local = self._ego_pose_msg.orientation.quaternion_local
            diff_rotation = utils.quaternionToEuler(self._ego_pose_msg.transform.transform_llh_to_boot.transform_q)
            # 定位状态小于等于3时transform_llh_to_boot.transform_q不对，需要重新计算transform_q
            if self._ego_pose_msg.status.status_info.common <= 3:
                if utils.get_value_from_quaternion(quaternion_global) != 0 and utils.get_value_from_quaternion(
                        quaternion_local) != 0:
                    # 重新计算下transform_q
                    g_q = np.asarray(
                        [quaternion_global.x, quaternion_global.y, quaternion_global.z, quaternion_global.w])
                    l_q = np.asarray([quaternion_local.x, quaternion_local.y, quaternion_local.z, quaternion_local.w])
                    transform_q = self._CalculateTransformQ.get_transform_q(g_q, l_q)
                    diff_rotation['yaw'] = self._CalculateTransformQ.get_yaw(transform_q[0], transform_q[1],
                                                                             transform_q[2], transform_q[3])
            # 获取ego的信息
            if self._plan_msg is not None:
                for j in range(0, len(self._plan_msg.trajectory.velocity.vel_points)):
                    if self._plan_msg.trajectory.velocity.vel_points[j].distance >= 0:  # 记录自车前面第一个规划点的索引
                        break
                for k in range(0, len(self._plan_msg.trajectory.path)):
                    if len(self._plan_point_indexes) == 0:
                        break
                    if k > self._plan_point_indexes[len(self._plan_point_indexes) - 1]:  # 超出十个规划点索引跳出循环
                        break
                    if (k >= j) and ((k - j) % (
                            self._PREDICTION_POINTS_TIME_INTERVAL / self._PLAN_POINTS_TIME_INTERVAL) == 0):  # 轨迹点在自车前方且隔0.025*8=0.2s取一个
                        p = self._plan_msg.trajectory.path[k]
                        p_start = self._plan_msg.trajectory.path[j]
                        r = self._transfer2relative_offset(p.position_enu.x, p.position_enu.y, p_start.position_enu.x,
                                                           p_start.position_enu.y,
                                                           self._pose['yaw_new'])
                        space_time_info["yaw"].append(
                            self._plan_msg.trajectory.path[k].heading_yaw - diff_rotation['yaw'])
                        space_time_info["points"].append({'x': r['x'], 'y': r['y']})
                self._ego_space_time_info = space_time_info

            # 计算obs的bbox和polygon
            if self._prediction_common_msg is not None and self._live is not True and self._perception_msg is not None:
                for index in range(len(self._obs_space_time_info)):
                    if self._obs_space_time_info[index] == {}:
                        continue
                    for tracklet in self._prediction_common_msg.object_prediction_data:
                        vertices_bbox = []
                        vertices_polygon = []
                        if f"{tracklet.object_id}" not in self._obs_space_time_info[index]:
                            continue
                        for item in self._perception_msg.perception_fusion_objects_data:
                            if tracklet.object_id != item.track_id:
                                continue
                            # look ahead 添加 bbox
                            self._obs_space_time_info[index][f"{tracklet.object_id}"]["height"] = item.shape.height
                            for i in range(0, len(self._obs_space_time_info[index][f"{tracklet.object_id}"]["points"])):
                                vertices = self._calculate_shape_vertex_dict(
                                    item.shape.length,
                                    item.shape.width,
                                    self._obs_space_time_info[index][f"{tracklet.object_id}"]["points"][i],
                                    self._obs_space_time_info[index][f"{tracklet.object_id}"]["heading_yaw"][i],
                                    self._pose)
                                vertices_bbox.append(vertices)
                            # look ahead 添加 polygon
                            if len(item.polygon_bottom.points) > 0:
                                vertices_polygon.append(
                                    self._batch_transfer2relative_offset2(item.polygon_bottom.points))
                                deviation_points = copy.deepcopy(item.polygon_bottom.points)
                                for j in range(1, len(
                                        self._obs_space_time_info[index][f"{tracklet.object_id}"]["points"])):
                                    vertices = []
                                    for i in range(len(item.polygon_bottom.points)):
                                        points = self._obs_space_time_info[index][f"{tracklet.object_id}"]["points"]
                                        deviation_points[i].x += points[j]['x'] - points[j - 1]['x']
                                        deviation_points[i].y += points[j]['y'] - points[j - 1]['y']
                                        deviation_yaw = \
                                        self._obs_space_time_info[index][f"{tracklet.object_id}"]["heading_yaw"][j] \
                                        - self._obs_space_time_info[index][f"{tracklet.object_id}"]["heading_yaw"][0]
                                        result = self._calculate_polygon_shape(
                                            self._obs_space_time_info[index][f"{tracklet.object_id}"]["points"][j],
                                            self._batch_transfer2relative_offset2(deviation_points)[i],
                                            deviation_yaw)
                                        vertices.append(result)
                                    vertices_polygon.append(vertices)
                            self._obs_space_time_info[index][f"polygon_{item.track_id}"] = {}
                            self._obs_space_time_info[index][f"polygon_{item.track_id}"]["height"] = item.shape.height
                            self._obs_space_time_info[index][f"polygon_{item.track_id}"]["vertices"] = vertices_polygon
                        # vertices_polygon.pop(0)
                        self._obs_space_time_info[index][f"{tracklet.object_id}"]["vertices"] = vertices_bbox
                        self._obs_space_time_info[index][f"{tracklet.object_id}"].pop("points")
                        self._obs_space_time_info[index][f"{tracklet.object_id}"].pop("heading_yaw")
            if len(self._ego_space_time_info) != 0:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/look_ahead/ego_space_time"
                    ],
                    "values": {
                        "strings": [self._ego_space_time_info]
                    }
                })
            if len(self._obs_space_time_info) != 0:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/look_ahead/obs_space_time_trajectory1"
                    ],
                    "values": {
                        "strings": [self._obs_space_time_info[0]]
                    }
                })
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/look_ahead/obs_space_time_trajectory2"
                    ],
                    "values": {
                        "strings": [self._obs_space_time_info[1]]
                    }
                })
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/look_ahead/obs_space_time_trajectory3"
                    ],
                    "values": {
                        "strings": [self._obs_space_time_info[2]]
                    }
                })

    # 构建点云数据
    @staticmethod
    def _construct_pointcloud_points(update, msg, name):
        points = []
        if msg is not None:
            for point in msg:
                if abs(point[0]) > 0.01 and abs(point[1]) > 0.01:
                    if random.randint(0, 10) == 5:
                        points.append([float(point[0]), float(point[1]), float(point[2])])
        point_cloud = {
            "points": [
                {
                    "points": points,
                    "base": {
                        "object_id": "1"
                    }
                }
            ]
        }
        update['primitives'][name] = point_cloud

    # 构建gnss定位信息
    def _construct_gnss(self, update, timestamp, msg, bag, flag):
        point, info = {"circles": []}, ''
        if msg is not None:
            info = {}
            topic_name = f'/sensor/gnss_{flag}' if flag in ['rtk', 'spp'] else f'/lad/sensor/gnss_{flag}'
            point = self._construct_pose_point(topic_name, bag, transform=True)
            for key in ['lat', 'lon', 'alt', 'vel_e', 'vel_n', 'vel_u', 'azi_track',
                        'speed', 'status', 'msg_type', 'sat_num', 'hdop', 'rtk_age',
                        'sec_in_gps_week', 'gps_week', 'utc_time']:
                if hasattr(msg.info.gnss_data_basic, key):
                    info.update({key: getattr(msg.info.gnss_data_basic, key)})
            for key in ['sv_num', 'sv_elv', 'sv_az', 'sv_cno', 'std_pe',
                        'std_pn', 'std_pu', 'std_ve', 'std_vn', 'std_vu']:
                if hasattr(msg.info.gnss_data_extend, key):
                    info.update({key: getattr(msg.info.gnss_data_extend, key)})
            info = json.dumps(info)
        update['primitives'][f'/vehicle/gnss_{flag}_point'] = point
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                f"/info/gnss/{flag}"
            ],
            "values": {
                "strings": [info]
            }
        })

    # 构建navi定位信息
    def _construct_navi(self, update, timestamp, msg, topic_name, bag, flag):
        point, info = [], ''
        if msg is not None:
            num = 0
            current_rostime = rospy.Time(0, int(self._topic_timestamp[topic_name]['ros_ts']))
            for topic, msg, t in bag.read_messages(topics=topic_name,
                                                   start_time=rospy.Time.from_sec(max(0, current_rostime.to_sec() - 2)),
                                                   end_time=current_rostime):
                num += 1
                # 未来2s轨迹点隔一个取一个
                if num % 2 == 1 or t == current_rostime:
                    lat_transform, lon_transform = self._WgsToGcj.wgs2gcj(msg.position.position_global.latitude,
                                                                          msg.position.position_global.longitude)
                    point.append({
                        "center": [lon_transform, lat_transform, 0.5]
                    })
            try:
                info = json.dumps({
                    'angvelocity_local_vx': msg.angular_velocity.angvelocity_local.vx,
                    'angvelocity_local_vy': msg.angular_velocity.angvelocity_local.vy,
                    'angvelocity_local_vz': msg.angular_velocity.angvelocity_local.vz,
                    'euler_global_roll': msg.orientation.euler_global.roll,
                    'euler_global_pitch': msg.orientation.euler_global.pitch,
                    'euler_global_yaw': msg.orientation.euler_global.yaw,
                    'acceleration_local_ax': msg.acceleration.acceleration_local.ax * 9.8,
                    'acceleration_local_ay': msg.acceleration.acceleration_local.ay * 9.8,
                    'acceleration_local_az': msg.acceleration.acceleration_local.az * 9.8,
                    'position_global': json.dumps({
                        'latitude': msg.position.position_global.latitude,
                        'longitude': msg.position.position_global.longitude,
                        'altitude': msg.position.position_global.altitude
                    }),
                    'velocity_global': json.dumps({
                        've': msg.velocity.velocity_global.ve,
                        'vn': msg.velocity.velocity_global.vn,
                        'vu': msg.velocity.velocity_global.vu
                    }),
                    'quaternion_global': json.dumps({
                        'w': msg.orientation.quaternion_global.w,
                        'x': msg.orientation.quaternion_global.x,
                        'y': msg.orientation.quaternion_global.y,
                        'z': msg.orientation.quaternion_global.z
                    })
                })
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
                point, info = [], ''
        update['primitives'][f'/vehicle/{flag}_point'] = {
            'circles': point
        }
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                f"/info/{flag}"
            ],
            "values": {
                "strings": [info]
            }
        })

    # 构建imu定位信息
    @staticmethod
    def _construct_imu(update, timestamp, msg, flag):
        info = ''
        if msg is not None:
            try:
                info = json.dumps({
                    'accx': msg.info.imu_data_basic.accx * 9.8,
                    'accy': msg.info.imu_data_basic.accy * 9.8,
                    'accz': msg.info.imu_data_basic.accz * 9.8,
                    'gyrox': msg.info.imu_data_basic.gyrox,
                    'gyroy': msg.info.imu_data_basic.gyroy,
                    'gyroz': msg.info.imu_data_basic.gyroz
                })
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
                info = ''
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                f"/info/{flag}"
            ],
            "values": {
                "strings": [info]
            }
        })

    # 构建error定位信息
    @staticmethod
    def _construct_error_info(update, timestamp, msg, flag):
        info = ''
        if msg is not None:
            try:
                info = json.dumps({
                    'dx': msg.info.imu_data_basic.accx,
                    'dy': msg.info.imu_data_basic.accy,
                    'dyaw': msg.info.imu_data_basic.accz,
                })
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                f"/info/{flag}"
            ],
            "values": {
                "strings": [info]
            }
        })

    # 构建localization相关定位信息
    def _construct_localization(self, update, timestamp, msg, streams, topic, bag):
        point = {"circles": []}
        if msg is not None:
            point = self._construct_pose_point(topic, bag)
            self._construct_complete_info(update, timestamp, msg, f'/info{streams}')
        update['primitives'][streams] = point

    # 构建radar坐标点
    @staticmethod
    def construct_radar_point(update, topic, msg):
        if msg is not None:
            radar_topic = {
                '/perception/radar/result_front': 10000,
                '/perception/radar/result_lc': 20000,
                '/perception/radar/result_lr': 30000,
                '/perception/radar/result_rc': 40000,
                '/perception/radar/result_rr': 50000
            }
            circles = []
            texts = []
            types = ["type", "general_object_type", "vehicle_type", "vehicle_sub_type", "vru_type", "vru_sub_type",
                     "traffic_barrier_type", "traffic_light_type"]
            for object in msg.radar_perception_objects.bosch_radar_perception_object_data:
                x = object.relative_position.x
                y = object.relative_position.y
                style = {}
                if object.obstacle_prob > 0.5:
                    style['fill_color'] = '#ff4500'
                text_json = {
                    "object_id": object.object_id + radar_topic[topic],
                    "id": object.object_id,
                    "style": style,
                    "x": x,
                    "y": y,
                    "vx": object.relative_velocity.x,
                    "vy": object.relative_velocity.y,
                    "obstacle_prob": object.obstacle_prob,
                    "exist_prob": object.exist_prob,
                }
                for item in object.type_info.type_properties:
                    key = types[item.value]
                    text_json[key] = getattr(object.type_info, key).value
                circles.append({
                    "center": [
                        x,
                        y,
                        0
                    ],
                    "base": text_json
                })
                texts.append({
                    "position": [
                        x,
                        y,
                        4
                    ],
                    "text": f"{object.object_id}"
                })
            tmp = topic.replace("/perception", " ").strip(" ")
            update['primitives'][f'{tmp}/points'] = {
                'circles': circles
            }
            update['primitives'][f'{tmp}/label'] = {
                "texts": texts
            }

    # 构建np_planning相关信息
    def _construct_np_planning_info(self, update, timestamp, msg):
        if msg is not None:
            try:
                data = self._np_planning_info_msg.frame_id.replace("\\", "")
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
                data = '{}'
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/np_planning"
                ],
                "values": {
                    "strings": [data]
                }
            })

    # 构建车道线相关信息
    def _construct_lane_line(self, update, timestamp, msg, streams, streams2=False, streams3=False):
        if self._pose is not None and msg is not None:
            dash_lane = []
            solid_lane = []
            center_line = []
            stop_line = []
            points = []
            if hasattr(msg, 'lane_perception'):
                for lane in msg.lane_perception.lanes:
                    lane_line = []
                    center_line_point = []
                    stop_line_point = []
                    if len(lane.points_3d_x) != len(lane.points_3d_y):
                        break
                    if lane.index != 0:  # index非0为车道线
                        if msg.header.frame_id == 'enu':  # 判断坐标系类别，enu、car
                            for i in range(0, len(lane.points_3d_x)):
                                r = self._transfer2relative_offset(lane.points_3d_x[i], lane.points_3d_y[i],
                                                                   self._pose['x'],
                                                                   self._pose['y'], self._pose['yaw_new'])
                                if math.isinf(r['x']) or math.isinf(r['y']):
                                    continue
                                lane_line.extend([r['x'], r['y'], 0])
                        else:
                            for i in range(0, len(lane.points_3d_x)):
                                if lane.points_3d_x[i] == 0:
                                    continue
                                lane_line.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                                points.append({
                                    "center": [lane.points_3d_x[i], lane.points_3d_y[i], 0.5]
                                })
                        if (hasattr(lane.lane_type, 'value') and lane.lane_type.value == 1) or lane.lane_type == 1:
                            dash_lane.append(lane_line)
                        else:
                            solid_lane.append(lane_line)
                    else:
                        if lane.is_centerline is True:  # 判断是否为道路中间线
                            for i in range(0, len(lane.points_3d_x)):
                                center_line_point.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                            center_line.append(center_line_point)
                        elif hasattr(lane, 'is_horizontal_line') and lane.is_horizontal_line is True:
                            for i in range(0, len(lane.points_3d_x)):
                                stop_line_point.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                            stop_line.append(stop_line_point)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    streams
                ],
                "values": {
                    "doubles": [[dash_lane, solid_lane]]
                }
            })
            update['primitives'][f'{streams}/points'] = {
                'circles': points
            }
            if streams2:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        streams2
                    ],
                    "values": {
                        "doubles": [[center_line]]
                    }
                })
            if streams3:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        streams3
                    ],
                    "values": {
                        "doubles": [[stop_line]]
                    }
                })

    # 构建origin_lane相关信息
    @staticmethod
    def _construct_origin_lane_line(update, timestamp, msg):
        if msg is not None and len(msg.road_edge_perception.reserved_infos) > 0:
            dash_lane = []
            solid_lane = []
            road_edge = []
            center_lane = []
            for lane_str in msg.road_edge_perception.reserved_infos:
                lane_dict = json.loads(lane_str)
                if 'lane' in lane_dict.keys():
                    lane_data = []
                    for i in range(0, len(lane_dict['lane']['points_3d_x'])):
                        lane_data.extend([lane_dict['lane']['points_3d_x'][i], lane_dict['lane']['points_3d_y'][i], 0])
                    if int(lane_dict['lane']['is_centerline']) == 1:
                        center_lane.append(lane_data)
                    elif int(lane_dict['lane']['lane_type']) == 1:
                        dash_lane.append(lane_data)
                    else:
                        solid_lane.append(lane_data)
                elif 'road_edge' in lane_dict.keys():
                    road_edge_data = []
                    for i in range(0, len(lane_dict['road_edge']['points_3d_x'])):
                        road_edge_data.extend(
                            [lane_dict['road_edge']['points_3d_x'][i], lane_dict['road_edge']['points_3d_y'][i], 0])
                    road_edge.append(road_edge_data)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    '/vehicle/origin_lane_line'
                ],
                "values": {
                    "doubles": [[dash_lane, solid_lane, center_lane, road_edge]]
                }
            })

    # 构建road_edge相关信息
    def _construct_road_edge(self, update, timestamp, msg, streams, flag):
        if self._pose is not None and msg is not None:
            road_edge = []
            points = []
            road_edge_classify = {'continuous_RB': [], 'discontinuous_RB': [], 'obstacle_RB': [], 'height_limit_RB': []}
            if hasattr(msg, 'road_edge_perception'):
                for lane in msg.road_edge_perception.road_edges:
                    road_edge_point = []
                    if len(lane.points_3d_x) != len(lane.points_3d_y):
                        break
                    if lane.index != 0 or flag:  # 传flag用于标识msg，有些msg不用判断lane.index数值
                        if msg.header.frame_id == 'enu':
                            for i in range(0, len(lane.points_3d_x)):
                                r = self._transfer2relative_offset(lane.points_3d_x[i], lane.points_3d_y[i],
                                                                   self._pose['x'],
                                                                   self._pose['y'], self._pose['yaw_new'])
                                if math.isinf(r['x']) or math.isinf(r['y']):
                                    continue
                                road_edge_point.extend([r['x'], r['y'], 0])
                        else:
                            for i in range(0, len(lane.points_3d_x)):
                                if lane.points_3d_x[i] == 0:
                                    continue
                                road_edge_point.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                                points.append({
                                    "center": [lane.points_3d_x[i], lane.points_3d_y[i], 0.5]
                                })
                        road_edge.append(road_edge_point)
                        if streams == '/vehicle/lidar_road_edge' and hasattr(lane, 'lidar_roadedge_type'):
                            if lane.lidar_roadedge_type.value == 0:  # 连续RB
                                road_edge_classify['continuous_RB'].append(road_edge_point)
                            elif lane.lidar_roadedge_type.value == 1:  # 不连续RB
                                road_edge_classify['discontinuous_RB'].append(road_edge_point)
                            elif lane.lidar_roadedge_type.value == 2:  # 障碍物RB
                                road_edge_classify['obstacle_RB'].append(road_edge_point)
                            elif lane.lidar_roadedge_type.value == 3:  # 限高RB
                                road_edge_classify['height_limit_RB'].append(road_edge_point)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    streams
                ],
                "values": {
                    "doubles": [[road_edge]]
                }
            })
            update['primitives'][f'{streams}/points'] = {
                'circles': points
            }
            if streams == '/vehicle/lidar_road_edge':
                for key, value in road_edge_classify.items():
                    update['time_series'].append({
                        "timestamp": timestamp,
                        "streams": [
                            f'/vehicle/lidar_{key}'
                        ],
                        "values": {
                            "doubles": [[value]]
                        }
                    })

    # 构建roadline相关信息
    @staticmethod
    def _construct_roadline(update, timestamp, msg, streams):
        if msg is not None:
            road_edge = []
            center_line = []
            dash_lane = []
            solid_lane = []
            if len(msg.lane_perception.lanes) != 0:
                for lane in msg.lane_perception.lanes:
                    lane_points = []
                    if len(lane.points_3d_x) != len(lane.points_3d_y):
                        break
                    if lane.index == 0 and lane.is_centerline is False:
                        continue
                    if lane.index != 0:
                        for i in range(0, len(lane.points_3d_x)):
                            lane_points.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                        if lane.lane_type.value == 1:
                            dash_lane.append(lane_points)
                        else:
                            solid_lane.append(lane_points)
                    else:
                        for i in range(0, len(lane.points_3d_x)):
                            lane_points.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                        center_line.append(lane_points)
            if len(msg.road_edge_perception.road_edges) != 0:
                for lane in msg.road_edge_perception.road_edges:
                    road_edge_points = []
                    if len(lane.points_3d_x) != len(lane.points_3d_y):
                        break
                    if lane.index == 0:
                        continue
                    for i in range(0, len(lane.points_3d_x)):
                        road_edge_points.extend([lane.points_3d_x[i], lane.points_3d_y[i], 0])
                    road_edge.append(road_edge_points)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    streams
                ],
                "values": {
                    "doubles": [[dash_lane, solid_lane, center_line, road_edge]]
                }
            })

    # 构建规划线及规划点曲率信息
    def _construct_plan(self):
        plan_line = []
        curvature = []
        pre_distance2start = 0
        start_point = None
        pre_polyline_vertice = None
        for i in range(0, len(self._plan_msg.trajectory.path)):
            if len(self._plan_point_indexes) == 0:
                break
            if i > self._plan_point_indexes[len(self._plan_point_indexes) - 1]:  # 超出十个规划点索引跳出循环
                break
            p = self._plan_msg.trajectory.path[i]
            r = self._transfer2relative_offset(p.position_enu.x, p.position_enu.y, self._pose['x'], self._pose['y'],
                                               self._pose['yaw_new'])
            if pre_polyline_vertice is not None \
                    and round(math.hypot(pre_polyline_vertice['x'] - r['x'], pre_polyline_vertice['y'] - r['y']),
                              self._ROUND_NUMBER) <= self._POINT_SPACE_THRESHOLD:
                continue

            plan_line.extend([r['x'], r['y'], 0])
            pre_polyline_vertice = r
            if i == 0:
                start_point = r
            else:
                distance2start = (r['x'] - start_point['x']) * (r['x'] - start_point['x']) + (
                            r['y'] - start_point['y']) * (r['y'] - start_point['y'])
                # 判断规划点坐标是否异常
                if distance2start < pre_distance2start:
                    print("error plan point!")
                pre_distance2start = distance2start
            # 获取190个plan轨迹曲率点数据
            if i < 190:
                curvature.append({'x': i + 1, 'y': self._plan_msg.trajectory.path[i].curvature})
        return {
            "polylines": [
                {
                    "vertices": plan_line
                }
            ]
        }, curvature

    # 构建规划未来10s、间隔1s的轨迹点
    def _construct_plan_points(self):
        circles = []
        polygons = []
        coordinate_z = 0
        relative_time = 0
        self._plan_point_indexes = []
        self._relative_time = 0
        for i in range(1, min(len(self._plan_msg.trajectory.path), len(self._plan_msg.trajectory.velocity.vel_points))):
            circles_dict = {}
            if relative_time >= 11:
                break
            current_relative_time = self._plan_msg.trajectory.velocity.vel_points[i].relative_time
            pre_relative_time = self._plan_msg.trajectory.velocity.vel_points[i - 1].relative_time
            if current_relative_time >= relative_time > pre_relative_time:
                # 取距离relative_time最近的数据
                if current_relative_time - relative_time < relative_time - pre_relative_time:
                    p = self._plan_msg.trajectory.path[i]
                    self._plan_point_indexes.append(i)  # 存储规划点在trajectory.path列表的索引
                    object_id = str(current_relative_time)
                else:
                    p = self._plan_msg.trajectory.path[i - 1]
                    self._plan_point_indexes.append(i - 1)
                    object_id = str(pre_relative_time)
                r = self._transfer2relative_offset(p.position_enu.x, p.position_enu.y, self._pose['x'],
                                                   self._pose['y'],
                                                   self._pose['yaw_new'])
                circles.append({'center': [r['x'], r['y'], 0], 'base': {'object_id': object_id}})
                circles_dict = {'x': p.position_enu.x, 'y': p.position_enu.y}
                relative_time = relative_time + 1
                self._relative_time = relative_time
            # 针对pre_relative_time和current_relative_time都大于relative_time的异常情况，若pre_relative_time - relative_time < 1取pre_relative_time的数据
            elif current_relative_time > relative_time and pre_relative_time >= relative_time:
                if pre_relative_time - relative_time < 1:
                    p = self._plan_msg.trajectory.path[i - 1]
                    self._plan_point_indexes.append(i - 1)
                    r = self._transfer2relative_offset(p.position_enu.x, p.position_enu.y, self._pose['x'],
                                                       self._pose['y'],
                                                       self._pose['yaw_new'])
                    circles.append({'center': [r['x'], r['y'], 0], 'base': {'object_id': str(pre_relative_time)}})
                    circles_dict = {'x': p.position_enu.x, 'y': p.position_enu.y}
                relative_time = relative_time + 1
                self._relative_time = relative_time
            if circles_dict != {}:
                vertices = self._calculate_shape_vertex_dict(
                    self._vehicle_length,
                    self._vehicle_width,
                    circles_dict,
                    p.heading_yaw,
                    self._pose,
                    z=coordinate_z)
                polygons.append({
                    'vertices': vertices,
                })
                coordinate_z += 1
        return {
            "circles": circles
        }, {
            "polygons": polygons
        }

    # 构建adas相关目标信息
    def _construct_adas_objects(self, update, timestamp, msg, streams):
        if msg is not None:
            bbox = []
            circles = []
            self._construct_complete_info(update, timestamp, msg, streams)
            for object_interface in msg.object_interface:
                object = object_interface.object_fusion_data
                if object.track_id != 0:
                    classes, name = self._get_object_type_str_adas(object.type_info)
                    style = {'height': object.shape.height}
                    vertices_bbox = self._calculate_shape_vertex(
                        object.shape.length,
                        object.shape.width,
                        object.position,
                        object.heading_yaw,
                        self._pose)
                    base_info = {
                        "object_id": 'adas_adapter_' + str(object.track_id),
                        "classes": [classes],
                        "name": name,
                        "style": style,
                        "x": object.position.x,
                        "y": object.position.y,
                        "vx": object.velocity.x,
                        "vy": object.velocity.y,
                        "vx_relative": object.relative_velocity.x,
                        "vy_relative": object.relative_velocity.y,
                        "ax": object.acceleration.x,
                        "ay": object.acceleration.y,
                        "ax_relative": object.relative_acceleration.x,
                        "ay_relative": object.relative_acceleration.y,
                        "yaw": object.heading_yaw,
                        "distance": round(math.hypot(object.relative_position.x, object.relative_position.y),
                                          self._ROUND_NUMBER),
                        "relative_x": object.relative_position.x,
                        "relative_y": object.relative_position.y,
                        "score": object.score
                    }
                    bbox.append({
                        "base": base_info,
                        "vertices": vertices_bbox
                    })
                    r = self._transfer2relative_offset(object.position.x, object.position.y, self._pose['x'],
                                                       self._pose['y'], self._pose['yaw_new'])
                    circles.append({
                        "center": [
                            r['x'],
                            r['y'],
                            0
                        ],
                        "base": {
                            "object_id": 'adas_adapter_' + str(object.track_id)
                        }
                    })
            update['primitives']["/tracklets/adas_adapter/bbox"] = {
                "polygons": bbox
            }
            update['primitives']["/tracklets/adas_adapter/points"] = {
                'circles': circles
            }

    # 解析obs字符串信息
    @staticmethod
    def parse_obs_info(info, key, target_dict, prediction_flag):
        if info != '':
            try:
                info = info.replace('\\', '').replace(' ', '')
                obs = json.loads(info, strict=False)[key]
                if obs is not None and len(obs) > 0:
                    for ob in obs:
                        track_id = ob['trackId']
                        if prediction_flag is True:
                            target_dict.setdefault(track_id, {})
                            for i in range(3):
                                is_static_key = f'isStatic_{i}'
                                if is_static_key in ob:
                                    target_dict[track_id][f'prediction_{is_static_key}'] = ob[is_static_key]
                        else:
                            target_dict[track_id] = ob.get('isStatic')
            except:
                print(f"{key} error json format!")

    # 构建融合感知障碍物信息
    def _construct_tracklets(self, update, msg, flag=''):
        if self._pose is not None and msg is not None:
            polygons = []
            bbox = []
            circles = []
            texts = []
            obs_static_dict = {}
            obs_static_fusion_dict = {}
            obs_static_info_predition = {}

            self.parse_obs_info(self._obs_static_info, 'obsIsStaticInfo', obs_static_dict, False)
            self.parse_obs_info(self._obs_static_info_fusion, 'obsIsStaticFusionInfo', obs_static_fusion_dict, False)
            self.parse_obs_info(self._obs_static_info_predition, 'obsIsStaticInfoPrediction', obs_static_info_predition,
                                True)

            for tracklet in msg.perception_fusion_objects_data:
                crash_time_x = False
                crash_time_y = False
                vertices_polygon = []
                classes, name = self._get_object_type_str(tracklet.type_info)
                style = {'height': tracklet.shape.height}
                id = tracklet.track_id
                if not tracklet.relative_position.x and not tracklet.relative_position.y:
                    continue
                if len(tracklet.polygon_bottom.points) > 0:
                    vertices_polygon = self._batch_transfer2relative_offset2(
                        tracklet.polygon_bottom.points)
                if id in self._plan_vec_avoid_obs_id or (
                        id + 100000000) in self._plan_vec_avoid_obs_id or id in self._np_plan_vec_avoid_obs_id or (
                        id + 100000000) in self._np_plan_vec_avoid_obs_id:
                    style['fill_color'] = '#00ffff'
                # 有感知标注真值的情况下也需要画四边形框用于和真值对比
                tracklet_position = self._relative_offset2transfer(tracklet.relative_position.x,
                                                                   tracklet.relative_position.y, self._pose['x'],
                                                                   self._pose['y'], self._pose['yaw_new'])
                vertices_bbox = self._calculate_shape_vertex_dict(
                    tracklet.shape.length,
                    tracklet.shape.width,
                    tracklet_position,
                    tracklet.heading_yaw,
                    self._pose)
                vel = round(math.hypot(tracklet.velocity.x, tracklet.velocity.y), self._ROUND_NUMBER)
                vertices_vehicle = [[self._vehicle_length / 2 + self._vehicle_offset, self._vehicle_width / 2],
                                    [- self._vehicle_length / 2 + self._vehicle_offset, self._vehicle_width / 2],
                                    [self._vehicle_length / 2 + self._vehicle_offset, - self._vehicle_width / 2],
                                    [- self._vehicle_length / 2 + self._vehicle_offset, - self._vehicle_width / 2]]
                min_dis_linear, min_dis_info = self._calculate_min_distance(vertices_bbox, vertices_vehicle)
                if min_dis_info['x'] * tracklet.relative_velocity.x < 0:
                    crash_time_x = abs(min_dis_info['x'] / tracklet.relative_velocity.x)
                if min_dis_info['y'] * tracklet.relative_velocity.y < 0:
                    crash_time_y = abs(min_dis_info['y'] / tracklet.relative_velocity.y)
                base_info = {
                    "object_id": f'{flag}{id}',
                    "classes": [classes],
                    "name": name,
                    "style": style,
                    "x": tracklet.position.x,
                    "y": tracklet.position.y,
                    "vel": vel,
                    "vx": tracklet.velocity.x,
                    "vy": tracklet.velocity.y,
                    "vx_relative": tracklet.relative_velocity.x,
                    "vy_relative": tracklet.relative_velocity.y,
                    "vx_relative_to_ground": tracklet.velocity_relative_to_ground.x,
                    "vy_relative_to_ground": tracklet.velocity_relative_to_ground.y,
                    "ax": tracklet.acceleration.x,
                    "ay": tracklet.acceleration.y,
                    "ax_relative": tracklet.relative_acceleration.x,
                    "ay_relative": tracklet.relative_acceleration.y,
                    "ax_relative_to_ground": tracklet.acceleration_relative_to_ground.x,
                    "ay_relative_to_ground": tracklet.acceleration_relative_to_ground.y,
                    "yaw": tracklet.heading_yaw,
                    "relative_heading_yaw": tracklet.relative_heading_yaw,
                    "distance": round(math.hypot(tracklet.relative_position.x, tracklet.relative_position.y),
                                      self._ROUND_NUMBER),
                    "relative_x": tracklet.relative_position.x,
                    "relative_y": tracklet.relative_position.y,
                    "brake_light_info": tracklet.vehicle_state_info.brake_light_info.brake_light_on_score,
                    "blink_light_both_score": tracklet.vehicle_state_info.blink_light_info.blink_light_both_score,
                    "blink_light_left_score": tracklet.vehicle_state_info.blink_light_info.blink_light_left_score,
                    "blink_light_right_score": tracklet.vehicle_state_info.blink_light_info.blink_light_right_score,
                    "min_dis_linear": min_dis_linear,
                    "min_dis_x": min_dis_info['min_dis_x'],
                    "min_dis_y": min_dis_info['min_dis_y'],
                    "crash_time_x": crash_time_x,
                    "crash_time_y": crash_time_y,
                }
                if f"{id}" in self._common_prediction_data.keys():
                    if "common_cutin_score" in self._common_prediction_data[f"{id}"].keys():
                        score = self._common_prediction_data[f"{id}"]["common_cutin_score"].split("+")
                        for i in range(len(score)):
                            base_info[f"trajectory{i + 1}"] = score[i]
                    if "confidence" in self._common_prediction_data[f"{id}"].keys():
                        for key, value in self._common_prediction_data[f"{id}"]["confidence"].items():
                            base_info[key] = value
                    if "caution_score" in self._common_prediction_data[f"{id}"].keys():
                        base_info["caution_score"] = self._common_prediction_data[f"{id}"]["caution_score"]
                    if "caution_level" in self._common_prediction_data[f"{id}"].keys():
                        base_info["caution_level"] = self._common_prediction_data[f"{id}"]["caution_level"]
                if id in self._risky_objects_id:
                    # id属于风险障碍物id时label显示红色
                    base_info['style']['label_color'] = '#FF0000'
                if id in obs_static_dict:
                    base_info['p_isStatic'] = obs_static_dict[id]
                if id in obs_static_fusion_dict:
                    base_info['isStatic'] = obs_static_fusion_dict[id]
                if id in obs_static_info_predition:
                    base_info.update(obs_static_info_predition[id])
                polygons.append({
                    "base": base_info,
                    "vertices": vertices_polygon
                })
                bbox.append({
                    "base": base_info,
                    "vertices": vertices_bbox
                })
                r = self._transfer2relative_offset(tracklet_position['x'], tracklet_position['y'], self._pose['x'],
                                                   self._pose['y'], self._pose['yaw_new'])
                circles.append({
                    "center": [
                        r['x'],
                        r['y'],
                        0
                    ],
                    "base": {
                        "object_id": f'{flag}{id}'
                    }
                })
                if id in self._plan_ic_target_gap_obs or id in self._np_plan_ic_target_gap_obs:
                    text_str = 'lcTargetGapObs:' + str(id)
                else:
                    text_str = str(id)
                texts.append({
                    "position": [
                        r['x'],
                        r['y'],
                        5
                    ],
                    "text": f'{flag}{text_str}'
                })
            update['primitives'][f"/tracklets/{flag}objects/polygons"] = {
                "polygons": polygons
            }
            update['primitives'][f"/tracklets/{flag}objects/bbox"] = {
                "polygons": bbox
            }
            update['primitives'][f'/tracklets/{flag}tracking_point'] = {
                'circles': circles
            }
            update['primitives'][f'/tracklets/{flag}label'] = {
                'texts': texts
            }

    def _construct_tracklets_operator_add(self, update, msg):
        if self._pose is not None and msg is not None:
            bbox = []
            circles = []
            texts = []

            for tracklet in msg.perception_fusion_objects_data:
                classes, name = self._get_object_type_str(tracklet.type_info)
                height = 20 if tracklet.shape.height >= 20 else tracklet.shape.height
                style = {'height': height}
                id = tracklet.track_id
                if not tracklet.relative_position.x and not tracklet.relative_position.y:
                    continue
                # 使用绝对位置去画图
                tracklet_position = {
                    'x': tracklet.position.x,
                    'y': tracklet.position.y
                }
                vertices_bbox = self._calculate_shape_vertex_dict(
                    tracklet.shape.length,
                    tracklet.shape.width,
                    tracklet_position,
                    tracklet.heading_yaw,
                    self._pose)
                base_info = {
                    "object_id": f'operator_add_{id}',
                    "classes": [classes],
                    "name": name,
                    "style": style,
                    "x": tracklet.position.x,
                    "y": tracklet.position.y,
                    "vx": tracklet.velocity.x,
                    "yaw": tracklet.heading_yaw
                }
                bbox.append({
                    "base": base_info,
                    "vertices": vertices_bbox
                })
                r = self._transfer2relative_offset(tracklet_position['x'], tracklet_position['y'], self._pose['x'],
                                                   self._pose['y'], self._pose['yaw_new'])
                circles.append({
                    "center": [
                        r['x'],
                        r['y'],
                        0
                    ],
                    "base": {
                        "object_id": f'operator_add_{id}'
                    }
                })
                texts.append({
                    "position": [
                        r['x'],
                        r['y'],
                        5
                    ],
                    "text": f'operator_add_{id}'
                })
            update['primitives'][f"/tracklets/operator_add_objects/bbox"] = {
                "polygons": bbox
            }
            update['primitives'][f'/tracklets/operator_add_tracking_point'] = {
                'circles': circles
            }
            update['primitives'][f'/tracklets/operator_add_label'] = {
                'texts': texts
            }

    def _construct_tracklets_detection(self, update, msg, flag=''):
        if self._pose is not None and msg is not None:
            bbox = []
            circles = []
            num = 0
            camera_source_dict = {
                0: "CAMERA_SOURCE_FRONT_FAR",
                1: "CAMERA_SOURCE_FRONT_MID",
                2: "CAMERA_SOURCE_FRONT_WIDE",
                3: "CAMERA_SOURCE_LEFT_FRONT",
                4: "CAMERA_SOURCE_LEFT_REAR",
                5: "CAMERA_SOURCE_REAR_MID",
                6: "CAMERA_SOURCE_REAR_MID_UP",
                7: "CAMERA_SOURCE_REAR_MID_DOWN",
                8: "CAMERA_SOURCE_RIGHT_FRONT",
                9: "CAMERA_SOURCE_RIGHT_REAR",
                10: "CAMERA_SOURCE_FRONT_FISHEYE",
                11: "CAMERA_SOURCE_LEFT_FISHEYE",
                12: "CAMERA_SOURCE_RIGHT_FISHEYE",
                13: "CAMERA_SOURCE_REAR_FISHEYE",
                14: "CAMERA_SOURCE_FISHEYE",
                15: "CAMERA_SOURCE_FRONT_WIDE_SUB_LEFT",
                16: "CAMERA_SOURCE_FRONT_WIDE_SUB_RIGHT",
                17: "CAMERA_SOURCE_RIGHT_FRONT_SUB_LEFT",
                18: "CAMERA_SOURCE_RIGHT_FRONT_SUB_RIGHT",
                19: "CAMERA_SOURCE_LEFT_FRONT_SUB_LEFT",
                20: "CAMERA_SOURCE_LEFT_FRONT_SUB_RIGHT",
                21: "CAMERA_SOURCE_LEFT_REAR_SUB_LEFT",
                22: "CAMERA_SOURCE_RIGHT_REAR_SUB_RIGHT"
            }
            camera_model_dict = {
                0: "CAMERA_MODEL_UNKNOWN",
                1: "CAMERA_MODEL_RAW",
                2: "CAMERA_MODEL_CYLINDER",
                3: "CAMERA_MODEL_DEDISTORT",
                4: "CAMERA_MODEL_PSTITCH",
                5: "CAMERA_MODEL_RESERVED_A",
                6: "CAMERA_MODEL_RESERVED_B",
                7: "CAMERA_MODEL_RESERVED_C"
            }
            for tracklet in msg.objects:
                classes, name = self._get_object_type_str(tracklet.type_info)
                tracklet_position = self._relative_offset2transfer(tracklet.location_bv.x, tracklet.location_bv.y,
                                                                   self._pose['x'], self._pose['y'],
                                                                   self._pose['yaw_new'])
                vertices_bbox = self._calculate_shape_vertex_dict(
                    tracklet.shape_3d.length,
                    tracklet.shape_3d.width,
                    tracklet_position,
                    tracklet.heading_theta_bv + self._pose['yaw_new'],
                    self._pose)
                if tracklet.camera_source.value in camera_source_dict:
                    camera_source = camera_source_dict[tracklet.camera_source.value]
                else:
                    camera_source = 'unknown'
                if tracklet.camera_model.value in camera_model_dict:
                    camera_model = camera_model_dict[tracklet.camera_model.value]
                else:
                    camera_model = 'unknown'
                base_info = {
                    "object_id": f'virtual_{flag}{num}',
                    "classes": [classes],
                    "camera_source": camera_source,
                    "camera_model": camera_model,
                    "score": tracklet.score,
                    "name": name,
                    "relative_yaw": tracklet.heading_theta_bv,
                    "distance": round(math.hypot(tracklet.location_bv.x, tracklet.location_bv.y), self._ROUND_NUMBER),
                    "relative_x": tracklet.location_bv.x,
                    "relative_y": tracklet.location_bv.y,
                    "velocity_x": tracklet.velocity_bv.x,
                    "velocity_y": tracklet.velocity_bv.y
                }
                bbox.append({
                    "base": base_info,
                    "vertices": vertices_bbox
                })
                circles.append({
                    "center": [
                        tracklet.location_bv.x,
                        tracklet.location_bv.y,
                        0
                    ],
                    "base": {
                        "object_id": f'virtual_{flag}{num}'
                    }
                })
                num += 1
            update['primitives'][f"/vision_obs/{flag}objects/bbox"] = {
                "polygons": bbox
            }
            update['primitives'][f'/vision_obs/{flag}tracking_point'] = {
                'circles': circles
            }

    # 构建lidar检测障碍物信息
    def _construct_tracklets_with_lidar(self, update, msg, flag1='lidar_obs', flag2=''):
        if self._pose is not None and msg is not None:
            polygons = []
            circles = []
            texts = []
            bbox = []
            for tracklet in msg.lidar_perception_objects.lidar_perception_object_data:
                vertices_polygon = []
                classes, name = self._get_object_type_str(tracklet.type_info)
                style = {'height': tracklet.shape.height}
                base_flag = (flag1 + flag2).replace('/', '_')
                id = tracklet.track_id
                if len(tracklet.polygon_bottom.points) > 0:
                    vertices_polygon = self._batch_transfer2relative_offset(
                        tracklet.polygon_bottom.points)
                vertices_bbox = self._calculate_shape_vertex(
                    tracklet.shape.length,
                    tracklet.shape.width,
                    tracklet.position,
                    tracklet.heading_yaw,
                    self._pose)
                r = self._transfer2relative_offset(tracklet.position.x,
                                                   tracklet.position.y,
                                                   self._pose['x'], self._pose['y'], self._pose['yaw_new'])
                base_info = {
                    "object_id": f'{base_flag}_{id}',
                    "classes": [classes],
                    "name": name,
                    "style": style,
                    "x": tracklet.position.x,
                    "y": tracklet.position.y,
                    "vx": tracklet.velocity.x,
                    "vy": tracklet.velocity.y,
                    "vx_relative": tracklet.relative_velocity.x,
                    "vy_relative": tracklet.relative_velocity.y,
                    "vx_relative_to_ground": tracklet.velocity_relative_to_ground.x,
                    "vy_relative_to_ground": tracklet.velocity_relative_to_ground.y,
                    "ax": tracklet.acceleration.x,
                    "ay": tracklet.acceleration.y,
                    "ax_relative": tracklet.relative_acceleration.x,
                    "ay_relative": tracklet.relative_acceleration.y,
                    "ax_relative_to_ground": tracklet.acceleration_relative_to_ground.x,
                    "ay_relative_to_ground": tracklet.acceleration_relative_to_ground.y,
                    "yaw": tracklet.heading_yaw,
                    "distance": round(math.hypot(tracklet.relative_position.x, tracklet.relative_position.y),
                                      self._ROUND_NUMBER),
                    "relative_x": tracklet.relative_position.x,
                    "relative_y": tracklet.relative_position.y
                }
                polygons.append({
                    "base": base_info,
                    "vertices": vertices_polygon,
                    "center": [
                        r['x'],
                        r['y'],
                        0
                    ]
                })
                bbox.append({
                    "base": base_info,
                    "vertices": vertices_bbox,
                    "center": [
                        r['x'],
                        r['y'],
                        0
                    ]
                })
                circles.append({
                    "center": [
                        r['x'],
                        r['y'],
                        0
                    ],
                    "base": {
                        "object_id": f'{base_flag}_{id}'
                    }
                })
                text_str = f'{base_flag}_{id}'
                texts.append({
                    "position": [
                        r['x'],
                        r['y'],
                        5
                    ],
                    "text": text_str
                })
            update['primitives'][f"/{flag1}/objects{flag2}/polygons"] = {
                "polygons": polygons
            }
            update['primitives'][f"/{flag1}/objects{flag2}/bbox"] = {
                "polygons": bbox
            }
            update['primitives'][f'/{flag1}/tracking_point{flag2}'] = {
                'circles': circles
            }
            update['primitives'][f'/{flag1}/label{flag2}'] = {
                'texts': texts
            }

    # 构建真值障碍物信息
    def _construct_tracklets_truth(self, update, msg):
        polygons, circles = [], []
        if msg is not None:
            for tracklet in msg.perception_fusion_objects_data:
                classes, name = self._get_object_type_str(tracklet.type_info)
                style = {'height': tracklet.shape.height, 'fill_color': '#A9A9A9', 'stroke_color': '#A9A9A9'}
                id = tracklet.track_id
                # 转成相对于后轴中心点的相对坐标
                # center_relative = {"x": tracklet.position.x, "y": tracklet.position.y, "z": tracklet.position.z}
                center_relative = {"x": tracklet.relative_position.x, "y": tracklet.relative_position.y, "z": tracklet.relative_position.z}
                vertices = self._calculate_relative_shape_vertex(
                    tracklet.shape.length,
                    tracklet.shape.width,
                    center_relative,
                    tracklet.heading_yaw)
                polygons.append({
                    "base": {
                        "object_id": 'truth_' + str(id),
                        "classes": [classes],
                        "name": name,
                        "style": style,
                        "relative_x": center_relative['x'],
                        "relative_y": center_relative['y'],
                        "relative_heading_yaw": tracklet.heading_yaw,
                    },
                    "vertices": vertices
                })
                circles.append({
                    "center": [
                        center_relative['x'],
                        center_relative['y'],
                        0
                    ],
                    "base": {
                        "object_id": 'truth_' + str(id)
                    }
                })
        update['primitives']["/truth/tracklets_objects"] = {
            "polygons": polygons
        }
        update['primitives']['/truth/tracklets_tracking_point'] = {
            'circles': circles
        }

    # 构建预测相关信息
    def _construct_prediction_common(self, update, timestamp):
        polylines = [[], [], []]
        polygons = [[], [], []]
        self._obs_space_time_info = [{}, {}, {}]
        shape_width = self._vehicle_width
        shape_length = self._vehicle_length
        trajectory_circles1 = []
        self._obs_trajectory_point = []
        if self._prediction_common_msg is not None and self._pose is not None:
            for tracklet in self._prediction_common_msg.object_prediction_data:
                self._common_prediction_data[f"{tracklet.object_id}"] = {}
                if tracklet.extra_json != '' and self._is_json(tracklet.extra_json, 'tracklet.extra_json'):
                    extra_json = json.loads(tracklet.extra_json, strict=False)
                    self._common_prediction_data[f"{tracklet.object_id}"].update(extra_json)
                if self._perception_msg is not None:
                    for item in self._perception_msg.perception_fusion_objects_data:
                        if tracklet.object_id == item.track_id:
                            shape_width = item.shape.width
                            shape_length = item.shape.length
                            break
                count = 0
                trajectory_point = []
                self._common_prediction_data[f"{tracklet.object_id}"].update({"confidence": {}})
                # object_id映射到16进制颜色格式
                polygons_color = self._num_to_hex_color(tracklet.object_id)
                for trajectory in tracklet.trajectories:
                    if count >= 3:
                        break
                    if f"{tracklet.object_id}" not in self._obs_space_time_info[count]:
                        self._obs_space_time_info[count].update({f"{tracklet.object_id}": {}})
                    point_index = round(1 / trajectory.prediction_interval)
                    polyline_vertices = []
                    heading_yaw = []
                    coordinate_z = 0
                    transparency = 30
                    points = {"coordinate": [], "velocity": []}
                    pre_polyline_vertice = None
                    if hasattr(trajectory, "confidence"):
                        self._common_prediction_data[f"{tracklet.object_id}"]["confidence"].update(
                            {'confidence_' + str(count + 1): trajectory.confidence})
                    for j in range(len(trajectory.trajectory_points)):
                        p = trajectory.trajectory_points[j]
                        # Check p.position.x or p.position.y is nan or not
                        if p.position.x != p.position.x or p.position.y != p.position.y:
                            continue
                        r = self._transfer2relative_offset(p.position.x, p.position.y, self._pose['x'], self._pose['y'],
                                                           self._pose['yaw_new'])
                        points["coordinate"].append({'x': p.position.x, 'y': p.position.y, 'tooltip': {"index": 2 * j}})
                        points["velocity"].append({'x': 2 * j, 'y': p.velocity, 'tooltip': {"index": 2 * j}})
                        heading_yaw.append(trajectory.trajectory_points[j].yaw)
                        if count == 0 and (j % point_index) == 0:
                            trajectory_circles1.append({'center': [r['x'], r['y'], 0], 'base': {
                                'object_id': str(tracklet.object_id) + "_" + str(j / point_index)}})
                        if j % point_index == 0 and self._live is not True:
                            vertices = self._calculate_shape_vertex_dict(
                                shape_length,
                                shape_width,
                                {'x': p.position.x, 'y': p.position.y},
                                p.yaw,
                                self._pose,
                                z=coordinate_z)
                            polygons[count].append({
                                'vertices': vertices,
                                'base': {
                                    'style': {
                                        'stroke_color': polygons_color + str(80),
                                        'fill_color': polygons_color + str(80)
                                    }
                                }
                            })
                            coordinate_z += 1
                            transparency += 12
                        if math.isinf(r['x']) or math.isinf(r['y']):
                            continue
                        if pre_polyline_vertice is not None and round(
                                math.hypot(pre_polyline_vertice['x'] - r['x'], pre_polyline_vertice['y'] - r['y']),
                                self._ROUND_NUMBER) <= self._POINT_SPACE_THRESHOLD:
                            continue
                        pre_polyline_vertice = {
                            'x': r['x'],
                            'y': r['y']
                        }
                        polyline_vertices.extend([r['x'], r['y'], 0])
                    if len(polyline_vertices) / 3 > 1:
                        polylines[count].append({
                            'vertices': polyline_vertices
                        })
                    points_filter = copy.deepcopy(points)
                    del points_filter["velocity"][0]
                    trajectory_point.append(points_filter)
                    if len(tracklet.trajectories) != 0:
                        if f"{tracklet.object_id}" in self._obs_space_time_info[count]:
                            self._obs_space_time_info[count][f"{tracklet.object_id}"]["points"] = points["coordinate"]
                            self._obs_space_time_info[count][f"{tracklet.object_id}"]["heading_yaw"] = heading_yaw
                    count = count + 1
                if len(tracklet.trajectories) != 0 and self._live is not True:
                    self._obs_trajectory_point.append({"point": trajectory_point, "object_id": tracklet.object_id})
        update['primitives']['/tracklets/common_trajectory1'] = {
            'polylines': polylines[0]
        }
        update['primitives']['/tracklets/common_trajectory_points'] = {
            "circles": trajectory_circles1
        }
        update['primitives']['/tracklets/common_trajectory2'] = {
            'polylines': polylines[1]
        }
        update['primitives']['/tracklets/common_trajectory3'] = {
            'polylines': polylines[2]
        }
        update['primitives']["/tracklets/common_trajectory1_polygons"] = {
            'polygons': polygons[0]
        }
        update['primitives']["/tracklets/common_trajectory2_polygons"] = {
            'polygons': polygons[1]
        }
        update['primitives']["/tracklets/common_trajectory3_polygons"] = {
            'polygons': polygons[2]
        }
        if len(self._obs_trajectory_point) != 0:
            line_coordinate = {'line_seq_msg': [], 'equal_axes': True}
            line_velocity = {'line_seq_msg': []}
            tra_color = ['#7FFF00', "#FFFF00", "#FFB6C1"]
            for obs in self._obs_trajectory_point:
                for index, point in enumerate(obs['point']):
                    line_coordinate['line_seq_msg'].append(
                        self._construct_line_style(str(obs['object_id']) + f'_tra_{index + 1}', tra_color[index],
                                                   point['coordinate']))
                    line_velocity['line_seq_msg'].append(
                        self._construct_line_style(str(obs['object_id']) + f'_tra_{index + 1}', tra_color[index],
                                                   point['velocity']))
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/graph/obstacle/coordinate_graph"
                ],
                "values": {
                    "strings": [json.dumps(line_coordinate)]
                }
            })
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/graph/obstacle/velocity_graph"
                ],
                "values": {
                    "strings": [json.dumps(line_velocity)]
                }
            })

    # 车道边界线处理
    def _process_lane_boundary(self, lane_boundary, lane_boundary_points):
        length = 0
        lane_boundary_vertices = []
        # 根据segment.length对线段进行分割和根据type进行显示
        for segment in lane_boundary.segments:
            length += segment.length
            lane_boundary_vertices.append({
                'length': length,
                'type': segment.type.value.value,
                'point': [],
            })

        total_distance = 0
        prev_x, prev_y = None, None
        for p in lane_boundary.points:
            if any([math.isnan(p.x), math.isnan(p.y), math.isinf(p.x), math.isinf(p.y)]):
                continue
            r = self._transfer2relative_offset(p.x, p.y, self._pose['x'], self._pose['y'], self._pose['yaw_new'])
            if prev_x is not None and prev_y is not None:
                distance = math.sqrt((r['x'] - prev_x) ** 2 + (r['y'] - prev_y) ** 2)
                total_distance += distance
            prev_x, prev_y = r['x'], r['y']
            for vertex in lane_boundary_vertices:
                if total_distance <= vertex['length']:
                    vertex['point'].extend([r['x'], r['y'], 0])
                    break

        for vertice in lane_boundary_vertices:
            if vertice['type'] == 2:  # 虚线
                lane_boundary_points[0].append(vertice['point'])
            elif vertice['type'] == 1:  # 实线
                lane_boundary_points[2].append(vertice['point'])
            elif vertice['type'] == 3:  # 虚拟线
                lane_boundary_points[1].append(vertice['point'])

    # 构建processed_map车道线
    def _construct_lane(self, update, timestamp, msg, topic):
        reference_lines = []
        left_lane_boundarys = [[], [], []]
        right_lane_boundarys = [[], [], []]
        left_road_edges = []
        right_road_edges = []
        if all([msg, self._pose]) and len(msg.processed_map_data.lanes) > 0:
            for lane in msg.processed_map_data.lanes:
                if hasattr(lane, 'reference_line'):
                    reference_line_vertices = []
                    for p in lane.reference_line.reference_line_points:
                        if any([math.isnan(p.enu_point.x), math.isnan(p.enu_point.y), math.isinf(p.enu_point.x),
                                math.isinf(p.enu_point.y)]):
                            continue
                        r = self._transfer2relative_offset(p.enu_point.x, p.enu_point.y, self._pose['x'],
                                                           self._pose['y'], self._pose['yaw_new'])
                        reference_line_vertices.extend([r['x'], r['y'], 0])
                    reference_lines.append({'vertices': reference_line_vertices})
                if hasattr(lane, 'left_lane_boundary'):
                    self._process_lane_boundary(lane.left_lane_boundary, left_lane_boundarys)
                if hasattr(lane, 'right_lane_boundary'):
                    self._process_lane_boundary(lane.right_lane_boundary, right_lane_boundarys)
                if hasattr(lane, 'left_road_edge'):
                    left_road_edge_vertices = []
                    for p in lane.left_road_edge.points:
                        if any([math.isnan(p.x), math.isnan(p.y), math.isinf(p.x), math.isinf(p.y)]):
                            continue
                        r = self._transfer2relative_offset(p.x, p.y, self._pose['x'], self._pose['y'],
                                                           self._pose['yaw_new'])
                        left_road_edge_vertices.extend([r['x'], r['y'], 0])
                    left_road_edges.append({'vertices': left_road_edge_vertices})
                if hasattr(lane, 'right_road_edge'):
                    right_road_edge_vertices = []
                    for p in lane.right_road_edge.points:
                        if any([math.isnan(p.x), math.isnan(p.y), math.isinf(p.x), math.isinf(p.y)]):
                            continue
                        r = self._transfer2relative_offset(p.x, p.y, self._pose['x'], self._pose['y'],
                                                           self._pose['yaw_new'])
                        right_road_edge_vertices.extend([r['x'], r['y'], 0])
                    right_road_edges.append({'vertices': right_road_edge_vertices})
        update['primitives'][f'/vehicle/reference_line'] = {'polylines': reference_lines}
        update['primitives'][f'/vehicle/left_road_edge'] = {'polylines': left_road_edges}
        update['primitives'][f'/vehicle/right_road_edge'] = {'polylines': right_road_edges}

        for boundary_type, boundary_value in [("left", left_lane_boundarys), ("right", right_lane_boundarys)]:
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [f'/vehicle/{boundary_type}_lane_boundary'],
                "values": {"doubles": [boundary_value]}
            })

    # 构建自动驾驶状态
    def _construct_state(self, update, timestamp, msg):
        if self._module_status_msg is not None or msg is not None:
            auto_status = ['6', '8', '10', '11', '12']
            if msg is not None:
                if isinstance(msg.state.main_status, int) and str(msg.state.main_status) in auto_status:
                    self._CURRENT_STATE = 'autonomous'
                elif hasattr(msg.state.main_status, 'value') and str(msg.state.main_status.value) in auto_status:
                    self._CURRENT_STATE = 'autonomous'
                else:
                    self._CURRENT_STATE = 'manual'
            else:
                if self._car_name == "common" and self._state_machine != 'None' and self._common_controller_flag is True:
                    if self._state_machine in auto_status:
                        self._CURRENT_STATE = 'autonomous'
                    else:
                        self._CURRENT_STATE = 'manual'
                else:
                    if self._module_status_msg.module_type.value == 4:
                        if self._module_status_msg.status == 0 or self._module_status_msg.detail_status == 5:
                            self._CURRENT_STATE = 'manual'
                        else:
                            self._CURRENT_STATE = 'autonomous'
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/vehicle/autonomy_state"
                ],
                "values": {
                    "strings": [self._CURRENT_STATE]
                }
            })

    # 构建用户设定速度等信息
    @staticmethod
    def _construct_map_limit(update, timestamp, msg):
        map_limit_speed = None
        driver_set_cruise_speed = None
        if msg is not None:
            map_limit_speed = int(msg.driver_set_info.map_limit_speed)
            driver_set_cruise_speed = int(msg.driver_set_info.driver_set_cruise_speed * 3.6)
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                "/vehicle/vMap"
            ],
            "values": {
                "strings": [map_limit_speed]
            }
        })
        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                "/vehicle/driverSetCruiseSpeed"
            ],
            "values": {
                "strings": [driver_set_cruise_speed]
            }
        })

    # 构建e2e模式信息
    def _construct_e2e_mode_state(self, update, timestamp, msg):
        if msg is not None:
            if isinstance(msg.state.main_status, int):
                main_status = msg.state.main_status
            elif hasattr(msg.state.main_status, 'value'):
                main_status = msg.state.main_status.value
            e2e_status = msg.hmi.e2e_status
            acc_status = msg.hmi.acc_status
            hwa_status = msg.hmi.hwa_status

            if main_status == 10 and e2e_status == 2:
                self._current_e2e_mode = 'NP'
            elif main_status == 10 and e2e_status == 0 and hwa_status == 2:
                self._current_e2e_mode = 'CP'
            elif main_status == 10 and e2e_status == 0 and hwa_status == 3:
                self._current_e2e_mode = 'CP(X-Temporary)'
            elif main_status == 10 and e2e_status == 0 and hwa_status != 2 and (
                    acc_status == 2 or acc_status == 3 or acc_status == 4 or acc_status == 5):
                self._current_e2e_mode = 'ACC(CP)'
            elif main_status == 8:
                self._current_e2e_mode = 'HWA(FT)'
            elif main_status == 6:
                self._current_e2e_mode = 'ACC(FT)'
            else:
                self._current_e2e_mode = 'Manual mode'
            value_dict = {
                'current': self._current_e2e_mode
            }
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/e2e_mode"
                ],
                "values": {
                    "strings": [json.dumps(value_dict)]
                }
            })

    # 构建地图限速信息
    @staticmethod
    def _construct_broker_mapinfo2adas(update, timestamp, msg):
        if msg is not None:
            nvg_map_spd = msg.adas_seg_eff_spd_lmt
            if 0 < nvg_map_spd < 31:
                if nvg_map_spd == 0x01:
                    true_nvg_map_spd = 5
                elif nvg_map_spd in [0x02, 0x03]:
                    true_nvg_map_spd = 10
                elif nvg_map_spd == 0x04:
                    true_nvg_map_spd = 15
                elif nvg_map_spd == 0x05:
                    true_nvg_map_spd = 20
                elif nvg_map_spd == 0x06:
                    true_nvg_map_spd = 25
                elif nvg_map_spd == 0x1A:
                    true_nvg_map_spd = 130
                elif nvg_map_spd == 0x1B:
                    true_nvg_map_spd = 140
                elif nvg_map_spd == 0x1C:
                    true_nvg_map_spd = 150
                elif nvg_map_spd == 0x1D or nvg_map_spd == 0x1E:
                    true_nvg_map_spd = 255
                else:
                    true_nvg_map_spd = (nvg_map_spd - 1) * 5
            else:
                true_nvg_map_spd = 'unknown'
            data = {
                'map_limit_speed': true_nvg_map_spd
            }
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/map_limit_speed"
                ],
                "values": {
                    "strings": [json.dumps(data)]
                }
            })

    # 构建交通标识牌信息
    def _construct_perception_vision_traffic_sign(self, update, timestamp, msg):
        try:
            if msg is not None:
                results = []
                if len(msg.traffic_sign_perception.traffic_signs) != 0:
                    for traffic_sign in msg.traffic_sign_perception.traffic_signs:
                        value = None
                        if hasattr(traffic_sign, 'type_info'):
                            if hasattr(traffic_sign.type_info, 'value'):
                                value = traffic_sign.type_info.value
                            else:
                                value = traffic_sign.type_info
                        if traffic_sign.camera_source.value == 0 and traffic_sign.is_speed_sign is True and traffic_sign.score >= 0.3:
                            speed_num = self.speed_num_dict[
                                traffic_sign.speed_num.value] if traffic_sign.speed_num.value in self.speed_num_dict else 'UNKNOWN'
                            speed_type = self.speed_type_dict[
                                traffic_sign.speed_type.value] if traffic_sign.speed_type.value in self.speed_type_dict else 'UNKNOWN'
                            uv = traffic_sign.bounding_box_2d
                            xyz = self._traffic_signs.get_traffic_sign_xyz(self._camera_front_far_yaml, uv)
                            result = {
                                'type': 'SPEED',
                                'speednum': speed_num,
                                'speedtype': speed_type,
                                'x': xyz[0],
                                'y': xyz[1],
                                'z': xyz[2],
                            }
                            results.append(result)

                        elif hasattr(traffic_sign, 'type_info') and value in self.traffic_sign_type_dict:
                            uv = traffic_sign.bounding_box_2d
                            xyz = self._traffic_signs.get_traffic_sign_xyz(self._camera_front_far_yaml, uv)
                            result = {
                                'type': self.traffic_sign_type_dict[value],
                                'x': xyz[0],
                                'y': xyz[1],
                                'z': xyz[2],
                            }
                            results.append(result)
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/inner/traffic_signs"
                    ],
                    "values": {
                        "strings": [json.dumps(results)]
                    }
                })
        except Exception as e:
            # 处理异常的代码
            print("Caught an exception：", str(e))

    # 构建控制信息
    @staticmethod
    def _construct_control_command(update, timestamp, msg):
        if msg is not None:
            control_command_dict = {}
            try:
                control_command_dict["brake_command"] = msg.brake_command.brake_command_data.brake_command
                control_command_dict["throttle_command"] = msg.throttle_command.throttle_command_data.throttle_command
                control_command_dict["steering_command"] = msg.steering_command.steering_command_data.steering_command
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
                return '{}'
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/msd/endpoint/control_command"
                ],
                "values": {
                    "strings": [json.dumps(control_command_dict)]
                }
            })

    # 构建perception_ground_line信息
    @staticmethod
    def _construct_perception_ground_line(update, msg):
        if msg is not None:
            polylines = []
            for line in msg.ground_line.ground_line_data:
                perception_ground_line = []
                for point in line.points_fusion:
                    perception_ground_line.extend([point.x, point.y, 0])
                polylines.append({
                    'vertices': perception_ground_line
                })
            update['primitives'][f'/vehicle/perception_ground_line'] = {
                'polylines': polylines
            }

    # 构建交通信号灯信息
    def _construct_traffic_light(self, msg):
        mapping = {
            self._TRAFFIC_LIGHT_STATUS_GREEN: 'green',
            self._TRAFFIC_LIGHT_STATUS_RED: 'red',
            self._TRAFFIC_LIGHT_STATUS_YELLOW: 'yellow',
            self._TRAFFIC_LIGHT_STATUS_GREEN_BLINKING: 'green',
            self._TRAFFIC_LIGHT_STATUS_YELLOW_BLINKING: 'yellow'
        }

        self._traffic_light_info = {
            'right': {
                'color': 'unknown',
                'count_number': 0
            },
            'middle': {
                'color': 'unknown',
                'count_number': 0
            },
            'left': {
                'color': 'unknown',
                'count_number': 0
            },
        }

        for f in msg.traffic_light_perception_result.traffic_light_decision:
            pattern = f.pattern.value
            status = f.status.value
            count_number = f.count_number

            if pattern == self._TRAFFIC_LIGHT_PATTERN_SOLID_CIRCLE or pattern == self._TRAFFIC_LIGHT_PATTERN_STRAIGHT_ARROW:
                self._traffic_light_info['middle']['color'] = mapping.get(status, 'unknown')
                self._traffic_light_info['middle']['count_number'] = count_number
            elif pattern == self._TRAFFIC_LIGHT_PATTERN_LEFT_ARROW:
                self._traffic_light_info['left']['color'] = mapping.get(status, 'unknown')
                self._traffic_light_info['left']['count_number'] = count_number
            elif pattern == self._TRAFFIC_LIGHT_PATTERN_RIGHT_ARROW:
                self._traffic_light_info['right']['color'] = mapping.get(status, 'unknown')
                self._traffic_light_info['right']['count_number'] = count_number

    # 将h265格式解码的图片以base64格式数据返回
    @staticmethod
    def _construct_img_h265(topic, img_msg):
        seq = img_msg.header.seq
        folder_name = topic[1:].replace("/", "_")
        if os.path.exists(f"/tmp/images/{folder_name}/{seq}.jpg"):
            with open(f"/tmp/images/{folder_name}/{seq}.jpg", "rb") as image_file:
                return base64.b64encode(image_file.read()).decode('utf8')
        else:
            return None

    @staticmethod
    def _construct_img(img_msg):
        im = Image.open(BytesIO(img_msg.data))
        bytesIO = BytesIO()
        im = im.convert('RGB')
        # 以base64编码返回压缩后的图片数据
        im.save(bytesIO, format='JPEG', quality=50)  # 图像质量默认为75
        return base64.b64encode(bytesIO.getvalue()).decode('utf8')

    # 解析h264格式图像
    def _analysis_img(self, topic, img_msg):
        packet = av.packet.Packet(img_msg.data)
        try:
            bytesIO = BytesIO()
            for frame in self._video_av_dict[f'/camera{topic}'].decode(packet):
                im = frame.to_image()
                im.save(bytesIO, format='JPEG', quality=70)
                return base64.b64encode(bytesIO.getvalue()).decode('utf8')
        except av.AVError as e:
            print(f"av error：{e}")
            return None

    # 判断是否为标准json
    @staticmethod
    def _is_json(json_str, key):
        try:
            json.loads(json_str, strict=False)
        except Exception as e:
            print(f"{key}：{e}")
            print(json_str)
            return False
        return True

    # 构建adas相关信息
    def _construct_adas(self, update, timestamp, bag):
        if len(self.adas_msg_dict) != 0:
            for topic, time_stamp in self.adas_msg_dict.items():
                try:
                    if topic == '/broker/mapinfo2adas':
                        for _, msg, _ in bag.read_messages(topics=topic, start_time=time_stamp[0],
                                                           end_time=time_stamp[0]):
                            self.set_variable('broker_mapinfo2adas', msg)
                            break
                    tmp_dict = {}
                    for _, msg, _ in bag.read_messages(topics=topic, start_time=time_stamp[0], end_time=time_stamp[1]):
                        for name in msg.__slots__:
                            if name == 'header':
                                continue
                            elif name == 'adas_map_road_curve_array':
                                tmp_dict.setdefault(name, []).append(str(getattr(msg, name)))
                            else:
                                tmp_dict.setdefault(name, []).append(getattr(msg, name))
                    json_data = json.dumps(tmp_dict)
                    update['time_series'].append({
                        "timestamp": timestamp,
                        "streams": [f"/info{topic}"],
                        "values": {
                            "strings": [json_data]
                        }
                    })
                except Exception as e:
                    print(f"error: {e}")

    # 展示两个时间戳之间的全量数据
    def _construct_full_data(self, update, timestamp, bag):
        if len(self.full_data_timestamp_dict) != 0:
            for topic, time_stamp in self.full_data_timestamp_dict.items():
                try:
                    tmp_dict = {}
                    frame_index = 0
                    # 取time_stamp[0]和time_stamp[1]之间的全量数据
                    for _, msg, t in bag.read_messages(topics=topic, start_time=time_stamp[0], end_time=time_stamp[1]):
                        # 过滤掉最后一帧
                        if str(t) == str(time_stamp[1]):
                            continue
                        info = message_converter.convert_ros_message_to_dictionary(msg)
                        tmp_dict.update({f'{frame_index}': info})
                        if topic == self._const.state_machine_sminfo_topic and frame_index == 0:
                            self._state_machine_sminfo_msg = msg
                        elif topic in self._const.driver_behavior_topic_priority and frame_index == 0:
                            self._driver_behavior_msg = msg
                        frame_index = frame_index + 1
                    json_data = json.dumps(tmp_dict)
                    update['time_series'].append({
                        "timestamp": timestamp,
                        "streams": [f"/info{topic}"],
                        "values": {
                            "strings": [json_data]
                        }
                    })
                except Exception as e:
                    print(f"error: {e}")

    # 构建plan log
    def _construct_plan_log(self, plan_msg, is_np=False):
        tmp_acc_log = {}
        tmp_data_mining_log = {}
        lateral_decision_debug = ['']
        planning_hmi_info = ['']
        obs_is_static_info = ['']
        obs_is_static_fusion_info = ['']
        obs_static_info_predition = ['']
        lateral_decision_test_info = ['']
        lon_viz_msg = ['']
        map_planning_info = ['']
        prediction_object_info = ['']
        plan_decision_info = ['']
        plan_ic_target_gap_obs = []
        plan_vec_avoid_obs_id = []
        # 根据关键字解析信息
        parser_mlog_map = {
            "[lateral_decision_debug]": utils.AttributeGenerator(lateral_decision_debug, {},
                                                                 utils.get_data_from_json_common),
            "[ldd]": utils.AttributeGenerator(lateral_decision_debug, {}, utils.get_data_from_json_common),
            "[planning_hmi_info]": utils.AttributeGenerator(planning_hmi_info, {}, utils.get_data_from_json_common),
            "[phi]": utils.AttributeGenerator(planning_hmi_info, {}, utils.get_data_from_json_common),
            "[obs_is_static_info]": utils.AttributeGenerator(obs_is_static_info, {}, utils.get_data_from_json_common),
            "[oisi]": utils.AttributeGenerator(obs_is_static_info, {}, utils.get_data_from_json_common),
            "[oisip]": utils.AttributeGenerator(obs_static_info_predition, {}, utils.get_data_from_json_common),
            "[obs_is_static_fusion_info]": utils.AttributeGenerator(obs_is_static_fusion_info, {},
                                                                    utils.get_data_from_json_common),
            "[oisfi]": utils.AttributeGenerator(obs_is_static_fusion_info, {}, utils.get_data_from_json_common),
            "[lateral_decision_test_info]": utils.AttributeGenerator(lateral_decision_test_info, {},
                                                                     utils.get_data_from_json_common),
            "[ldti]": utils.AttributeGenerator(lateral_decision_test_info, {}, utils.get_data_from_json_common),
            "[lon_viz_msg]": utils.AttributeGenerator(lon_viz_msg, {}, utils.get_data_from_json_common),
            "[lvm]": utils.AttributeGenerator(lon_viz_msg, {}, utils.get_data_from_json_common),
            "[map_planning_info]": utils.AttributeGenerator(map_planning_info, {}, utils.get_data_from_json_common),
            "[mpi]": utils.AttributeGenerator(map_planning_info, {}, utils.get_data_from_json_common),
            "[prediction_object_info]": utils.AttributeGenerator(prediction_object_info, {},
                                                                 utils.get_data_from_json_common),
            "[poi]": utils.AttributeGenerator(prediction_object_info, {}, utils.get_data_from_json_common),
            "[lateral_decision_info]": utils.AttributeGenerator(plan_decision_info, {},
                                                                utils.get_data_from_json_common),
            "[ldi]": utils.AttributeGenerator(plan_decision_info, {}, utils.get_data_from_json_common),
            "[longitudinal_planning_debug]": utils.AttributeGenerator([], tmp_acc_log, utils.get_data_from_json_spec),
            "[lpd]": utils.AttributeGenerator([], tmp_acc_log, utils.get_data_from_json_spec),
            "[data_mining_info]": utils.AttributeGenerator([], tmp_data_mining_log, utils.get_data_from_json_spec),
            "[dmi]": utils.AttributeGenerator([], tmp_data_mining_log, utils.get_data_from_json_spec)
        }
        for e in plan_msg.entries:
            for key in parser_mlog_map:
                if key in e.data:
                    attr_generator = parser_mlog_map[key]
                    data = attr_generator.parse_func(e, key[1:-1])
                    if isinstance(data, dict):
                        attr_generator.variable_dict.update(data)
                    else:
                        attr_generator.variable_list[0] = data
                    break
        tmp_str = plan_decision_info[0].replace("false", "False").replace("true", "True")
        if "lcTargetGapObs" in plan_decision_info[0]:
            plan_ic_target_gap_obs = ast.literal_eval(tmp_str)["lcTargetGapObs"]
        if "vec.avoidInfo" in plan_decision_info[0]:
            plan_vec_avoid_info = ast.literal_eval(tmp_str)["vec.avoidInfo"]
            if plan_vec_avoid_info != 'none':
                for item in plan_vec_avoid_info:
                    if item["ignore"] is False:
                        plan_vec_avoid_obs_id.append(item["id"])
        if "lcRequest" in plan_decision_info[0]:
            self._lc_request = ast.literal_eval(tmp_str)["lcRequest"]
        # 获取acc_log里给出的ego_pose_output坐标
        if 'ego_pose_output' in tmp_acc_log:
            ego_pose_output = tmp_acc_log['ego_pose_output'].split(',')
        else:
            ego_pose_output = []
        if is_np is True:
            # 其他函数需要的
            self._plan_vec_avoid_obs_id = plan_vec_avoid_obs_id
            self._obs_static_info = obs_is_static_info[0]
            self._obs_static_info_fusion = obs_is_static_fusion_info[0]
            self._obs_static_info_predition = obs_static_info_predition[0]
            self._plan_decision_test_info = lateral_decision_test_info[0]
            self._lon_st_graph_info = lon_viz_msg[0]
            self._plan_ic_target_gap_obs = plan_ic_target_gap_obs
        else:
            # 其他函数需要的
            self._np_plan_vec_avoid_obs_id = plan_vec_avoid_obs_id
            self._np_plan_decision_test_info = lateral_decision_test_info[0]
            self._np_lon_st_graph_info = lon_viz_msg[0]
            self._np_plan_ic_target_gap_obs = plan_ic_target_gap_obs
        return plan_decision_info[0], lateral_decision_debug[0], planning_hmi_info[0], map_planning_info[0], \
        prediction_object_info[0], json.dumps(tmp_acc_log), json.dumps(tmp_data_mining_log), ego_pose_output

    # 构建risk_model日志
    @staticmethod
    def _construct_risk_model_mlog(update, timestamp, msg):
        if msg is not None:
            risk_model_debug = '{}'
            for e in msg.entries:
                i = e.data.find('risk_model_debug')
                if i >= 0:
                    str_len = len('risk_model_debug')
                    risk_model_debug = e.data[i + str_len + len("][json_str]["):len(e.data) - 1]
                    continue
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/risk_model/log"
                ],
                "values": {
                    "strings": [risk_model_debug]
                }
            })

    # 构建prediction日志
    def _construct_prediction_log(self, update, timestamp, msg):
        if msg is not None:
            for entry in msg.entries:
                # 根据关键字去取
                if 'ATP1' in entry.data:
                    ATP1_str = utils.get_data_from_json_common(entry, 'ATP1')
                    if len(ATP1_str) != 0:
                        self._prediction_log.update(json.loads(ATP1_str))
                elif 'ATP2' in entry.data:
                    ATP2_str = utils.get_data_from_json_common(entry, 'ATP2')
                    if len(ATP2_str) != 0:
                        self._prediction_log.update(json.loads(ATP2_str))
                elif 'VERSION' in entry.data and 'version' not in self._prediction_log.keys():
                    self._prediction_log.update({'version': entry.data.split('[VERSION]')[-1]})
                elif 'RUN MODEL' in entry.data:
                    self._prediction_log.update({'run model': entry.data.split('RUN MODEL')[-1]})
            if self._prediction_log:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/info/prediction/log"
                    ],
                    "values": {
                        "strings": [json.dumps(self._prediction_log)]
                    }
                })

    # 构建车轮相关信息
    @staticmethod
    def _construct_wheel_report_log(update, timestamp, msg):
        if msg is not None:
            tmp_wheel_report_log = {
                'wheel_speed.front_left': msg.wheel_speed_report.wheel_speed_report_data.front_left,
                'wheel_speed.front_right': msg.wheel_speed_report.wheel_speed_report_data.front_right,
                'wheel_speed.rear_left': msg.wheel_speed_report.wheel_speed_report_data.rear_left,
                'wheel_speed.rear_right': msg.wheel_speed_report.wheel_speed_report_data.rear_right,
                'wheel_speed.front_left_mps': msg.wheel_speed_report.wheel_speed_report_data.front_left_mps,
                'wheel_speed.front_right_mps': msg.wheel_speed_report.wheel_speed_report_data.front_right_mps,
                'wheel_speed.rear_left_mps': msg.wheel_speed_report.wheel_speed_report_data.rear_left_mps,
                'wheel_speed.rear_right_mps': msg.wheel_speed_report.wheel_speed_report_data.rear_right_mps,
                'wheel_angle.front_left': msg.wheel_angle_report.wheel_angle_report_data.front_left,
                'wheel_angle.front_right': msg.wheel_angle_report.wheel_angle_report_data.front_right,
                'wheel_angle.rear_left': msg.wheel_angle_report.wheel_angle_report_data.rear_left,
                'wheel_angle.rear_right': msg.wheel_angle_report.wheel_angle_report_data.rear_right
            }
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/vehicle/wheel_report_log"
                ],
                "values": {
                    "strings": [json.dumps(tmp_wheel_report_log)]
                }
            })

    # 构建controller相关信息
    def _construct_controller_log(self):
        tmp_controller_log = {
        }
        velocity_target_key = '[velocity_target_]'
        velocity_target_len = len(velocity_target_key)
        station_error_key = '[station_error]'
        station_error_len = len(station_error_key)

        # 通用处理
        acceleration_key = '[acceleration]'
        acceleration_len = len(acceleration_key)
        jerk_factor_key = '[jerk_factor]'
        jerk_factor_len = len(jerk_factor_key)
        lat_error_key = '[lat_error]'
        lat_error_len = len(lat_error_key)
        phi_error_key = '[phi_error]'
        phi_error_len = len(phi_error_key)
        anglesteerdes_key = '[anglesteerdes]'
        anglesteerdes_len = len(anglesteerdes_key)
        key_dict = {
            '[/lonctrl][acceleration]': {
                'key': acceleration_key,
                'len': acceleration_len
            },
            '[/lonctrl][jerk_factor]': {
                'key': jerk_factor_key,
                'len': jerk_factor_len
            },
            '[/mpc][lat_error]': {
                'key': lat_error_key,
                'len': lat_error_len
            },
            '[/mpc][phi_error]': {
                'key': phi_error_key,
                'len': phi_error_len
            },
            '[/mpc][anglesteerdes]': {
                'key': anglesteerdes_key,
                'len': anglesteerdes_len
            }
        }

        if self._controller_log_msg is not None:
            for e in self._controller_log_msg.entries:
                if velocity_target_key not in tmp_controller_log:
                    i = e.data.find(velocity_target_key)
                    if i >= 0:
                        # value = e.data[i + velocity_target_len + 1:(len(e.data) - 1)]
                        tmp_data = e.data[i - 1:len(e.data)]
                        tmp = tmp_data.replace("[", " ").replace("]", " ").strip(" ").split("  ")
                        value = tmp[-1]
                        tmp_controller_log[velocity_target_key] = value
                        continue
                if '[/lonctrl][station_error]' not in tmp_controller_log:
                    i = e.data.find(station_error_key)
                    if i >= 0 and e.data.find('[/lonctrl]') > 0:
                        start = e.data.rfind('[')
                        value = e.data[start + 1:(len(e.data) - 1)]
                        tmp_controller_log['[/lonctrl][station_error]'] = value
                        continue
                for k in key_dict:
                    if k not in tmp_controller_log:
                        i = e.data.find(key_dict[k]['key'])
                        if i >= 0:
                            start = e.data.rfind('[')
                            value = e.data[start + 1:(len(e.data) - 1)]
                            tmp_controller_log[k] = value
                            break
                i = e.data.find('ControlLviz')
                if i > 0:
                    tmp_data = e.data[i - 1:len(e.data)]
                    tmp = tmp_data.replace("[", " ").replace("]", " ").strip(" ").split("  ")
                    key = tmp[-2]
                    value = tmp[-1]
                    tmp_controller_log[key] = value
        if len(tmp_controller_log) > 0:
            if 'state_machine' in tmp_controller_log.keys():
                self._state_machine = tmp_controller_log['state_machine']
            self._controller_log = json.dumps(tmp_controller_log)

    # 构建转向信号信息
    def _construct_turn_signal(self, update, timestamp, msg):
        if msg is not None:
            if msg.turn_signal_command is not None:
                if msg.turn_signal_command.turn_signal_data.value == 1:
                    self._turn_signal = 'left'
                elif msg.turn_signal_command.turn_signal_data.value == 2:
                    self._turn_signal = 'right'
                elif msg.turn_signal_command.turn_signal_data.value == 3:
                    self._turn_signal = 'both'
                else:
                    self._turn_signal = 'none'
        elif self._lc_request != 'unknown':
            self._turn_signal = self._lc_request

        update['time_series'].append({
            "timestamp": timestamp,
            "streams": [
                "/vehicle/turn_signal"
            ],
            "values": {
                "strings": [self._turn_signal]
            }
        })

    # 构建规划graph相关信息
    def _construct_plan_custom(self, line_group):
        custom_lines = []
        for line in line_group['polylines']:
            if line['vertices'] is not None:
                polyline_vertices = []
                pre_polyline_vertice = None
                for p in line['vertices']:
                    r = self._transfer2relative_offset(p['point_x'], p['point_y'], self._pose['x'], self._pose['y'],
                                                       self._pose['yaw_new'])
                    if math.isinf(r['x']) or math.isinf(r['y']):
                        continue
                    if pre_polyline_vertice is not None and round(
                            math.hypot(pre_polyline_vertice['x'] - r['x'], pre_polyline_vertice['y'] - r['y']),
                            self._ROUND_NUMBER) <= self._POINT_SPACE_THRESHOLD:
                        continue
                    pre_polyline_vertice = {
                        'x': r['x'],
                        'y': r['y']
                    }
                    polyline_vertices.extend([r['x'], r['y'], 0])
                if len(polyline_vertices) / 3 > 1:
                    custom_lines.append({
                        'vertices': polyline_vertices,
                        "base": {
                            "style": {
                                "stroke_color": line['stroke_color'],
                                "stroke_width": line['stroke_width']
                            }
                        }
                    })
        return custom_lines

    # 构建graph中line的样式
    @staticmethod
    def _construct_line_style(line_name, fill_color, line):
        return {
            'line_name': line_name,
            'fill_color': fill_color,
            'line_color': fill_color,
            'line_width': '1.0',
            'point_color': fill_color,
            'point_radius': '0.5',
            'line': line
        }

    # num映射到16进制颜色格式
    @staticmethod
    def _num_to_hex_color(val, max_val=3):
        i = (val * 255 / max_val)
        RGB = [round(math.sin(0.024 * i + 0) * 127 + 128),
               round(math.sin(0.024 * i + 2) * 127 + 128),
               round(math.sin(0.024 * i + 4) * 127 + 128)]
        color = '#'
        for j in RGB:
            num = int(j)
            # 将R、G、B分别转化为16进制拼接转换并大写
            color += str(hex(num))[-2:].replace('x', '0').upper()
        return color

    # 构建风险模型log
    def _construct_risk_model_log(self, update, timestamp, msg, streams):
        if msg is not None:
            log_json = {
            }
            if msg.risk_level >= len(self._RISK_LEVEL_MAP):
                risk_level = str(msg.risk_level)
            else:
                risk_level = self._RISK_LEVEL_MAP[msg.risk_level]
            risky_blind_spots = []
            if len(msg.risky_blind_spots) > 0:
                for spot in msg.risky_blind_spots:
                    risky_blind_spots.append(spot.object_id)
            log_json['risk_cause'] = msg.risk_cause
            log_json['risk_level'] = risk_level
            log_json['risk_level_ori'] = msg.risk_level
            log_json['object_id'] = msg.object_id
            log_json['area_type'] = msg.area_type
            log_json['area_distance'] = msg.area_distance
            log_json['risky_blind_spots'] = risky_blind_spots
            # 添加风险障碍物id
            self._risky_objects_id.append(msg.object_id)
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    f"/info{streams}"
                ],
                "values": {
                    "strings": [json.dumps(log_json)]
                }
            })

    # 构建定位相关信息
    def _construct_pose_relative(self, update, timestamp, bag):
        if self._pose is not None:
            update["poses"] = self._construct_pose(timestamp)
            update["time_series"].append(self._construct_acc_vel(timestamp))
            if self._live:
                ego_pose_topic = self._const.ego_pose_topic  # 实时版定位仍为原定位 /mla/egopose
            else:
                ego_pose_topic = self.get_topic_name_from_priority(self._const.ego_pose_topic_priority,
                                                                   bag.get_type_and_topic_info().topics.keys())
            point = self._construct_pose_point(ego_pose_topic, bag)
            update['primitives']['/vehicle/pose_point'] = point
            common_point = self._construct_pose_point(self._const.ego_pose_topic, bag)
            update['primitives']['/vehicle/common_pose_point'] = common_point

    # 构建规划相关信息
    def _construct_plan_relative(self, update, timestamp, msg):
        if msg is not None and self._pose is not None:
            planning_point, planning_polygons = self._construct_plan_points()
            update['primitives']['/vehicle/planning_point'] = planning_point
            update['primitives']["/vehicle/planning_polygons"] = planning_polygons
            polyline, curvature = self._construct_plan()
            update['primitives']["/vehicle/planning"] = polyline
            # 更新plan轨迹曲率图数据
            if len(curvature) != 0:
                self._curvature_graph_info['line_seq_msg'] = [
                    self._construct_line_style('trajectory_curvature', '#6495ED', curvature)]
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/graph/trajectory/curvature_graph"
                ],
                "values": {
                    "strings": [json.dumps(self._curvature_graph_info)]
                }
            })

    # 构建交通信号灯相关信息
    def _construct_traffic_light_relative(self, update, timestamp, msg):
        if msg is not None:
            self._construct_traffic_light(msg)
            update['time_series'].extend([
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/vehicle/traffic_light_left"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['left']['color']
                        ]
                    }
                },
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/inner/vehicle/traffic_light_left/count_number"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['left']['count_number']
                        ]
                    }
                },
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/vehicle/traffic_light_right"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['right']['color']
                        ]
                    }
                },
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/inner/vehicle/traffic_light_right/count_number"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['right']['count_number']
                        ]
                    }
                },
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/vehicle/traffic_light_middle"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['middle']['color']
                        ]
                    }
                },
                {
                    "timestamp": timestamp,
                    "streams": [
                        "/inner/vehicle/traffic_light_middle/count_number"
                    ],
                    "values": {
                        "strings": [
                            self._traffic_light_info['middle']['count_number']
                        ]
                    }
                }
            ])

    # 构建camera相关信息
    def _construct_camera(self, update, topic, msg):
        if msg is not None:
            stream = f'/camera{topic}'
            # front、left、right、rear摄像头名称保持统一
            for camera_flag in ['camera_front_wide', 'camera_front_far', 'camera_left_fisheye', 'camera_right_fisheye',
                                'camera_rear_fisheye']:
                if camera_flag in topic:
                    stream = f'/camera/sensor/{camera_flag}/image_desensitized/compressed'
                    break
            if "video" in topic and msg.format == 'h264':
                self.set_video_av_dict(f'/camera{topic}')
                data = self._analysis_img(topic, msg)
                if data is not None:
                    update["primitives"][stream] = {
                        'images': [
                            {
                                'data': data
                            }
                        ]
                    }
            elif "video" in topic and msg.format == 'h265':
                data = self._construct_img_h265(topic, msg)
                if data is not None:
                    update["primitives"][stream] = {
                        'images': [
                            {
                                'data': data
                            }
                        ]
                    }
            else:
                update["primitives"][stream] = {
                    'images': [
                        {
                            'data': self._construct_img(msg)
                        }
                    ]
                }

    # 构建plan log相关信息
    def _construct_plan_log_relative(self, update, timestamp, msg, is_np):
        if msg is not None:
            if is_np:
                key = 'plan'
                self._plan_vec_avoid_obs_id = []
                self._obs_static_info = ''
                self._obs_static_info_fusion = ''
                self._obs_static_info_predition = ''
                self._plan_decision_test_info = ''
                self._lon_st_graph_info = ''
                self._plan_ic_target_gap_obs = []
            else:
                key = 'np_plan'
                self._np_plan_vec_avoid_obs_id = []
                self._np_plan_decision_test_info = ''
                self._np_lon_st_graph_info = ''
                self._np_plan_ic_target_gap_obs = []
            plan_decision_info, lateral_decision_debug, planning_hmi_info, map_planning_info, prediction_object_info, plan_acc_log, plan_data_mining_log, ego_pose_output = self._construct_plan_log(
                msg, is_np)
            if not plan_acc_log == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/acc_log"
                    ],
                    "values": {
                        "strings": [plan_acc_log]
                    }
                })
            if not plan_decision_info == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/lateral_decision"
                    ],
                    "values": {
                        "strings": [plan_decision_info]
                    }
                })
            if not lateral_decision_debug == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/lateral_decision_debug"
                    ],
                    "values": {
                        "strings": [lateral_decision_debug]
                    }
                })
            if not planning_hmi_info == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/hmi"
                    ],
                    "values": {
                        "strings": [planning_hmi_info]
                    }
                })
            if (not map_planning_info == '' or not self._online_checker_info == '') and is_np:
                if not self._online_checker_info == '':
                    if map_planning_info == '':
                        map_planning_info = json.dumps(
                            {'onlinechecker': self._online_checker_info.split('OnLineChecker ')[-1]})
                    else:
                        temporary_dict = json.loads(map_planning_info, strict=False)
                        temporary_dict.update({'onlinechecker': self._online_checker_info.split('OnLineChecker ')[-1]})
                        map_planning_info = json.dumps(temporary_dict)
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/map_planning"
                    ],
                    "values": {
                        "strings": [map_planning_info]
                    }
                })
            if not map_planning_info == '' and not is_np:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/map_planning"
                    ],
                    "values": {
                        "strings": [map_planning_info]
                    }
                })
            if not prediction_object_info == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/prediction_object"
                    ],
                    "values": {
                        "strings": [prediction_object_info]
                    }
                })
            if not plan_data_mining_log == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        f"/info/{key}/data_mining"
                    ],
                    "values": {
                        "strings": [plan_data_mining_log]
                    }
                })

    # 构建底盘相关信息
    @staticmethod
    def _construct_chassis_report(update, timestamp, msg):
        if msg is not None:
            if msg.steering_report.available == 1:
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/vehicle/steering_wheel"
                    ],
                    "values": {
                        "doubles": [
                            msg.steering_report.steering_report_data.steering_wheel_angle_report
                        ]
                    }
                })
            tmp_chassis_report_log = {
                'brake_report.pedal_input': getattr(msg.brake_report.brake_report_data, 'pedal_input', None),
                'brake_report.brake_command': getattr(msg.brake_report.brake_report_data, 'brake_command', None),
                'brake_report.brake_output': getattr(msg.brake_report.brake_report_data, 'brake_output', None),
                'brake_info_report.acc_on_wheel': getattr(msg.brake_info_report.brake_info_report_data,
                                                          'accleration_on_wheel', None),
                'gear_report.gear_report_data.current_state': getattr(msg.gear_report.gear_report_data.current_state,
                                                                      'value', None),
                'throttle_report.pedal_input': getattr(msg.throttle_report.throttle_report_data, 'pedal_input', None),
                'throttle_report.command': getattr(msg.throttle_report.throttle_report_data, 'command', None),
                'throttle_report.throttle_output': getattr(msg.throttle_report.throttle_report_data, 'throttle_output',
                                                           None),
                'throttle_info_report.output_shaft_rpm': getattr(msg.throttle_info_report.throttle_info_report_data,
                                                                 'output_shaft_rpm', None),
                'throttle_info_report.throttle_pedal_percent': getattr(
                    msg.throttle_info_report.throttle_info_report_data, 'throttle_pedal_percent', None),
                'throttle_info_report.throttle_pedal_rate': getattr(msg.throttle_info_report.throttle_info_report_data,
                                                                    'throttle_pedal_rate', None),
                'throttle_info_report.vehicle_speed_average': getattr(
                    msg.throttle_info_report.throttle_info_report_data, 'vehicle_speed_average', None),
                'steering_report.steering_cmd': getattr(msg.steering_report.steering_report_data, 'steering_cmd', None),
                'steering_report.steering_follow_rate': getattr(msg.steering_report.steering_report_data,
                                                                'steering_follow_rate', None),
                'steering_report.steering_wheel_angle_report': getattr(msg.steering_report.steering_report_data,
                                                                       'steering_wheel_angle_report', None),
                'steering_report.steering_wheel_angle_report_to_degree': math.degrees(
                    getattr(msg.steering_report.steering_report_data, 'steering_wheel_angle_report', 0)),
                'steering_report.steering_wheel_torque_report': getattr(msg.steering_report.steering_report_data,
                                                                        'steering_wheel_torque_report', None),
            }
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/vehicle/chassis_report_log"
                ],
                "values": {
                    "strings": [json.dumps(tmp_chassis_report_log)]
                }
            })

    # 构建controller log相关信息
    def _construct_controller_log_relative(self, update, timestamp, msg):
        if msg is not None:
            if not self._live:
                self._controller_log = ''
                self._construct_controller_log()
            if not self._controller_log == '':
                update['time_series'].append({
                    "timestamp": timestamp,
                    "streams": [
                        "/info/controller/log"
                    ],
                    "values": {
                        "strings": [self._controller_log]
                    }
                })

    # 全量显示msg数据
    @staticmethod
    def _construct_complete_info(update, timestamp, msg, streams):
        if msg is not None:
            info = {}
            try:
                info = message_converter.convert_ros_message_to_dictionary(msg)
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    streams
                ],
                "values": {
                    "strings": [simplejson.dumps(info, ignore_nan=True)]
                }
            })

    # 构建每个topic对齐基准topic的时间戳信息
    def _construct_topic_timestamp(self, update, timestamp):
        if self._topic_timestamp is not None:
            update['time_series'].append({
                "timestamp": timestamp,
                "streams": [
                    "/info/topic/timestamp"
                ],
                "values": {
                    "strings": [json.dumps(self._topic_timestamp)]
                }
            })

    # 计算顶点的最小距离
    def _calculate_min_distance(self, list1, list2):
        min_dis_linear = float('inf')
        min_dis_info = {'x': float('inf'), 'y': float('inf'), 'min_dis_x': float('inf'), 'min_dis_y': float('inf')}
        for p1, p2 in itertools.product(list1, list2):
            if abs(p1[0] - p2[0]) < min_dis_info['min_dis_x']:
                min_dis_info['min_dis_x'] = abs(p1[0] - p2[0])
                min_dis_info['x'] = p1[0] - p2[0]
            if abs(p1[1] - p2[1]) < min_dis_info['min_dis_y']:
                min_dis_info['min_dis_y'] = abs(p1[1] - p2[1])
                min_dis_info['y'] = p1[1] - p2[1]
            dis_linear = round(math.hypot(p1[0] - p2[0], p1[1] - p2[1]), self._ROUND_NUMBER)
            min_dis_linear = min(min_dis_linear, dis_linear)
        return min_dis_linear, min_dis_info

    # 计算直线与圆的交点坐标
    @staticmethod
    def _intersection_point(k, r):
        x = r / math.sqrt(1 + k ** 2)
        y = k * x
        # 摄像头相对后轴中心坐标 x:1.58m y:0m
        return [x + 1.58 - 3, y, 0]

    # 构建fusion车位信息
    @staticmethod
    def _construct_fusion_parking_slot_local(update, msg):
        if msg is not None:
            bbox = []
            name_dict = {
                0: 'Vertical',
                1: 'Vertical',
                2: 'Parallel',
                3: 'Parallel',
                4: 'Inclined',
                5: 'Inclined'
            }
            texts = []
            try:
                for parking_slot_data in msg.parking_slot.parking_slot_data:
                    vertices_bbox = []
                    count = 0
                    charge_property = parking_slot_data.charge_property
                    if charge_property in name_dict.keys():
                        type_name = name_dict[charge_property]
                    else:
                        type_name = 'Unknown'
                    for point in parking_slot_data.points_fusion:
                        # 已经是相对位置了直接用
                        if count >= 4:
                            continue
                        vertices_bbox.extend([point.x, point.y, 0])
                        count = count + 1
                    bbox.append({
                        # "base": base_info,
                        "vertices": vertices_bbox
                    })
                    if len(vertices_bbox) >= 12:
                        x = (vertices_bbox[0] + vertices_bbox[3] + vertices_bbox[6] + vertices_bbox[9]) / 4
                        y = (vertices_bbox[1] + vertices_bbox[4] + vertices_bbox[7] + vertices_bbox[10]) / 4
                        # 取第二个点作为text
                        texts.append({
                            "position": [
                                x,
                                y,
                                0
                            ],
                            "text": f"{type_name}"
                        })
            except Exception as e:
                traceback.print_exc()
                print(f"error：{e}")
            update['primitives']["/pas/fusion_parking_slot_local"] = {
                "polygons": bbox
            }
            update['primitives']["/pas/fusion_parking_slot_local/label"] = {
                "texts": texts
            }

    def _construct_apa_planning(self, timestamp, update, msg):
        circles = []
        if msg is not None:
            for point in msg.trajectory_info[0].trajectory_points:
                circles.append({'center': [point.x_veh, point.y_veh, 0]})
            self._construct_complete_info(update, timestamp, msg, f'/info/apa_planning')
        update['primitives']['/vehicle/apa_planning_point'] = {
            "circles": circles
        }
