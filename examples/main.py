import argparse
import offline_converter
import online_converter
import time

if __name__ == '__main__':
    print("The start time of lviz transform in this case:", time.ctime())
    start_time = time.time()
    parser = argparse.ArgumentParser(description='convert rosbag to lviz format json')
    parser.add_argument('-o', dest='output', action='store', help='convert result output dir, only effective at local mode!')
    parser.add_argument('-i', dest='input', action='store', help='rosbag dir to converter, only effective at local mode!')
    parser.add_argument('-s', dest='skips', action='append', help='skip parse topic')
    parser.add_argument('--rt', dest='receive_time_flag', action='store_true', help='take ros receive time as base time series')
    parser.add_argument('--nt', dest='no_truth_flag', action='store_true', help='convert without truth of egopose and fusion')
    parser.add_argument('-pp', dest='ppath', action='store', help='pcd files path')
    parser.add_argument('--live', dest='live', action='store_true', help='if live convert mode')
    parser.add_argument('--port', dest='live_port', action='store', help='websocket port for live mode')

    args = parser.parse_args()
    skips = [] if args.skips is None else args.skips
    live_port = 9999 if args.live_port is None else args.live_port
    if args.live:
        online_converter.skips = skips
        print(
            f"=================live_port={live_port}============线上转换开始=================================", args.live)
        online_converter.main(live_port)
    else:
        print("========================================本地转换开始===================================================")
        offline_converter.skips = skips
        # args.input = '../bag_carla/calar.bag'
        # args.output = 'json_carla'
        # args.ppath = '../pcd_calar'

        # args.input = '../bag_moment/momenta.bag'
        # args.ppath = '../pcd_moment'
        # args.output = '../json_moment'
        # args.output = '../json'
        offline_converter.main(args.input, args.ppath, args.output, args.receive_time_flag, args.no_truth_flag)
    end_time = time.time()
    print("lviz transform cost {}s ...".format(end_time - start_time))
    print("=================================================转换结束==============================================")
