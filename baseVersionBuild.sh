#!/bin/bash
echo "======================================================================================================"
echo "registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:base  is bulding!!!!!!"
echo "======================================================================================================"
docker build -t registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:base -f DockerfileBase .

while true
do
	read -r -p "Are You Sure To Push registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:base ? [Y/n] " input

	case $input in
	    [yY][eE][sS]|[yY])
			docker push registry.cn-hangzhou.aliyuncs.com/wxa/lviz-converter:base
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
