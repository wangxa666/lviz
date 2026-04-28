LVIZstream-topic对应关系表
说明
包含lviz 界面info、stream、chart等展示信息解释及其对应的topic名称，供查询
1. Info
1.1 /info/plan/acc_log
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为longitudinal_planning_debug的信息
1.2 /info/prediction/log
•Topic: /mlog/logs/prediction
•解释: 预测日志信息
1.3 /info/plan/lateral_decision
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为lateral_decision_info的信息
1.4 /info/plan/hmi
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为planning_hmi_info的信息
1.5 /info/plan/lateral_decision_debug
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为lateral_decision_debug的信息
1.6 /info/plan/map_planning
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为map_planning_info的信息
1.7 /info/plan/prediction_object
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为prediction_object_info的信息
1.8 /info/plan/data_mining
•Topic: /mlog/logs/planning
•解释：规划日志中关键字为data_mining_info的信息
1.9 /info/risk_model/log
•Topic: /mlog/logs/risk_model
•解释：风险模型日志中关键字为risk_model_debug的信息
1.10 /info/vehicle/pose_log
•Topic:  /lad/mla/egopose,/mla/egopose(按照此优先级取)
•解释：自车相关信息
1.11 /info/vehicle/msim_pose_log
•Topic: /msim/mla/egopose
•解释：定位仿真车相关信息
1.12 /info/vehicle/msim_pose_location_log
•Topic: /msim_ego/mla/egopose
•解释：规划仿真车相关信息
1.13 /info/vehicle/chassis_report_log
•Topic: /vehicle/chassis_report
•解释：底盘相关信息
1.14 /info/vehicle/wheel_report_log
•Topic: /vehicle/wheel_report
•解释：车轮相关信息
1.15 /info/datacollector/driver_behavior
•Topic: /datacollector/driver_behavior
•解释:  /datacollector/driver_behavior相关信息
1.16 /info/driver_behavior/driver_behavior_info
•Topic: /driver_behavior/driver_behavior_info
•解释:  /driver_behavior/driver_behavior_info相关信息
1.17 /info/topic/timestamp
•Topic: None
•解释: 记录各个topic当前匹配帧的时间戳及ros接收时间戳
1.18 /info/np_planning
•Topic:/np_planning/info
•解释: np_planning相关信息
1.19 /info/adas/state_feedback
•Topic: /adas/state_feedback
•解释: /adas/state_feedback相关信息
1.20 /info/adas/2arbitration
•Topic: /adas/2arbitration
•解释: /adas/2arbitration相关信息
1.21 /info/adas/ctrl
•Topic: /adas/ctrl
•解释: /adas/ctrl相关信息
1.22 /info/broker/setting/state
•Topic: /broker/setting
•解释: /broker/setting相关信息
1.23 /info/gnss/rtk
•Topic: /sensor/gnss_rtk
•解释: gnss_rtk定位信息
1.24 /info/navi
•Topic: /sensor/navi or /mb/sensor/navi
•解释: navi定位信息
1.25 /info/imu
•Topic: /sensor/imu
•解释: imu定位信息
1.26 /info/msd/endpoint/control_command
•Topic: /msd/endpoint/control_command
•解释: /msd/endpoint/control_command相关信息
1.27 /info/e2e_mode
•Topic: /datacollector/state_machine_sminfo
•解释: e2e模式信息
1.28 /info/controller/log
•Topic:/mlog/logs/controller
•解释:  控制日志中关键字为[velocity_target_] 和 ControlLviz对应信息
1.29 /info/state_machine/cpnpinfo
•Topic: /state_machine/cpnpinfo
•解释: /state_machine/cpnpinfo相关信息
1.30 /info/adas_adapter/roadlineperception
•Topic: /adas_adapter/roadlineperception
•解释: /adas_adapter/roadlineperception相关信息
1.31 /info/perception/vision/localization/sign_pole_lane
•Topic: /perception/vision/localization/sign_pole_lane
•解释: 交通标志杆牌相关信息
1.32 /info/vehicle/body_report
•Topic: /vehicle/body_report
•解释: 车身相关信息
1.33 /info/mapfactory/out_of_odddistance
•Topic: /mapfactory/out_of_odddistance
•解释: /mapfactory/out_of_odddistance相关信息
1.34 /info/control_arbitration
•Topic: /control_arbitration
•解释: /control_arbitration相关信息
1.35 /info/map_limit_speed
•Topic: /broker/mapinfo2adas
•解释:  adas_seg_eff_spd_lmt地图限速信息
1.36 /info/comadpter/vehicleinfo2statemachine
•Topic: /comadpter/vehicleinfo2statemachine
•解释:  车辆状态机相关信息
1.37 /info/odd_detection/result
•Topic: /odd_detection/result
•解释:  odd检测结果
1.38 /info/cpapa_planning/to_statemachine
•Topic: /cpapa_planning/to_statemachine
•解释:  cpapa_planning相关信息
1.39 /info/adas/ctrl
•Topic: /adas/ctrl
•解释:  adas ctrl相关信息
1.40 /info/datacollector/state_machine_sminfo
•Topic:/datacollector/state_machine_sminfo
•解释:  state_machine_sminfo相关信息
1.41 /info/worldmodel/traffic_light
•Topic: /worldmodel/traffic_light
•解释:  交通标志灯相关信息
1.42 /info/byd/adas/*
•Topic: 分别来自 '/byd/adas/in_perception'、'/byd/adas/in_perception_orin'、'/byd/adas/in_rte'、 '/byd/adas/in_rte_orin'、'/byd/adas/out_rte'、'/byd/adas/out_rte_orin'
•解释:  byd adas相关信息
2. Stream
2.1 /vehicle_pose
•Topic:   /lad/mla/egopose,/mla/egopose(按照此优先级取)
•解释:  自车定位
2.2 /vehicle_msim_pose
•Topic: /msim/mla/egopose
•解释:  定位仿真车定位
2.3 /vehicle_msim_pose_location
•Topic: /msim_ego/mla/egopose
•解释:  规划仿真车定位
2.4 /vehicle/velocity
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释:  车辆速度，math.sqrt(vx * vx + vy * vy + vz * vz) (单位m/s)
2.5 /vehicle/vmap
•Topic: /driver_behavior/driver_behavior_info or /datacollector/driver_behavior (按照此优先级取)
•解释: 地图限速map_limit_speed
2.6 /vehicle/driverSetCruiseSpeed
•Topic: /driver_behavior/driver_behavior_info or /datacollector/driver_behavior(按照此优先级取)
•解释: 用户设定速度driver_set_cruise_speed
2.7 /vehicle/acceleration-y
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 自车横向加速度，单位由g换算为m/s2
2.8 /vehicle/acceleration-x
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 自车纵向加速度，单位由g换算为m/s2
2.9 /vehicle/planning
•Topic: /msd/planning/plan or /msd/planning/cp (按照此优先级取)
•解释: 车辆规划线
2.10 /vehicle/planning_point
•Topic: /msd/planning/plan or /msd/planning/cp(按照此优先级取)
•解释: 车辆规划点
2.11 /vehicle/planning_polygons
•Topic: /msd/planning/plan or /msd/planning/cp(按照此优先级取)
•解释: 根据车辆规划绘制的polygon
2.12 /vehicle/true_pose_points
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 车辆真实轨迹点
2.13 /vehicle/true_pose_polygons
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 根据车辆真实轨迹绘制的polygon
2.14 /vehicle/pose_point
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 车辆历史2s轨迹点
2.15 /vehicle/common_pose_point
•Topic:   /mla/egopose
•解释: 车辆轨迹点(历史2s)
2.16 /vehicle/gnss_rtk_point
•Topic: /sensor/gnss_rtk
•解释:   gnss_rtk定位点(历史2s)
2.17 /vehicle/navi_point
•Topic: /sensor/navi or /mb/sensor/navi(按照此优先级取)
•解释:   navi定位点(历史2s)
2.18 /vehicle/msim_pose_location_point
•Topic: /msim_ego/mla/egopose
•解释:  规划仿真定位点
2.19 /pointCloud/multi_scan/point
•Topic: None
•解释:  自定义stream，数据来源于点云pcd文件
2.20 /vehicle/reference_line
•Topic:  /worldmodel/processed_map or /worldmodel/opendrive_kit_map(按照此优先级取)
•解释:  算法发出的地图参考线数据
2.21 /vehicle/left_lane_boundary
•Topic: /worldmodel/processed_map or /worldmodel/opendrive_kit_map(按照此优先级取)
•解释:  算法发出的地图左车道边缘线数据
2.22 /vehicle/right_lane_boundary
•Topic: /worldmodel/processed_map or /worldmodel/opendrive_kit_map(按照此优先级取)
•解释:  算法发出的地图右车道边缘线数据
2.23 /vehicle/left_road_edge
•Topic: /worldmodel/processed_map or /worldmodel/opendrive_kit_map(按照此优先级取)
•解释:  算法发出的地图左道路边界线数据
2.24 /vehicle/right_road_edge
•Topic: /worldmodel/processed_map or /worldmodel/opendrive_kit_map(按照此优先级取)
•解释:  算法发出的地图右道路边界线数据
2.25 /vehicle/lidar_road_edge
•Topic: /perception/lidar/road_edge
•解释:  雷达感知道路边界线
2.26 /vehicle/lidar_lane
•Topic: /perception/lidar/road_edge
•解释:  雷达感知车道线
2.27 /vehicle/lidar_center_line
•Topic: /perception/lidar/road_edge
•解释:  雷达感知道路中心线
2.28 /vehicle/fusion_lane
•Topic: /perception/fusion/lane_lts
•解释:  融合感知车道线
2.29 /vehicle/fusion_road_edge
•Topic: /perception/fusion/lane_lts
•解释:  融合感知道路边界线
2.30 /vehicle/fusion_center_line
•Topic: /perception/fusion/lane_lts
•解释:  融合感知道路中心线
2.31 /vehicle/vision_lane
•Topic: /perception/vision/lane
•解释:  视觉感知车道线
2.32 /vehicle/origin_lane_line
•Topic:  /perception/vision/lane
•解释:  原始车道线
2.33 /vehicle/vision_road_edge
•Topic: /perception/vision/lane
•解释:  视觉感知道路边界线
2.34 /vehicle/vision_center_line
•Topic: /perception/vision/lane
•解释:  视觉感知道路中心线
2.35 /vehicle/vision_stop_line
•Topic: /perception/vision/lane
•解释:  视觉感知道路停止线
2.36 /vehicle/true_pose_trajectory
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释:  车辆真实轨迹
2.37 /vehicle/steering_wheel
•解释:  方向盘转角开关
2.38 /vehicle/autonomy_state
•解释:  车辆自动驾驶状态开关
2.39 /vehicle/traffic_light_left
•Topic: /worldmodel/traffic_light or /perception/vision/fusion/traffic_light(按照此优先级取)
•解释:  车辆左转信号开关
2.40 /vehicle/traffic_light_right
•Topic:  /worldmodel/traffic_light or /perception/vision/fusion/traffic_light(按照此优先级取)
•解释:  车辆右转信号开关
2.41 /vehicle/traffic_light_middle
•Topic:  /worldmodel/traffic_light or /perception/vision/fusion/traffic_light(按照此优先级取)
•解释:  车辆直行信号开关
2.42 /vehicle/turn_signal
•解释:  车辆转向信号开关
2.43 /radar/result_front/points、/radar/result_front/label
•Topic: /perception/radar/result_front
•解释:  毫米波雷达点及其object_id
2.44 /radar/result_lc/points、/radar/result_lc/label
•Topic: /perception/radar/result_lc
•解释:  毫米波雷达点及其object_id
2.45 /radar/result_lr/points、/radar/result_lr/label
•Topic: /perception/radar/result_lr
•解释:  毫米波雷达点及其object_id
2.46 /radar/result_rc/points、/radar/result_rc/label
•Topic: /perception/radar/result_rc
•解释:  毫米波雷达点及其object_id
2.47 /radar/result_rr/points、/radar/result_rr/label
•Topic: /perception/radar/result_rr
•解释:  毫米波雷达点及其object_id
2.48 /lidar_obs/objects/polygons
•Topic: /perception/lidar/object/detection
•解释:  雷达检测结果polygon
2.49 /lidar_obs/objects/bbox
•Topic: /perception/lidar/object/detection
•解释:  雷达检测结果bbox
2.50 /lidar_obs/tracking_point
•Topic: /perception/lidar/object/detection
•解释:  雷达检测结果坐标点
2.51 /lidar_obs/label
•Topic: /perception/lidar/object/detection
•解释:  雷达检测结果label信息
2.52 /vision_obs/fusion/objects/polygons
•Topic: /perception/vision/objects_tracking
•解释：视觉跟踪结果(多边形框)
2.53 /vision_obs/fusion/objects/bbox
•Topic: /perception/vision/objects_tracking
•解释：视觉跟踪结果(bbox框)
2.54 /vision_obs/fusion/tracking_point
•Topic: /perception/vision/objects_tracking
•解释：视觉跟踪结果(追踪点)
2.55 /vision_obs/fusion/label
•Topic: /perception/vision/objects_tracking
•解释：视觉跟踪结果(追踪id)
2.56 /vision_obs/objects/bbox
•Topic: /perception/vision/object
•解释：视觉感知结果(bbox框)
2.57 /vision_obs/objects/tracking_point
•Topic: /perception/vision/object
•解释：视觉感知结果(追踪点)
2.58 /tracklets/objects/polygons
•Topic: /perception/fusion/object
•解释：融合感知结果(多边形框)
2.59 /tracklets/objects/bbox
•Topic: /perception/fusion/object
•解释：融合感知结果(bbox框)
2.60 /tracklets/tracking_point
•Topic: /perception/fusion/object
•解释：融合感知结果(追踪点)
2.61 /tracklets/label
•Topic: /perception/fusion/object
•解释：融合感知结果(追踪id)
2.62 /tracklets/common_trajectory1、/tracklets/common_trajectory_points、/tracklets/common_trajectory1_polygons
•Topic:/msd/prediction/prediction_result_common or /msd/prediction/prediction_result(按照此优先级取)
•解释：预测线、点及预测polygon
2.63 /tracklets/true_tracking_trajectory、/tracklets/true_trajectory_points
•Topic: /perception/fusion/object
•解释：障碍物真实轨迹(未来50个点)
2.64 /truth/tracklets_objects
•Topic: /perception/fusion/object/ground_truth
•解释：真值障碍物框
2.65 /truth/tracklets_tracking_point
•Topic: /perception/fusion/object/ground_truth
•解释： 真值障碍物坐标点
2.66 /truth/vision_lane
•Topic: /perception/vision/lane/ground_truth
•解释：视觉真值车道线
2.67 /truth/vision_center_line
•Topic: /perception/vision/lane/ground_truth
•解释：视觉真值车道中心线
2.68 /truth/lidar_rb_lane
•Topic: /perception/lidar_rb/lane/ground_truth
•解释：雷达真值车道线
2.69 /truth/vision_road_edge
•Topic: /perception/vision/lane/ground_truth
•解释：视觉真值道路边界线
2.70 /truth/lidar_rb_road_edge
•Topic: /perception/lidar_rb/lane/ground_truth
•解释：雷达真值道路边界线
2.71 /pas/fusion_parking_slot_local
•Topic: /perception/fusion/parking_slot
•解释：fusion车位bbox
2.72 /pas/fusion_parking_slot_local/label
•Topic: /perception/fusion/parking_slot
•解释：fusion车位label信息
2.73 /controller/mpc_traj
•Topic: /msd/control/mpc_traj
•解释：控制mpc轨迹
2.74 /graph/trajectory/curvature_graph
•Topic:/msd/planning/plan or /msd/planning/cp(按照此优先级取)
•解释：规划轨迹点曲率图
2.75 /graph/obstacle/coordinate_graph
•Topic: /msd/prediction/prediction_result_common or /msd/prediction/prediction_result(按照此优先级取)
•解释：障碍物预测轨迹坐标图
2.76 /graph/obstacle/velocity_graph
•Topic: /msd/prediction/prediction_result_common or /msd/prediction/prediction_result(按照此优先级取)
•解释：障碍物速度图
2.77 /canmera/sensor/camera_.....
•Topic:
￮ 流/sensor/camera_front_wide/image_desensitized/compressed来源于topic(/sensor/camera_front_wide/image_raw/compressed或/sensor/camera_front_wide/cylinder/image_raw/compressed或/sensor/camera_front_wide/image_desensitized/compressed或/sensor/camera_front_wide/video或/sensor/camera_front_wide/cylinder/image_desensitized/compressed)，按照上述优先级选取
￮流/sensor/camera_left_fisheye/image_desensitized/compressed来源于topic(/sensor/camera_left_fisheye/image_raw/compressed或/sensor/camera_left_fisheye/cylinder/image_raw/compressed或/sensor/camera_left_fisheye/image_desensitized/compressed或/sensor/camera_left_fisheye/video或/sensor/camera_left_fisheye/cylinder/image_desensitized/compressed)，按照上述优先级选取
￮流/sensor/camera_right_fisheye/image_desensitized/compressed来源于topic(/sensor/camera_right_fisheye/image_raw/compressed或/sensor/camera_right_fisheye/image_desensitized/compressed或/sensor/camera_right_fisheye/cylinder/image_raw/compressed或/sensor/camera_right_fisheye/video或/sensor/camera_right_fisheye/cylinder/image_desensitized/compressed)，按照上述优先级选取
￮流/sensor/camera_front_far/image_desensitized/compressed来源于topic(/sensor/camera_front_far/image_raw/compressed或/sensor/camera_front_far/cylinder/image_raw/compressed或/sensor/camera_front_far/image_desensitized/compressed或/sensor/camera_front_far/video或/sensor/camera_front_far/cylinder/image_desensitized/compressed)，按照上述优先级选取
￮流/sensor/camera_rear_fisheye/image_desensitized/compressed来源于topic(/sensor/camera_rear_fisheye/image_raw/compressed或/sensor/camera_rear_fisheye/cylinder/image_raw/compressed或/sensor/camera_rear_fisheye/cylinder/image_desensitized/compressed或/sensor/camera_rear_fisheye/video或/sensor/camera_rear_mid/image_raw/compressed或/sensor/camera_rear_mid/image_desensitized/compressed或/sensor/camera_rear_mid/cylinder/image_desensitized/compressed或/sensor/camera_rear_mid/video)，按照上述优先级选取
•解释：摄像头数据
3. Charts
3.1 Acceleration-x
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 自车纵向加速度，单位由g换算为m/s2
3.2 Acceleration-y
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释: 自车横向加速度，单位由g换算为m/s2
3.3 Velocity
•Topic:   /lad/mla/egopose or /mla/egopose (按照此优先级取)
•解释:  车辆速度，math.sqrt(vx * vx + vy * vy + vz * vz) (单位m/s)
4. 其他
4.1 自动驾驶状态
解释: 按照此优先级选择topic判断自动驾驶状态（/datacollector/state_machine_sminfo、 /mlog/logs/controller、 /msd/function_module_status），判断参数见下表

点击图片可查看完整电子表格
4.2 方向盘转角
•Topic: /vehicle/chassis_report
•解释: 底盘相关信息中steering_report.steering_report_data.steering_wheel_angle_report
4.3 转向灯
方式1(优先取):
•Topic: /msd/planning/plan or /msd/planning/cp(按照此优先级取)
•解释: msg中turn_signal_command
1: left      2:right     3: both  其他:none
方式2:
•Topic: /mlog/logs/planning
•解释: msg中entries[i].data关键字为lateral_decision_info的json串里的'lcRequest'字段
4.4 TSI限速
•Topic: /driver_behavior/driver_behavior_info or /datacollector/driver_behavior
•解释: msg中driver_set_info.map_limit_speed
4.5 setSpeed(客户设定的速度)
•Topic: /driver_behavior/driver_behavior_info or /datacollector/driver_behavior
•解释: msg中driver_set_info.driver_set_cruise_speed
4.6 自动驾驶模式
具体逻辑参考下图

