import subprocess
import sys
import rosbag

source_bag = sys.argv[1]
try:
    bag = rosbag.Bag(source_bag, 'r')
except rosbag.bag.ROSBagUnindexedException:
    print('Unindexed bag error! Trying to reindex it...')
    # reindex bag
    subprocess.run(["rosbag", "reindex", source_bag])
    print('reindex successed')