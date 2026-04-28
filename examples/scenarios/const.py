class Const(object):
    def __init__(self):
        # 要解析的topic及其在解析函数中对应的msg名字
        self.align_topic_dict = {
            # egopose相关的topic
            '/mla/egopose': 'common_ego_pose_msg',
            '/msim/mla/egopose': 'msim_pose_msg',
            '/msim_ego/mla/egopose': 'msim_pose_location_msg',
            # mlog相关的topic
            '/mlog/logs/planning': 'plan_log_msg',
            '/mlog/logs/np_planning': 'np_plan_log_msg',
            '/mlog/logs/controller': 'controller_log_msg',
            '/mlog/logs/risk_model': 'risk_model_mlog_msg',
            # perception相关的topic
            '/perception/vision/lane': 'perception_vision_lane_msg',
            '/perception/fusion/lane_lts': 'perception_fusion_lane_msg',
            '/perception/fusion/object_new': 'perception_new_msg',
            #视觉真值车道线
            '/perception/vision/lane/ground_truth': 'truth_vision_msg',
            #视觉真值车道中心线
            '/perception/fusion/object/ground_truth': 'perception_truth_msg',
            '/perception/vision/object': 'perception_vision_object_msg',
            '/perception/vision/objects_tracking': 'objects_tracking_msg',
            '/perception/lidar/object': 'perception_lidar_msg',
            '/perception/lidar/road_edge': 'road_edge_msg',
            '/perception/fusion/parking_slot': 'perception_parking_slot_msg',
            # radar相关的topic
            '/perception/radar/result_front': 'perception_radar_result_front_msg',
            '/perception/radar/result_lc': 'perception_radar_result_lc_msg',
            '/perception/radar/result_lr': 'perception_radar_result_lr_msg',
            '/perception/radar/result_rc': 'perception_radar_result_rc_msg',
            '/perception/radar/result_rr': 'perception_radar_result_rr_msg',
            # msd相关的topic
            '/msd/control/mpc_traj': 'mpc_traj_msg',
            '/msd/function_module_status': 'module_status_msg',
            '/msd/endpoint/control_command': 'control_command_msg',
            # sensor相关的topic
            '/sensor/gnss_rtk': 'gnss_rtk_msg',
            '/sensor/imu': 'imu_msg',
            # 其他
            '/datacollector/state_machine_sminfo': 'state_machine_sminfo_msg',
            '/np_planning/info': 'np_planning_info_msg',
            '/vehicle/chassis_report': 'chassis_report_msg',
            '/vehicle/wheel_report': 'wheel_report_msg',
            '/msim_ego/perception/vision/lane': 'msim_ego_lane_msg',
            '/sensor/lidar/multi_scan': 'multi_scan_msg',
            '/planning': 'apa_planning_msg',
        }
        # 需要显示全量信息的topic
        self.complete_info_align_topic_dict = {
            '/perception/vision/localization/sign_pole_lane': 'perception_vision_localization_sign_pole_lane',
            '/vehicle/body_report': 'body_report_msg',
            '/worldmodel/traffic_light': 'traffic_light_msg',
            '/byd/adas/in_perception': 'adas_in_perception_msg',
            '/byd/adas/in_perception_orin': 'adas_in_perception_orin_msg',
            '/byd/adas/in_rte': 'adas_in_rte_msg',
            '/byd/adas/in_rte_orin': 'adas_in_rte_orin_msg',
            '/byd/adas/out_rte': 'adas_out_rte_msg',
            '/byd/adas/out_rte_orin': 'adas_out_rte_orin_msg',
        }
        self.ego_pose_topic = '/mla/egopose'
        self.module_status_topic = '/msd/function_module_status'
        self.plan_log_topic = '/mlog/logs/planning'
        self.np_plan_log_topic = '/mlog/logs/np_planning'
        self.msim_pose_topic = '/msim/mla/egopose'
        self.wheel_report_topic = '/vehicle/wheel_report'
        self.controller_log_topic = '/mlog/logs/controller'
        self.config_topic = '/param_aggregator/config'
        self.risk_model_mlog = '/mlog/logs/risk_model'
        self.navi_100c_topic = '/sensor/navi_100c'
        self.state_machine_sminfo_topic = '/datacollector/state_machine_sminfo'
        self.apa_planning_topic = '/planning'
        self.plan_topic = '/msd/planning/plan'
        self.perception_topic = [
            '/perception/fusion/object',
            '/perception/fusion/object_out',
        ]
        self.prediction_commom_topic = '/msd/prediction/prediction_result'
        self.chassis_report_topic = '/vehicle/chassis_report'
        self.perception_vision_lane = '/perception/vision/lane'
        self.traffic_light_online = '/worldmodel/traffic_light'
        # 定位模块算法仿真车
        self.msim_pose_location_topic = '/msim_ego/mla/egopose'

        # 摄像头topic
        self.camera_front_topic_priority = [
            '/sensor/camera_front_wide/image_raw/compressed',
            '/sensor/camera_front_wide/image_desensitized/compressed',
            '/sensor/camera_front_wide/cylinder/image_raw/compressed',
            '/sensor/camera_front_wide/cylinder/image_desensitized/compressed',
            '/sensor/camera_front_wide/video',
            '/sensor/camera_front_fisheye/image_raw/compressed',
            '/sensor/camera_front_fisheye/image_desensitized/compressed',
            '/sensor/camera_front_fisheye/cylinder/image_desensitized/compressed',
            '/sensor/camera_front_fisheye/video',
            '/sensor/camera_front_12mm/video',
        ]
        self.camera_front_topic_priority2 = [
            '/sensor/camera_front_far/image_raw/compressed',
            '/sensor/camera_front_far/image_desensitized/compressed',
            '/sensor/camera_front_far/cylinder/image_raw/compressed',
            '/sensor/camera_front_far/cylinder/image_desensitized/compressed',
            '/sensor/camera_front_far/video',
            '/sensor/camera_front_wide/image_raw/compressed',
            '/sensor/camera_front_wide/image_desensitized/compressed',
            '/sensor/camera_front_wide/cylinder/image_desensitized/compressed',
            '/sensor/camera_front_wide/video',
        ]
        self.camera_left_topic_priority = [
            '/sensor/camera_left_fisheye/image_raw/compressed',
            '/sensor/camera_left_fisheye/image_desensitized/compressed',
            '/sensor/camera_left_fisheye/cylinder/image_raw/compressed',
            '/sensor/camera_left_fisheye/cylinder/image_desensitized/compressed',
            '/sensor/camera_left_fisheye/video',
            '/sensor/camera_left_front/image_raw/compressed',
            '/sensor/camera_left_front/image_desensitized/compressed',
            '/sensor/camera_left_front/cylinder/image_desensitized/compressed',
            '/sensor/camera_left_front/video',
            '/sensor/camera_left_rear/image_raw/compressed',
            '/sensor/camera_left_rear/image_desensitized/compressed',
            '/sensor/camera_left_rear/cylinder/image_desensitized/compressed',
            '/sensor/camera_left_rear/video'
        ]
        self.camera_right_topic_priority = [
            '/sensor/camera_right_fisheye/image_raw/compressed',
            '/sensor/camera_right_fisheye/image_desensitized/compressed',
            '/sensor/camera_right_fisheye/cylinder/image_raw/compressed',
            '/sensor/camera_right_fisheye/cylinder/image_desensitized/compressed',
            '/sensor/camera_right_fisheye/video',
            '/sensor/camera_right_front/image_raw/compressed',
            '/sensor/camera_right_front/image_desensitized/compressed',
            '/sensor/camera_right_front/cylinder/image_desensitized/compressed',
            '/sensor/camera_right_front/video',
            '/sensor/camera_right_rear/image_raw/compressed',
            '/sensor/camera_right_rear/image_desensitized/compressed',
            '/sensor/camera_right_rear/cylinder/image_desensitized/compressed',
            '/sensor/camera_right_rear/video'
        ]
        self.camera_front_far_topic_priority = [
            '/sensor/camera_front_far/image_raw/compressed',
            '/sensor/camera_front_far/image_desensitized/compressed',
            '/sensor/camera_front_far/cylinder/image_raw/compressed',
            '/sensor/camera_front_far/cylinder/image_desensitized/compressed',
            '/sensor/camera_front_far/video',
            '/sensor/camera_front_6mm/video',
        ]
        self.traffic_light_topic_priority = [
            '/traffic_light_decision',
            '/worldmodel/traffic_light',
            '/perception/vision/fusion/traffic_light',
            '/perception/traffic_light_out',
        ]
        self.worldmodel_topic_priority = [
            '/worldmodel_msgs/PredictionResul',
            '/worldmodel/processed_map',
            '/worldmodel/opendrive_kit_map',
        ]
        #规划轨迹点曲率图
        self.planning_topic_priority = [
            '/msd/planning/plan',
            '/msd/planning/cp'
        ]
        self.lidar_road_edge_topic_priority = [
            # 顶部激光雷达结果
            '/perception/lidar_perception_info',
            '/mb/perception/lidar/road_edge'
        ]
        self.navi_topic_priority = [
            '/navigation/info',
            '/sensor/navi',
            '/mb/sensor/navi'
        ]
        self.risk_model_topic_priority = [
            '/risk_model/risk_model',
            '/hermes/risk_model/risk'
        ]
        self.odd_detection_topic_priority = [
            '/odd_detection/result',
            '/datacollector/odd_detection'
        ]
        self.driver_behavior_topic_priority = [
            '/driver_behavior/driver_behavior_info',
            '/datacollector/driver_behavior'
        ]
        #预测线、点及预测polygon
        self.msd_prediction_topic_priority = [
            '/msd/prediction/prediction_result_common',
            '/msd/prediction/prediction_result',
            '/msd/prediction/prediction_result_auto',
            '/msd/prediction/prediction_result_out'
        ]
        self.prediction_log_topic_priority = [
            '/mlog/logs/prediction_common',
            '/mlog/logs/prediction'
        ]
        self.state_machine_topic_priority = [
            '/comadpter/vehicleinfo2statemachine',
            '/VehicleInfo2StateMachine'
        ]
        self.planning_to_statemachine_topic_priority = [
            '/cpapa_planning/to_statemachine',
            '/msd/planning_ap_info/planning_to_statemachine'
        ]
        # egopose优先级
        self.ego_pose_topic_priority = [
            '/lad/mla/egopose',
            '/mla/egopose'
        ]

        self.ground_line_topic_priority = [
            '/lad/parking/perception/groundline_result',
            '/perception/ground_line'
        ]
        # 障碍物真实轨迹(未来50个点)
        self.perception_topic_priority = [
            '/lad/parking/perception/object_result',
            '/perception/fusion/object',
            '/perception/fusion/object_out',
        ]

        self.adas_topic = [
            '/adas/ctrl'
        ]

        self.full_data_topic = [
            '/datacollector/state_machine_sminfo'
        ]

        self.camera_rear_fisheye_topic_priority = [
            '/sensor/camera_rear_fisheye/image_raw/compressed',
            '/sensor/camera_rear_fisheye/image_desensitized/compressed',
            '/sensor/camera_rear_fisheye/cylinder/image_raw/compressed',
            '/sensor/camera_rear_fisheye/cylinder/image_desensitized/compressed',
            '/sensor/camera_rear_fisheye/video',
            '/sensor/camera_rear_mid/image_raw/compressed',
            '/sensor/camera_rear_mid/image_desensitized/compressed',
            '/sensor/camera_rear_mid/cylinder/image_desensitized/compressed',
            '/sensor/camera_rear_mid/video'
        ]

        self.camera_right_rear_topic_priority = [
            '/sensor/camera_right_rear/video'
        ]

        self.camera_left_rear_topic_priority = [
            '/sensor/camera_left_rear/video'
        ]
