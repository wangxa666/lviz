创建 ROS 包： 使用以下命令创建一个新的 ROS 包（如果尚未创建）：

catkin_create_pkg gps_imu_msgs std_msgs

rosrun mla_localization_lad_msgs imu_converter_node.py

编译方式：

catkin_make

运行

```
terminal 1:

roscore
```

```
terminal 2:
rosrun mla_localization_lad_msgs imu_converter_node
```

```
terminal 3:
rosbag play xxx.bag 包含需要转换的topic的rosbag
```

添加了launch文件，后面不需要一个一个的起转换脚本了

编译完成后只需要：

roslaunch mla_localization_lad_msgs start_nodes.launch

rosbag record /mla/egopose /sensor/imu
