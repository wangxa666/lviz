## 你的原始基础镜像
#FROM reg.rayan.com/logsim/lviz-converter:kinetic
#
## 删除旧目录（保证干净）
#RUN rm -rf /lviz-real-time && mkdir -p /lviz-real-time
#
## 复制必须的公共工具（只复制一次，做成基础层）
#COPY common/mc common/obsutil common/ossutil /usr/bin/
#
## ==================== 核心依赖安装（做成基础镜像）====================
## 安装 open3d + click（阿里源）
#RUN pip3.7 install open3d click -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
#
## 🔥 修复 protobuf 版本（解决你所有报错）
#RUN pip3.7 install protobuf==3.20.3 --force-reinstall -i http://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
#
## 环境变量（固定）
#ENV PYTHONPATH=$PYTHONPATH:/lviz-real-time/examples
#
## 工作目录
#WORKDIR /lviz-real-time

#docker build -t 192.168.253.62:30013/logsim/lviz-convert-base:v1.0.0 .


## 直接用你做好的基础镜像
FROM 192.168.253.62:30013/logsim/lviz-convert-base:v1.0.0

# 只复制业务代码
COPY examples /lviz-real-time/examples
COPY python2 /lviz-real-time/python2
COPY common /lviz-real-time/common
COPY carla2momenta_ws /lviz-real-time/carla2momenta_ws
COPY xviz_avs /lviz-real-time/xviz_avs

COPY docker_entrypoint.sh start_roadtest.sh /lviz-real-time/

# 创建目录
RUN mkdir -p /lviz-real-time/json

# 权限
RUN chmod +x /lviz-real-time/docker_entrypoint.sh /lviz-real-time/start_roadtest.sh

#docker build -t 192.168.253.62:30013/logsim/lviz-converter:apollo .
#docker build -t 192.168.253.62:30013/logsim/lviz-converter:apollo .

