#!/bin/bash
export LD_LIBRARY_PATH=$LD_LIBRARY_PATH:/lviz-real-time/python2/:/lviz-real-time/common/lib/
export PYTHONPATH=$PYTHONPATH:/lviz-real-time/examples:/lviz-real-time/examples/packages
source /opt/ros/kinetic/setup.bash

function init_mc() {
    if [ "$OSSUTIL" == "true" ]; then
        ossutil config -e $OSS_ENDPOINT -i $OSS_ACCESS_KEY_ID -k $OSS_ACCESS_KEY_SECRET
    elif [ "$OBSUTIL" == "true" ]; then
        cp /lviz-real-time/common/obsutil /usr/bin/
        obsutil config -e $OSS_ENDPOINT -i $OSS_ACCESS_KEY_ID -k $OSS_ACCESS_KEY_SECRET
    else
        mc config host add aliyun $OSS_ENDPOINT $OSS_ACCESS_KEY_ID $OSS_ACCESS_KEY_SECRET
    fi
}

function upload_folder() {
    bucket=$1
    sourcefolder=$2
    # targetfolder 开始不带 /, 最后不带 /
    targetfolder=$3
    foldername=$4
    if [ "$OSSUTIL" == "true" ]; then
        # 必须要严格控制/，否则会有问题
        ossutil cp --recursive --force $sourcefolder oss://$bucket/$targetfolder/$foldername
    elif [ "$OBSUTIL" == "true" ]; then
        obsutil cp -f -r $sourcefolder obs://$OSS_BUCKET_NAME/$targetfolder
    else
        mc cp --recursive $sourcefolder aliyun/$bucket/$targetfolder
    fi
}

function download_file() {
    # sourcefile 开始不带 /
    bucket=$1
    sourcefile=$2
    targetfolder=$3
    if [ "$OSSUTIL" == "true" ]; then
        # 必须要严格控制/，否则会有问题
        ossutil cp oss://$bucket/$sourcefile $targetfolder
    elif [ "$OBSUTIL" == "true" ]; then
        obsutil cp obs://$bucket/$sourcefile $targetfolder
    else
        mc cp aliyun/$bucket/$sourcefile $targetfolder
    fi
}

function upload_lviz_log(){
  bucket=$1
  nasLvizPath=$2
  recordDate=$3
  carId=$4
  lvizBaseName=$(basename "${nasLvizPath}")
  if [ ${carId} == "world_sim" ]; then
    upload_folder $bucket "${nasLvizPath}" "lviz_data/world_sim/${recordDate}/${carId}" ${lvizBaseName}
  else
    upload_folder $bucket "${nasLvizPath}" "lviz_data/${recordDate}/${carId}" ${lvizBaseName}
  fi
}

echo "执行的文件名：$0"
init_mc
while true
do
    sleep 5
    echo "getWaitBagToConvert!"
    # 创建lviz.log
    touch ./lviz.log
    exec &>> ./lviz.log
    if [ -n "${OSS_BUCKET_NAME}" ]; then
      echo " OSS_BUCKET_NAME is ${OSS_BUCKET_NAME}"
      bucket=$OSS_BUCKET_NAME
      bagJson=$(curl -X GET -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/x-www-form-urlencoded" "$SERVER_ADDR/bag/getWaitConvertBag?bucket=$OSS_BUCKET_NAME")
    else
      echo "OSS_BUCKET_NAME does not exist or is empty"
      bucket=common-ad4-qa
      bagJson=$(curl -X GET -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/x-www-form-urlencoded" "$SERVER_ADDR/bag/getWaitConvertBag")
      code=$(echo "${bagJson}" | jq -r '.code')
    fi
    code=$(echo "${bagJson}" | jq -r '.code')
    if [ $code -ne 0 ]; then
        echo "there is no bag waiting convert2lviz now!"
        rm -rf ./lviz.log
        continue
    fi
    lvizAdditionalParam='' # lviz 传参
    carId=$(echo "${bagJson}" | jq -r '.data.carId')
    recordDate=$(echo "${bagJson}" | jq -r '.data.recordDate')
    bagName=$(echo "${bagJson}" | jq -r '.data.name')
    bagPath=$(echo "${bagJson}" | jq -r '.data.nasPath')
    bucketNew=$(echo "${bagJson}" | jq -r '.data.bucket')
    pcdFlag=$(echo "${bagJson}" | jq -r '.data.pcdFlag')
    nasLvizPath=$(echo "${bagJson}" | jq -r '.data.nasLvizPath')
    echo "recordDate: ${recordDate}"
    echo "carId: ${carId}"
    echo "bagName: ${bagName}"
    echo "bagPath: ${bagPath}"
    echo "pcdFlag: ${pcdFlag}"
    echo "nasLvizPath: ${nasLvizPath}"
    # 判断是否有新的bucket
    if [ -z "$bucketNew" ]; then
      bucket=$bucketNew
    fi
    if [ -z "$bagPath" ]; then
      bagPath="common-ad4-qa/roadtest/${recordDate}/${carId}/${bagName}"
    fi
    bagJson=$(curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":11}" "$SERVER_ADDR/bag/upsert")
    code=$(echo "${bagJson}" | jq -r '.code')
    if [ $code -ne 0 ]; then
        echo "${bagName} is converting! Please reconvert after converted!"
        rm -rf ./lviz.log
        continue
    fi
    download_file $bucket ${bagPath} ./
    bagDir=$(pwd)
    if [ ! -f "${bagDir}/${bagName}" ]; then
          bagPath="common-ad4-qa/roadtest/${recordDate}/${carId}/${bagName}"
          download_file $bucket ${bagPath} ./
          if [ ! -f "${bagDir}/${bagName}" ]; then
            echo "${bagDir}/${bagName} download failed!"
            curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":13}" "$SERVER_ADDR/bag/upsert"
            mkdir -p "${nasLvizPath}"
            mv ./lviz.log "${nasLvizPath}"
            upload_lviz_log $bucket $nasLvizPath $recordDate $carId
            rm -rf "${nasLvizPath}"
            continue
          fi
    fi
    touch /tmp/lviz.log
    echo "start get h265 images"
    python3 /lviz-real-time/examples/scenarios/get_imgs.py --bag_path="${bagDir}/${bagName}" --output_path=/tmp 2>&1 | tee -a /tmp/lviz.log
    echo "start convert!"
    python3 /lviz-real-time/python2/reindex_rosbag.py "${bagDir}/${bagName}" 2>&1 | tee -a /tmp/lviz.log
    cd /tmp/
    echo "start convert!"
    cd /lviz-real-time/examples/
    if [ "$pcdFlag" = '11' ]; then
      lvizAdditionalParam="${lvizAdditionalParam} --lc"
    elif [ "$pcdFlag" = '12' ]; then
      lvizAdditionalParam="${lvizAdditionalParam} --lm"
    elif [ "$pcdFlag" = '13' ]; then
      lvizAdditionalParam="${lvizAdditionalParam} --rt"
    fi
    echo "python3 main.py -i "${bagDir}/${bagName}" -o "${nasLvizPath}" ${lvizAdditionalParam} 2>&1 | tee -a /tmp/lviz.log"
    # 执行lviz转换主函数
    python3 main.py -i "${bagDir}/${bagName}" -o "${nasLvizPath}" ${lvizAdditionalParam} 2>&1 | tee -a /tmp/lviz.log
    rm -rf ./lviz.log
    # 根据是否有0-frame判断lviz转换是否成功
    if [ -d "${nasLvizPath}" -a -f "${nasLvizPath}/0-frame.json" ]; then
        echo "convert ${nasLvizPath} success!"
        mv /tmp/lviz.log "${nasLvizPath}"
        # upload to oss
        lvizBaseName=$(basename "${nasLvizPath}")
        if [ ${carId} == "world_sim" ]; then
          upload_folder $bucket "${nasLvizPath}" "lviz_data/world_sim/${recordDate}/${carId}" ${lvizBaseName}
        else
          upload_folder $bucket "${nasLvizPath}" "lviz_data/${recordDate}/${carId}" ${lvizBaseName}
        fi
        # configJson写入数据库
        if [ -f "${nasLvizPath}/config.json" ]; then
          configJson=$(cat "${nasLvizPath}/config.json")
          configJson2=$(echo ${configJson} |sed 's/'\"/\''/g')
          curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":9,\"configJson\":\"${configJson2}\"}" "$SERVER_ADDR/bag/upsert"
        else
          curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":9}" "$SERVER_ADDR/bag/upsert"
        fi
        # 是否回调接口
        if [ -z "$CALLBACK_URL" ]; then
          curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"success\":1,\"url\":\"127.0.0.1:8080/?type=json&path=${nasLvizPath}\"}" "$CALLBACK_URL"
        fi
        rm -rf "${bagDir}/${bagName}"
        rm -rf "${nasLvizPath}"
        rm -rf /tmp/images
    else
      # 转换失败只上传日志，不清空上次生成的全部json文件
      rm -rf "${nasLvizPath}/*"
      mv /tmp/lviz.log "${nasLvizPath}"
      lvizBaseName=$(basename "${nasLvizPath}")
      echo "dir_info" $bucket "${nasLvizPath}" "lviz_data/${recordDate}/${carId}" ${lvizBaseName}
      upload_folder $bucket "${nasLvizPath}" "lviz_data/${recordDate}/${carId}" ${lvizBaseName}
      if [ -f "${nasLvizPath}/config.json" ]; then
        configJson=$(cat "${nasLvizPath}/config.json")
        configJson2=$(echo ${configJson} |sed 's/'\"/\''/g')
        curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":7,\"configJson\":\"${configJson2}\"}" "$SERVER_ADDR/bag/upsert"
      else
        curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"state\":7}" "$SERVER_ADDR/bag/upsert"
      fi
      if [ -z "$CALLBACK_URL" ]; then
        curl -X POST -H  "Accept:*/*" -H  "Request-Origion:Knife4j" -H  "Content-Type:application/json" -d "{\"name\":\"${bagName}\",\"success\":1,\"url\":\"127.0.0.1:8080/?type=json&path=${nasLvizPath}\"}" "$CALLBACK_URL"
      fi
      echo "convert error!"
      rm -rf "${bagDir}/${bagName}"
      rm -rf "${nasLvizPath}"
      rm -rf /tmp/images
      continue
    fi
done

