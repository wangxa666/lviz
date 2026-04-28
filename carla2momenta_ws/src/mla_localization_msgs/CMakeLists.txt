cmake_minimum_required(VERSION 3.0.2)
project(mla_localization_lad_msgs)


## Find catkin macros and libraries
find_package(catkin REQUIRED COMPONENTS
  roscpp
  sensor_msgs
  message_generation
  geometry_msgs
)

## Add message files
add_message_files(
  FILES
  MLAImu.msg
  MLAImuMeta.msg
  MLAImuInfo.msg
  MLAImuBasic.msg

  Header.msg
  MLA_LLHTOBootTransform.msg
  MLAAcceleration.msg
  MLAAngularVelocity.msg
  MLAEulerOrientation.msg
  MLAGlobalAcceleration.msg
  MLAGlobalPosition.msg
  MLAGlobalPosition.msg
  MLAGlobalVelocity.msg
  MLALocalAcceleration.msg
  MLALocalAngularVelocity.msg
  MLALocalization.msg
  MLALocalPosition.msg
  MLALocalVelocity.msg
  MLAPoseDetail.msg
  MLAPosition.msg
  MLAQuaternionOrientation.msg
  MLARoadLaneIdInfo.msg
  MLAStatus.msg
  MLAStatusInfo.msg
  MLATransform.msg
  MLAVelocity.msg
  MLAQuaternion.msg
  MLALocalizationMeta.msg
  MLAPositionStd.msg
  MLAAngularVelocityStd.msg
  MLAOrientationStd.msg
  MLAAccelerationStd.msg
  CarlaEgoVehicleStatus.msg
  CarlaEgoVehicleControl.msg
  MLAOrientation.msg
  MLAPoseDetailInfo.msg
  MLAPosLocal.msg
  MLAPosGlobal.msg
  MLAAccelerationStd.msg
  MLAAccStdLocal.msg
  MLAAngVelStdLocal.msg
  MLAVelStdGlobal.msg
  MLAVelStdLocal.msg
  MLAPosStdGlobal.msg
  MLAPosStdLocal.msg
  MLAEuler.msg
  MLAAngVelLocal.msg
  MLAReserved.msg
  MLAVelocityStd.msg
  MLAOriStdXyz.msg
  MLAAccStdGlobal.msg
  MLAAccGlobal.msg
  MLAAccLocal.msg
  MLATransformInfo.msg
)

## Generate messages
generate_messages(
  DEPENDENCIES
  std_msgs
  geometry_msgs
)

catkin_package(
  CATKIN_DEPENDS message_runtime
)

## Include directories
include_directories(
  ${catkin_INCLUDE_DIRS}
)

## Add the executable
add_executable(imu_converter_node src/imu_converter_node.cpp)
target_link_libraries(imu_converter_node ${catkin_LIBRARIES})
add_dependencies(imu_converter_node ${${PROJECT_NAME}_EXPORTED_TARGETS} ${catkin_EXPORTED_TARGETS})

add_executable(egopose_converter_node src/egopose_converter_node.cpp)
target_link_libraries(egopose_converter_node ${catkin_LIBRARIES})
add_dependencies(egopose_converter_node ${${PROJECT_NAME}_EXPORTED_TARGETS} ${catkin_EXPORTED_TARGETS})