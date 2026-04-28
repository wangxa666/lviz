#!/bin/bash

version=$(date +%Y%m%d%H%M)
commitid=$(git rev-parse --short HEAD)

echo "======================================================================================================"
echo "Finally tag:common-${version}-${commitid}"
echo "Aliyun: registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:common-${version}-${commitid}"
echo "======================================================================================================"
echo "current version: registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:common-${version}-${commitid}" >> version.txt
docker build -t registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:common-${version}-${commitid} -f Dockerfile .


# 清理环境
rm -rf build
rm -rf version.txt
# 不保存python文件的修改
git stash

while true
do
	read -r -p "Are You Sure To Push registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:latest-images ? [Y/n] " input

	case $input in
	    [yY][eE][sS]|[yY])
	    # latest-images镜像
      docker tag registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:common-${version}-${commitid} registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:latest-images
			docker push registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:latest-images
			docker push registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:common-${version}-${commitid}
			break
			;;

	    [nN][oO]|[nN])
			echo "No"
			break
			;;

	    *)
			echo "Invalid input..."
			;;
	esac
done
