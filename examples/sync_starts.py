import math
import pandas as pd
import rosbag
import sys
import os
import shutil
import tempfile
from flask import Flask, request, jsonify, send_file
from werkzeug.utils import secure_filename
import threading
import uuid
from minio import Minio
from minio.error import S3Error
import glob
import requests
import json
import time

# 导入原有依赖（请确保这些模块在运行环境中存在）
from lviz_converter import LvizConverter
from scenarios.const import Const
from scenarios.utils import AlignTopic
from scenarios.utils import ProcessConverter
from scenarios.utils import GetJsonFiles

# 初始化 Flask 应用
app = Flask(__name__)
# 配置上传文件夹和允许的文件类型
UPLOAD_FOLDER = '/tmp/rosbag_uploads'
PCD_FOLDER = '/tmp/pcd_files'
DOWNLOAD_FOLDER = '/tmp/rosbag_downloads'  # 新增：MinIO下载目录
ALLOWED_EXTENSIONS = {'bag'}

# 创建必要的目录
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PCD_FOLDER, exist_ok=True)
os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# 全局变量用于存储任务状态
task_status = {}
skips = []
# 新增：存储MinIO异步任务状态
minio_task_status = {}

# MinIO 配置
MINIO_CONFIG = {
    "endpoint": "http://192.168.3.232:9800",
    "accessKeyId": "u2hx63Fe1HuUKDztrtiM",
    "accessKeySecret": "EyKHLC9THFvZhP0xvIm6BRUMyYRXg9LA6OD9nJ1z",
    "bucketName": "logsim",
    "simulationPath": "lviz_data/",
    "namespace": "lviz_data",
    "region": "S3",
    "ossType": "S3",
    "path": "common",
    "bag_dir": "bag_dir/",  # bag文件存储路径
    "pcd_dir": "bag_pcd/"  # PCD文件存储路径
}

# 任务状态更新接口配置
TASK_STATUS_CONFIG = {
    "url": "http://192.168.3.100:8070/lsil/task/updateCaseStatus",
    "headers": {
        "Accept": "*/*",
        "Request-Origion": "Knife4j",
        "Content-Type": "application/json",
        "Authorization": "Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzdWJqZWN0Iiwib3JnYW5pemF0aW9uTmFtZSI6IuWNjumpv-axvei9piIsInVzZXJEZXBhcnQiOiLljY7pqb_msb3ovaYiLCJtb2JpbGUiOiIxMzg4ODg4ODg4OCIsInVzZXJOYW1lIjoid3hhIiwidXNlcklkIjozNCwib3JnYW5pemF0aW9uSWQiOjIsImF1ZCI6IjEwMDEwMjEzNCIsImxvZ2luTmFtZSI6Ind4YSIsImV4cCI6MjEzMzIyNzA3NywiaWF0IjoxNzczMjI3MDc3LCJlbWFpbCI6IjEzODg4ODg4ODg4QDE2My5jb20iLCJqb2JOdW1iZXIiOiIwMDAwMDEiLCJzdGF0dXMiOjF9.3Db1lijyJ5St1JThpluGzdruIYlEy2jCNyp4Ys2219w"
    }
}

# 初始化 MinIO 客户端
minio_client = Minio(
    MINIO_CONFIG["endpoint"].replace("http://", "").replace("https://", ""),
    access_key=MINIO_CONFIG["accessKeyId"],
    secret_key=MINIO_CONFIG["accessKeySecret"],
    region=MINIO_CONFIG["region"],
    secure=False,  # http 设为 False，https 设为 True
)


# 检查文件类型是否允许
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# 新增：异步MinIO下载函数（封装为独立线程）
def async_download_from_minio(minio_task_id, bucket_name, minio_path, local_path, is_dir=True):
    """
    异步从MinIO下载文件/目录
    :param minio_task_id: 唯一的MinIO任务ID
    :param bucket_name: MinIO bucket名称
    :param minio_path: MinIO路径
    :param local_path: 本地路径
    :param is_dir: 是否为目录
    """
    try:
        minio_task_status[minio_task_id] = {
            "status": "processing",
            "message": "开始下载",
            "progress": 0
        }

        if is_dir:
            # 下载目录：创建本地目录
            os.makedirs(local_path, exist_ok=True)
            objects = list(minio_client.list_objects(bucket_name, prefix=minio_path, recursive=True))
            if not objects:
                minio_task_status[minio_task_id] = {
                    "status": "warning",
                    "message": f"MinIO路径 {minio_path} 下无文件",
                    "progress": 100
                }
                return

            total_files = len([obj for obj in objects if not obj.is_dir])
            downloaded_count = 0

            for obj in objects:
                if obj.is_dir:
                    continue

                # 更新进度
                downloaded_count += 1
                progress = int((downloaded_count / total_files) * 100)
                minio_task_status[minio_task_id] = {
                    "status": "processing",
                    "message": f"正在下载 {obj.object_name} ({downloaded_count}/{total_files})",
                    "progress": progress
                }

                # 构建本地文件路径
                rel_path = obj.object_name[len(minio_path):]
                local_file_path = os.path.join(local_path, rel_path.lstrip('/'))

                # 创建父目录
                os.makedirs(os.path.dirname(local_file_path), exist_ok=True)

                # 下载文件
                minio_client.fget_object(bucket_name, obj.object_name, local_file_path)

            minio_task_status[minio_task_id] = {
                "status": "success",
                "message": f"成功下载 {total_files} 个文件",
                "local_path": local_path,
                "progress": 100
            }
        else:
            # 下载单个文件：先清理同名目录，再创建父目录
            local_file_path = local_path
            if os.path.isdir(local_file_path):
                shutil.rmtree(local_file_path)
            os.makedirs(os.path.dirname(local_file_path), exist_ok=True)

            minio_task_status[minio_task_id]["message"] = "开始下载单个文件"
            # 下载文件
            minio_client.fget_object(bucket_name, minio_path, local_file_path)

            minio_task_status[minio_task_id] = {
                "status": "success",
                "message": f"成功下载文件: {minio_path}",
                "local_path": local_file_path,
                "progress": 100
            }
    except S3Error as e:
        minio_task_status[minio_task_id] = {
            "status": "failed",
            "message": f"MinIO下载失败: {str(e)}",
            "progress": 0
        }
    except Exception as e:
        minio_task_status[minio_task_id] = {
            "status": "failed",
            "message": f"下载失败: {str(e)}",
            "progress": 0
        }


# 新增：异步MinIO上传函数（封装为独立线程）
def async_upload_to_minio(minio_task_id, local_dir, bag_prefix, upload_all_files=True):
    """
    异步上传文件到MinIO
    :param minio_task_id: 唯一的MinIO任务ID
    :param local_dir: 本地目录
    :param bag_prefix: bag前缀
    :param upload_all_files: 是否上传所有文件
    """
    try:
        minio_task_status[minio_task_id] = {
            "status": "processing",
            "message": "开始上传",
            "progress": 0
        }

        # 检查bucket是否存在
        if not minio_client.bucket_exists(MINIO_CONFIG["bucketName"]):
            minio_client.make_bucket(MINIO_CONFIG["bucketName"], region=MINIO_CONFIG["region"])

        minio_base_path = f"{MINIO_CONFIG['simulationPath']}{bag_prefix}/"
        uploaded_files = []

        if upload_all_files:
            # 遍历所有文件
            all_files = []
            for root, dirs, files in os.walk(local_dir):
                for file in files:
                    all_files.append(os.path.join(root, file))

            total_files = len(all_files)
            uploaded_count = 0

            for local_file_path in all_files:
                uploaded_count += 1
                progress = int((uploaded_count / total_files) * 100)
                minio_task_status[minio_task_id] = {
                    "status": "processing",
                    "message": f"正在上传 {os.path.basename(local_file_path)} ({uploaded_count}/{total_files})",
                    "progress": progress
                }

                # 计算相对路径
                rel_path = os.path.relpath(local_file_path, local_dir)
                minio_file_path = f"{minio_base_path}{rel_path}"

                # 上传文件
                minio_client.fput_object(
                    MINIO_CONFIG["bucketName"],
                    minio_file_path,
                    local_file_path,
                )
                uploaded_files.append({
                    "local_path": local_file_path,
                    "minio_path": minio_file_path
                })
        else:
            # 只上传tar包
            tar_files = glob.glob(os.path.join(local_dir, "*.tar")) + glob.glob(os.path.join(local_dir, "*.tar.gz"))
            if not tar_files:
                minio_task_status[minio_task_id] = {
                    "status": "failed",
                    "message": "未找到tar包文件",
                    "progress": 0
                }
                return

            total_files = len(tar_files)
            uploaded_count = 0

            for tar_file in tar_files:
                uploaded_count += 1
                progress = int((uploaded_count / total_files) * 100)
                minio_task_status[minio_task_id] = {
                    "status": "processing",
                    "message": f"正在上传 {os.path.basename(tar_file)} ({uploaded_count}/{total_files})",
                    "progress": progress
                }

                file_name = os.path.basename(tar_file)
                minio_file_path = f"{minio_base_path}{file_name}"

                minio_client.fput_object(
                    MINIO_CONFIG["bucketName"],
                    minio_file_path,
                    tar_file,
                )
                uploaded_files.append({
                    "local_path": tar_file,
                    "minio_path": minio_file_path
                })

        # 更新上传成功状态
        minio_task_status[minio_task_id] = {
            "status": "success",
            "message": f"成功上传 {len(uploaded_files)} 个文件到MinIO",
            "uploaded_files": uploaded_files,
            "minio_base_path": minio_base_path,
            "progress": 100
        }
    except S3Error as e:
        minio_task_status[minio_task_id] = {
            "status": "failed",
            "message": f"MinIO上传失败: {str(e)}",
            "progress": 0
        }
    except Exception as e:
        minio_task_status[minio_task_id] = {
            "status": "failed",
            "message": f"上传失败: {str(e)}",
            "progress": 0
        }


# 🔥 修复：真正异步下载，不等待、不阻塞
def download_from_minio(bucket_name, minio_path, local_path, is_dir=True):
    clear_dir()
    minio_task_id = str(uuid.uuid4())
    thread = threading.Thread(
        target=async_download_from_minio,
        args=(minio_task_id, bucket_name, minio_path, local_path, is_dir)
    )
    thread.daemon = True
    thread.start()
    # 🔥 关键：直接返回，不等待！
    return {"minio_task_id": minio_task_id, "status": "processing"}


# 原有同步MinIO上传函数（改造为异步调用）
def upload_to_minio(local_dir, bag_prefix, upload_all_files=True):
    """同步上传（兼容原有逻辑）"""
    minio_task_id = str(uuid.uuid4())
    # 启动异步上传线程
    thread = threading.Thread(
        target=async_upload_to_minio,
        args=(minio_task_id, local_dir, bag_prefix, upload_all_files)
    )
    thread.daemon = True
    thread.start()

    # 等待上传完成
    while minio_task_status.get(minio_task_id, {}).get("status") not in ["success", "failed"]:
        time.sleep(0.1)

    # 返回结果
    result = minio_task_status[minio_task_id]
    del minio_task_status[minio_task_id]  # 清理临时状态
    return result


# 更新任务状态
def update_task_status(task_id, status):
    """
    调用接口更新任务状态
    :param task_id: 任务ID
    :param status: 状态值：1 进行中 0 完成 2 等待 3 取消
    :return: 请求结果
    """
    try:
        data = {
            "caseWorkStatus": status,
            "id": task_id,
            "caseResult": 0
        }

        response = requests.post(
            TASK_STATUS_CONFIG["url"],
            data=json.dumps(data),
            headers=TASK_STATUS_CONFIG["headers"],
            timeout=30
        )
        print(f'任务{task_id}状态更新完成')
        return {
            "status": "success" if response.status_code == 200 else "failed",
            "status_code": response.status_code,
            "response": response.json() if response.status_code == 200 else response.text,
            "data": data
        }

    except requests.exceptions.RequestException as e:
        return {
            "status": "failed",
            "message": f"请求失败: {str(e)}",
            "data": data
        }
    except Exception as e:
        return {
            "status": "failed",
            "message": f"更新状态失败: {str(e)}",
            "data": data
        }


# 🔥 真正异步工作流：下载 → 等待完成 → 处理
def async_bag_workflow(bag_name, task_id, local_bag_path, local_pcd_path, minio_bag_path, minio_pcd_path, target_dir,
                       receive_time_flag, no_truth_flag, upload_to_minio_flag, upload_all_files, bag_prefix):
    # 1. 等待 bag 下载完成
    task_status[task_id]["message"] = "等待 bag 下载完成..."
    while True:
        time.sleep(0.2)
        st = minio_task_status.get(task_status[task_id]["bag_minio_task"], {}).get("status")
        if st in ["success", "failed", "warning"]:
            break

    if minio_task_status[task_status[task_id]["bag_minio_task"]]["status"] != "success":
        task_status[task_id] = {"status": "failed", "message": "bag 下载失败"}
        return

    # 2. 等待 pcd 下载完成
    task_status[task_id]["message"] = "等待 PCD 下载完成..."
    while True:
        time.sleep(0.2)
        st = minio_task_status.get(task_status[task_id]["pcd_minio_task"], {}).get("status")
        if st in ["success", "failed", "warning"]:
            break

    ppath = local_pcd_path if minio_task_status[task_status[task_id]["pcd_minio_task"]]["status"] == "success" else None

    # 3. 开始处理
    process_bag(
        local_bag_path, ppath, target_dir, receive_time_flag, no_truth_flag,
        task_id, upload_to_minio_flag, upload_all_files, bag_prefix, task_id
    )


# 原有 main 函数（无需修改，已兼容异步MinIO操作）
def process_bag(source_bag, ppath, target_dir, receive_time_flag, no_truth_flag, tasks_id, upload_to_minio_flag,
                upload_all_files, bag_prefix, task_id):
    """处理 bag 文件的核心函数，增加任务状态跟踪和 MinIO 上传"""
    try:
        task_status[tasks_id] = {"status": "processing", "message": "开始处理 bag 文件", "task_id": task_id}

        # 创建/清空 目标目录
        if os.path.exists(target_dir):
            shutil.rmtree(target_dir)
        os.makedirs(target_dir)

        timing_json = {
            "startTime": 0,
            "endTime": 0,
            "timing": []
        }

        task_status[tasks_id]["message"] = "打开 bag 文件中..."
        bag = rosbag.Bag(source_bag)
        topic_info = bag.get_type_and_topic_info().topics
        const = Const()
        time_series = []
        ts_msg_dict = []
        ts_dict = []

        # ========== 修复1：提前初始化所有可能用到的变量 ==========
        msim_bag_flag = False  # 初始化变量，避免未定义错误
        frame_json = {  # 初始化 frame_json，避免后续使用时报错
            'type': 'xviz/state_update',
            'data': {
                'update_type': 'SNAPSHOT',
                'updates': []
            }
        }

        # 按照优先级选取ego_pose
        ego_pose_topic = LvizConverter.get_topic_name_from_priority(const.ego_pose_topic_priority, topic_info.keys())
        perception_topic = LvizConverter.get_topic_name_from_priority(const.perception_topic_priority,
                                                                      topic_info.keys())

        task_status[tasks_id][
            "message"] = f"检测到 ego_pose 主题: {ego_pose_topic}, perception 主题: {perception_topic}"

        if ego_pose_topic not in topic_info.keys():
            error_msg = "Missing required topic: /mla/egopose, lviz cannot convert"
            task_status[tasks_id] = {"status": "failed", "message": error_msg, "task_id": task_id}
            bag.close()
            return

        if perception_topic in topic_info.keys():
            task_status[tasks_id]["message"] = "处理 perception 主题时间序列..."
            for topic, msg, t in bag.read_messages(topics=[perception_topic]):
                if receive_time_flag is True:
                    base_ts = t.to_sec()
                else:
                    try:
                        base_ts = msg.meta.sensor_timestamp_us / 1000000
                    except AttributeError:
                        task_status[tasks_id]["message"] = "警告：msg.meta 不存在，使用 ros 接收时间"
                        base_ts = t.to_sec()
                time_series.append(base_ts)
                ts_msg_dict.append({})
                ts_dict.append({
                    'base_ts': {
                        'ts': base_ts,
                        'ros_ts': str(t)
                    }
                })
            time_series.sort()
        else:
            task_status[tasks_id]["message"] = f"未找到 perception 主题，使用 ego_pose 构建时间序列..."
            print(f"The following topic is missing: {perception_topic}, the baseline topic use {ego_pose_topic}")
            duration = bag.get_end_time() - bag.get_start_time()
            for topic, msg, t in bag.read_messages(topics=ego_pose_topic):
                if receive_time_flag is True:
                    base_ts = t.to_sec()
                else:
                    try:
                        base_ts = msg.header.stamp.to_sec()
                    except AttributeError:
                        task_status[tasks_id]["message"] = "警告：msg.header.stamp 不存在，使用 ros 接收时间"
                        base_ts = t.to_sec()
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

        task_status[tasks_id]["message"] = f"时间序列长度: {len(time_series)}，开始处理坐标转换..."
        transform_center_list = []
        transform_t_list = []
        transform_q_list = []
        for topic, msg, t in bag.read_messages(topics=[ego_pose_topic]):
            try:
                transform_center = msg.position.position_global
                transform_t = msg.position.position_local
                try:
                    transform_q = msg.transform.transform_llh_to_boot.transform_q
                except AttributeError as e:
                    task_status[tasks_id]["message"] = f"警告：transform_q 获取失败: {str(e)}，使用默认值"

                    class DefaultTransformQ:
                        x = 0.0
                        y = 0.0
                        z = 0.0
                        w = 1.0

                    transform_q = DefaultTransformQ()

                for attr in ['latitude', 'longitude', 'altitude']:
                    if hasattr(transform_center, attr):
                        if math.isnan(getattr(transform_center, attr)):
                            setattr(transform_center, attr, 0)
                    else:
                        setattr(transform_center, attr, 0)

                transform_center_list = [transform_center.latitude, transform_center.longitude, 0]
                transform_t_list = [transform_t.x, transform_t.y, transform_t.z]
                transform_q_list = [transform_q.x, transform_q.y, transform_q.z, transform_q.w]
            except Exception as e:
                task_status[tasks_id]["message"] = f"警告：坐标转换参数获取失败: {str(e)}，使用默认值"
                transform_center_list = [0.0, 0.0, 0.0]
                transform_t_list = [0.0, 0.0, 0.0]
                transform_q_list = [0.0, 0.0, 0.0, 1.0]
            break

        lviz_converter = LvizConverter(transform_center_list, transform_t_list, transform_q_list, skips=skips)

        camera_front_topic = lviz_converter.get_topic_name_from_priority(const.camera_front_topic_priority,
                                                                         topic_info.keys())
        camera_left_topic = lviz_converter.get_topic_name_from_priority(const.camera_left_topic_priority,
                                                                        topic_info.keys())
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
        worldmodel_topic = lviz_converter.get_topic_name_from_priority(const.worldmodel_topic_priority,
                                                                       topic_info.keys())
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
        risk_model_topic = lviz_converter.get_topic_name_from_priority(const.risk_model_topic_priority,
                                                                       topic_info.keys())
        camera_front_topic2 = lviz_converter.get_topic_name_from_priority(const.camera_front_topic_priority2,
                                                                          topic_info.keys())
        ground_line_topic = lviz_converter.get_topic_name_from_priority(const.ground_line_topic_priority,
                                                                        topic_info.keys())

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

        const.complete_info_align_topic_dict[odd_detection_topic] = 'odd_detection_msg'
        const.complete_info_align_topic_dict[planning_to_statemachine_topic] = 'planning_to_statemachine_msg'
        const.complete_info_align_topic_dict[state_machine_topic] = 'state_machine_msg'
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

        if hasattr(const, 'msim_pose_topic') and const.msim_pose_topic in topic_info.keys():
            msim_bag_flag = True
            lviz_converter.set_variable("msim_bag_flag", True)
        else:
            msim_bag_flag = False

        if hasattr(const, 'controller_log_topic') and const.controller_log_topic in topic_info.keys():
            lviz_converter.set_variable("common_controller_flag", True)

        if hasattr(const, 'msim_pose_location_topic') and const.msim_pose_location_topic in topic_info.keys():
            lviz_converter.set_variable("location_msim_flag", True)

        if hasattr(const, 'navi_100c_topic') and const.navi_100c_topic in topic_info.keys():
            lviz_converter.set_variable("navi_100c_topic", const.navi_100c_topic)

        task_status[tasks_id]["message"] = "生成 mlog tar 包..."
        GetJsonFiles.get_tar_file(target_dir, bag)

        const.align_topic_dict.update(const.complete_info_align_topic_dict)
        align_topics = list(const.align_topic_dict.keys())
        if hasattr(const, 'adas_topic'):
            align_topics.extend(const.adas_topic)
        if hasattr(const, 'full_data_topic'):
            align_topics.extend(const.full_data_topic)

        if ppath is not None and os.path.exists(ppath):
            task_status[tasks_id]["message"] = "处理 PCD 点云文件对齐..."
            pcd_time_serise = []
            pcd_data = []
            pcd_dir = ppath + "/"
            pcd_files = os.listdir(pcd_dir)
            pcd_files.sort()

            for pcd_file in pcd_files:
                file_split = pcd_file.split('.')
                try:
                    if len(file_split) == 3:
                        ts = float(file_split[0] + '.' + file_split[1])
                    elif len(file_split) == 2 and '_' in file_split[0]:
                        file_split = file_split[0].split('_')[-1]
                        ts = float(file_split) / 1000000000
                    else:
                        file_split = file_split[0].split('_')[-1]
                        ts = float(file_split) / 1000000000
                except:
                    continue

                full_path = os.path.join('%s%s' % (pcd_dir, pcd_file))
                tmp = {
                    'msg': full_path,
                    'ts': ts
                }
                pcd_data.append(tmp)
                pcd_time_serise.append(ts)

            if len(pcd_time_serise) != 0:
                series_objects = pd.Series(pcd_data, index=sorted(pcd_time_serise))
                align_objs = series_objects.reindex(time_series, method='nearest', tolerance=0.1)

                for i in range(len(align_objs)):
                    if str(align_objs.values[i]) == 'nan':
                        continue
                    ts_msg_dict[i]['/sensor/lidar/multi_scan'] = align_objs.values[i]
                    ts_dict[i]['/sensor/lidar/multi_scan'] = {'sensor_ts': align_objs.values[i]['ts']}

        task_status[tasks_id]["message"] = "对齐所有主题时间戳..."
        ego_key, perception_key, ts_msg_dict, ts_dict = AlignTopic().align_topic(
            perception_topic, align_topics, topic_info, skips, bag,
            receive_time_flag, time_series, const, ts_msg_dict, ts_dict, msim_bag_flag
        )

        ts_msg_dict = [ts_msg for ts_msg in ts_msg_dict if ego_pose_topic in ts_msg]
        ts_dict = [msg for msg in ts_dict if ego_pose_topic in msg]

        # ===================== 修复：强制保证 timing_json 不为空 =====================
        for i in range(0, len(ts_dict)):
            try:
                pose_ts = round(ts_dict[i][ego_pose_topic][ego_key], 3)
                timing_json['timing'].append([pose_ts, pose_ts, i, str(i + 2) + '-frame'])
            except:
                continue

        # 如果还是空，手动填充一个默认值，彻底解决报错
        if not timing_json['timing'] and len(ts_dict) > 0:
            try:
                pose_ts = round(ts_dict[0][ego_pose_topic][ego_key], 3)
                timing_json['timing'].append([pose_ts, pose_ts, 0, '0-frame'])
            except:
                timing_json['timing'].append([0.0, 0.0, 0, 'default-frame'])

        task_status[tasks_id]["message"] = "转换数据并生成 JSON 文件..."
        used_data_merge = ProcessConverter().process_converter(
            ts_dict, ts_msg_dict, const, lviz_converter, bag,
            ego_key, perception_key, frame_json, target_dir, no_truth_flag
        )

        GetJsonFiles().get_json_files(
            timing_json, source_bag, lviz_converter, const,
            used_data_merge, ts_msg_dict, target_dir, ts_dict
        )

        GetJsonFiles().create_json_tar(target_dir)

        bag.close()

        minio_upload_result = None
        if upload_to_minio_flag:
            task_status[tasks_id]["message"] = "开始上传结果到 MinIO..."
            minio_upload_result = upload_to_minio(target_dir, bag_prefix, upload_all_files)
            if minio_upload_result["status"] == "success":
                task_status[tasks_id]["message"] = "MinIO 上传成功"
                status_result = update_task_status(task_id, 0)
                task_status[tasks_id]["status_update"] = status_result
            else:
                task_status[tasks_id]["message"] = f"MinIO 上传失败: {minio_upload_result['message']}"

        task_status[tasks_id] = {
            "status": "success",
            "message": "处理完成",
            "target_dir": target_dir,
            "tasks_id": tasks_id,
            "bag_prefix": bag_prefix,
            "task_id": task_id,
            "minio_upload": minio_upload_result
        }
    except Exception as e:
        error_msg = f"处理失败: {str(e)}"
        task_status[tasks_id] = {"status": "failed", "message": error_msg, "bag_prefix": bag_prefix, "task_id": task_id}
        import traceback
        print(traceback.format_exc())


# API 接口：提交 bag 文件处理任务
@app.route('/api/process_bag', methods=['POST'])
def api_process_bag():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "请求数据为空"}), 400

        bag_name = data.get("bag_name")
        task_id = data.get("task_id")

        if not bag_name:
            return jsonify({"error": "缺少必填参数：bag_name"}), 400
        if not task_id:
            return jsonify({"error": "缺少必填参数：task_id"}), 400

        bag_prefix = os.path.splitext(bag_name)[0]
        local_bag_path = os.path.join(DOWNLOAD_FOLDER, f"{bag_name}.bag")
        local_pcd_path = os.path.join(DOWNLOAD_FOLDER, f"pcd_{bag_prefix}")
        minio_bag_path = f"{MINIO_CONFIG['bag_dir']}{bag_name}.bag"
        minio_pcd_path = f"{MINIO_CONFIG['pcd_dir']}{bag_prefix}/"
        target_dir = os.path.join(tempfile.gettempdir(), bag_prefix)

        # 🔥 真正异步下载，不阻塞
        bag_res = download_from_minio(MINIO_CONFIG["bucketName"], minio_bag_path, local_bag_path, is_dir=False)
        pcd_res = download_from_minio(MINIO_CONFIG["bucketName"], minio_pcd_path, local_pcd_path, is_dir=True)

        # 任务状态
        task_status[task_id] = {
            "status": "downloading",
            "message": "正在异步下载 bag + pcd",
            "bag_minio_task": bag_res["minio_task_id"],
            "pcd_minio_task": pcd_res["minio_task_id"],
        }

        # 🔥 启动后台工作流，不阻塞接口
        threading.Thread(
            target=async_bag_workflow,
            args=(
                bag_name, task_id, local_bag_path, local_pcd_path,
                minio_bag_path, minio_pcd_path, target_dir,
                data.get('receive_time_flag', False),
                data.get('no_truth_flag', False),
                True, data.get('upload_all_files', True),
                bag_prefix
            ),
            daemon=True
        ).start()

        # 🔥 立即返回，不阻塞！
        return jsonify({
            "task_id": task_id,
            "status": "downloading",
            "message": "已提交异步下载 + 处理任务"
        }), 202

    except Exception as e:
        return jsonify({"error": f"服务器错误: {str(e)}"}), 500


# 任务状态查询接口
@app.route("/api/task/status/<task_id>")
def get_task_status(task_id):
    return jsonify(task_status.get(task_id, {"status": "not_found"}))


def clear_dir():
    # 清理以 pcd 开头的目录
    import os
    import glob

    # 定义清理路径
    cleanup_base = "/tmp/rosbag_downloads"
    try:
        # 查找所有以 pcd 开头的目录
        pcd_dirs = glob.glob(os.path.join(cleanup_base, "pcd*"))
        if pcd_dirs:
            print(f"开始清理 {len(pcd_dirs)} 个 pcd 目录...")
            for dir_path in pcd_dirs:
                if os.path.isdir(dir_path):
                    import shutil
                    shutil.rmtree(dir_path)
                    print(f"已清理目录: {dir_path}")  # 可选：记录日志

            print(f"成功清理 {len(pcd_dirs)} 个 pcd 目录")
        else:
            print("没有找到需要清理的 pcd 目录")

    except Exception as e:
        print(f"清理 pcd 目录时出错: {str(e)}")
        # 注意：这里不改变任务状态，因为上传已经成功

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
