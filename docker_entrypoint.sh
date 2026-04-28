#!/bin/bash
#set -e

strA=$@
strB="--car"
strD="-ip"
strC=$(echo "$@" | sed 's/--car//g' | sed 's/-ip//g')
args=$#
while getopts "i:o:" arg #选项后面的冒号表示该选项需要参数
do
        case $arg in
             i)
                echo "input_bag_path:$OPTARG" #参数存在$OPTARG中
                input_bag_path=$OPTARG
                ;;
             o)
                echo "output_bag_path:$OPTARG" #参数存在$OPTARG中
                output_bag_path=$OPTARG
                ;;
             ?)  #当有不认识的选项的时候arg为?
               break
        exit 1
        ;;
        esac
done
if [[ $strA =~ $strB ]]
then
  echo "=================================实车或者仿真================================="
  if [[ $strA =~ $strD ]]
  then
    IP=${!args}
    echo "roscore ip is $IP"
    PARA=${strC//$IP/}
  else
    IP=192.168.1.10
    PARA=$strC
  fi
  export PYTHONPATH=$PYTHONPATH:/lviz-real-time/examples
  source /opt/ros/kinetic/setup.bash
  export PYTHONPATH=$PYTHONPATH:/lviz-real-time/examples:/lviz-real-time/examples/packages
  source "/opt/ros/${ROS_DISTRO}/setup.bash"
  export ROS_MASTER_IP=$IP
  echo "ROS_MASTER_IP: $ROS_MASTER_IP"
  export ROS_MASTER_PORT=11311
  export ROS_MASTER_URI=http://${ROS_MASTER_IP}:${ROS_MASTER_PORT}
  echo "ROS_MASTER_URI: $ROS_MASTER_URI"
  export ROS_IP=$IP
  echo "ROS_IP: $ROS_IP"
  export ROS_PORT=11311
  echo "$IP        foreign" >> /etc/hosts
  echo "192.168.3.100        fleet" >> /etc/hosts
  echo "PARA: $PARA"
  while true
  do
    num=$(rosnode list |grep -E "play_1743570927259133163|ros_mfr_adaptor|WorldModel"|wc -l)
    if (( $num != 0 ));then
      echo "ros_node is found"
      break
    else
      echo "ros_node is not found, please waiting"
      sleep 10
    fi
  done
  cd /lviz-real-time/examples/ || echo "lviz path is not existed"
  export ROS_MASTER_PORT=11311
  export ROS_MASTER_URI=http://${ROS_MASTER_IP}:${ROS_MASTER_PORT}
  export ROS_IP=$IP
  export ROS_PORT=11311
  echo "$IP        foreign" >> /etc/hosts
  echo "192.168.3.100       fleet" >> /etc/hosts
  cd /lviz-real-time/examples/
  touch lviz.log
  echo "PARA: ${PARA}"
  python3 main.py $PARA 2>&1 | tee lviz.log
else
  echo "=================================非实车或非仿真================================="
#  source /opt/ros/kinetic/setup.bash
  source "/opt/ros/${ROS_DISTRO}/setup.bash"
  source "/lviz-real-time/carla2momenta_ws/devel/setup.bash"
  export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/lviz-real-time/python2/:/lviz-real-time/common/lib/ # 设置动态链接库的环境变量
  export PYTHONPATH=$PYTHONPATH:/lviz-real-time/examples:/lviz-real-time/examples/packages
  cd /lviz-real-time/examples/ || echo "lviz path is not existed"
  touch lviz.log
  python3 /lviz-real-time/python2/reindex_rosbag.py ${input_bag_path} 2>&1 | tee -a lviz.log # 判断bag索引是否正常
  para=$*
  echo "para===================================================================================:${para}"
  python3 main.py ${para} 2>&1 | tee -a lviz.log
  mv /lviz-real-time/examples/lviz.log ${output_bag_path}
fi