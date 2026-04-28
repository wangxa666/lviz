#include <ros/ros.h>
#include <sensor_msgs/Imu.h>
#include <mla_localization_lad_msgs/MLAImu.h>
#include <mla_localization_lad_msgs/MLAImuMeta.h>
#include <mla_localization_lad_msgs/MLAImuInfo.h>
#include <mla_localization_lad_msgs/MLAImuBasic.h>


class ImuConverterNode
{
public:
    ImuConverterNode()
    {
        // Initialize the ROS node
        ROS_INFO("Trying to initialize ROS node...");
        ros::NodeHandle nh;
        ROS_INFO("ROS node initialized successfully.");

        // Publisher
        pub_ = nh.advertise<mla_localization_lad_msgs::MLAImu>("/sensor/imu", 10);

        // Subscriber
        sub_ = nh.subscribe("/carla/ego_vehicle/imu", 10, &ImuConverterNode::imuCallback, this);

        seq_ = 0;
        ROS_INFO("IMU convert node start!!!");
    }

    void imuCallback(const sensor_msgs::Imu::ConstPtr& imu_msg)
    {
        mla_localization_lad_msgs::MLAImu mla_msg;

        // Header
        mla_msg.header = imu_msg->header;

        // Meta
        mla_msg.meta.timestamp_us = static_cast<int64_t>(imu_msg->header.stamp.toSec() * 1e6);
        mla_msg.meta.seq = seq_;

        // Info
        mla_msg.info.available = mla_localization_lad_msgs::MLAImuInfo::MLA_IMU_BASIC;

        // Basic IMU data
        mla_localization_lad_msgs::MLAImuBasic imu_data;
        imu_data.accx = imu_msg->linear_acceleration.x;
        imu_data.accy = imu_msg->linear_acceleration.y;
        imu_data.accz = imu_msg->linear_acceleration.z;
        imu_data.gyrox = imu_msg->angular_velocity.x;
        imu_data.gyroy = imu_msg->angular_velocity.y;
        imu_data.gyroz = imu_msg->angular_velocity.z;
        imu_data.temperature = 0.0;  // No temperature data, set to default value

        mla_msg.info.imu_data_basic = imu_data;
#if 0
        ROS_INFO_STREAM("IMU Msg [Seq: " << mla_msg.meta.seq 
                << ", Time(us): " << mla_msg.meta.timestamp_us << "]\n"
                << "  Acc:  [" << imu_data.accx << ", " << imu_data.accy << ", " << imu_data.accz << "]\n"
                << "  Gyro: [" << imu_data.gyrox << ", " << imu_data.gyroy << ", " << imu_data.gyroz << "]");
#endif
        pub_.publish(mla_msg);
        seq_++;
    }

private:
    ros::Publisher pub_;
    ros::Subscriber sub_;
    int seq_;
};

int main(int argc, char** argv)
{
    ros::init(argc, argv, "imu_converter_node");

    ImuConverterNode imu_converter_node;

    ros::spin();

    return 0;
}
