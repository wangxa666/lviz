#include <ros/ros.h>
#include <mla_localization_lad_msgs/CarlaEgoVehicleStatus.h>
#include <mla_localization_lad_msgs/MLALocalization.h>

class egoposeConverterNode
{
public:
    egoposeConverterNode()
    {
        ros::NodeHandle nh;
        pub_ = nh.advertise<mla_localization_lad_msgs::MLALocalization>("/mla/egopose", 10);
        sub_ = nh.subscribe("/carla/ego_vehicle/vehicle_status", 10, &egoposeConverterNode::egoposeCallback, this);
        seq_ = 0;
        ROS_INFO("EgoPose Convert node start!!!");
    }

    void egoposeCallback(const mla_localization_lad_msgs::CarlaEgoVehicleStatus::ConstPtr& msg)
    {
        mla_localization_lad_msgs::MLALocalization mla_msg;

        // // Header
        mla_msg.header.stamp = ros::Time::now();
        mla_msg.header.frame_id = "0"; // 0: no frame 1: global frame
        mla_msg.header.seq = seq_++;

        // Meta
        mla_msg.meta.timestamp_us = ros::Time::now().toNSec() / 1000;
        mla_msg.meta.seq = seq_++;

        // // Position (local)
        mla_msg.position.available = 1;  //MLA_POSITION_GLOBAL = 1 MLA_POSITION_LOCAL = 2
        mla_msg.position.position_global.latitude = 2;
        mla_msg.position.position_global.longitude = 3;
        mla_msg.position.position_global.altitude = 4;
        // mla_msg.position.position_local.x = 5;
        // mla_msg.position.position_local.y = 6;
        // mla_msg.position.position_local.z = 7;

        // // Velocity
        mla_msg.velocity.available = 1;
        mla_msg.velocity.angvelocity_local.vx = 2;
        mla_msg.velocity.angvelocity_local.vy = 3;
        mla_msg.velocity.angvelocity_local.vz = 4;

        // // Orientation
        mla_msg.orientation.available = 1; // MLA_EULER_GLOBAL = 1 MLA_QUATERNION_GLOBAL = 2 MLA_EULER_LOCAL = 4 MLA_QUATERNION_LOCAL = 8
        mla_msg.orientation.euler_global.roll = 2;
        mla_msg.orientation.euler_global.pitch = 3;
        mla_msg.orientation.euler_global.yaw = 4;

        mla_msg.orientation.quaternion_local.w = 5;
        mla_msg.orientation.quaternion_local.x = 6;
        mla_msg.orientation.quaternion_local.y = 7;
        mla_msg.orientation.quaternion_local.z = 8;

        // Acceleration
        mla_msg.acceleration.available = 1;
        mla_msg.acceleration.acceleration_global.ae = 2;
        mla_msg.acceleration.acceleration_global.an = 3;
        mla_msg.acceleration.acceleration_global.au = 4;
        //mla_msg.acceleration.available = 2;
        // mla_msg.acceleration.acceleration_ax = 5;
        // mla_msg.acceleration.acceleration_ay = 6;
        // mla_msg.acceleration.acceleration_az = 7;

        //position_std
        mla_msg.position_std.available = 1;
        mla_msg.position_std.pos_std_global.std_pe = 2;
        mla_msg.position_std.pos_std_global.std_pn = 3;
        mla_msg.position_std.pos_std_global.std_pu = 4;

        //velocity_std
        mla_msg.velocity_std.available = 1;
        mla_msg.velocity_std.vel_std_global.std_ve = 2;
        mla_msg.velocity_std.vel_std_global.std_vn = 3;
        mla_msg.velocity_std.vel_std_global.std_vu = 4;

        //angular_velocity_std
        mla_msg.angular_velocity_std.available = 1;
        mla_msg.angular_velocity_std.angvel_std_local.std_vx = 2;
        mla_msg.angular_velocity_std.angvel_std_local.std_vy = 3;
        mla_msg.angular_velocity_std.angvel_std_local.std_vz = 4;

        //orientation_data
        mla_msg.orientation_data.available = 1;
        mla_msg.orientation_data.ori_std_xyz.std_faix = 2;
        mla_msg.orientation_data.ori_std_xyz.std_faiy = 3;
        mla_msg.orientation_data.ori_std_xyz.std_faiz = 4;

        //acceleration_std
        mla_msg.acceleration_std.available = 1;
        mla_msg.acceleration_std.acc_std_global.std_ae = 2;
        mla_msg.acceleration_std.acc_std_global.std_an = 3;
        mla_msg.acceleration_std.acc_std_global.std_au = 4;

        // Status
        mla_msg.status.available = 1;
        mla_msg.status.status_info.quality = 2;
        mla_msg.status.status_info.common = 3;
        mla_msg.status.status_info.extended = 4;
        mla_msg.status.status_info.type = 5;

        // Transform
        mla_msg.transform.available = 1;
        mla_msg.transform.transform_llh_to_boot.transform_q.w = 2;
        mla_msg.transform.transform_llh_to_boot.transform_q.x = 3;
        mla_msg.transform.transform_llh_to_boot.transform_q.y = 4;
        mla_msg.transform.transform_llh_to_boot.transform_q.z = 5;

        // Pose Detail
        mla_msg.pose_detail.available = 1;
        mla_msg.pose_detail.pose_detail_info.available = 2;
        mla_msg.pose_detail.pose_detail_info.is_keyframe = 3;
        mla_msg.pose_detail.pose_detail_info.has_scale = 4;
        mla_msg.pose_detail.pose_detail_info.pose_type = 5;

        // road_lane_id_info
        mla_msg.road_lane_id_info.ur_id = 1;
        mla_msg.road_lane_id_info.tile_id = 2;
        mla_msg.road_lane_id_info.road_count = 3;
        mla_msg.road_lane_id_info.lane_id = 4;
        mla_msg.road_lane_id_info.reserved = 5;

        //reserved
        mla_msg.reserved.available = 1;
        mla_msg.reserved.reserved_data.push_back(2);


        // Publish the message
        pub_.publish(mla_msg);

        // Log the published message

        // ROS_INFO("Published EgoPose message with seq: %d", seq_);
    }

private:
    ros::Publisher pub_;
    ros::Subscriber sub_;
    int seq_;
};

int main(int argc, char** argv)
{
    ros::init(argc, argv, "egopose_converter_node");
    egoposeConverterNode node;
    ros::spin();
    return 0;
}
