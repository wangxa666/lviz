; Auto-generated. Do not edit!


(cl:in-package mla_localization_lad_msgs-msg)


;//! \htmlinclude MLARoadLaneIdInfo.msg.html

(cl:defclass <MLARoadLaneIdInfo> (roslisp-msg-protocol:ros-message)
  ((ur_id
    :reader ur_id
    :initarg :ur_id
    :type cl:fixnum
    :initform 0)
   (tile_id
    :reader tile_id
    :initarg :tile_id
    :type cl:integer
    :initform 0)
   (road_count
    :reader road_count
    :initarg :road_count
    :type cl:integer
    :initform 0)
   (lane_id
    :reader lane_id
    :initarg :lane_id
    :type cl:integer
    :initform 0)
   (reserved
    :reader reserved
    :initarg :reserved
    :type cl:fixnum
    :initform 0))
)

(cl:defclass MLARoadLaneIdInfo (<MLARoadLaneIdInfo>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <MLARoadLaneIdInfo>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'MLARoadLaneIdInfo)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name mla_localization_lad_msgs-msg:<MLARoadLaneIdInfo> is deprecated: use mla_localization_lad_msgs-msg:MLARoadLaneIdInfo instead.")))

(cl:ensure-generic-function 'ur_id-val :lambda-list '(m))
(cl:defmethod ur_id-val ((m <MLARoadLaneIdInfo>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:ur_id-val is deprecated.  Use mla_localization_lad_msgs-msg:ur_id instead.")
  (ur_id m))

(cl:ensure-generic-function 'tile_id-val :lambda-list '(m))
(cl:defmethod tile_id-val ((m <MLARoadLaneIdInfo>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:tile_id-val is deprecated.  Use mla_localization_lad_msgs-msg:tile_id instead.")
  (tile_id m))

(cl:ensure-generic-function 'road_count-val :lambda-list '(m))
(cl:defmethod road_count-val ((m <MLARoadLaneIdInfo>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:road_count-val is deprecated.  Use mla_localization_lad_msgs-msg:road_count instead.")
  (road_count m))

(cl:ensure-generic-function 'lane_id-val :lambda-list '(m))
(cl:defmethod lane_id-val ((m <MLARoadLaneIdInfo>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:lane_id-val is deprecated.  Use mla_localization_lad_msgs-msg:lane_id instead.")
  (lane_id m))

(cl:ensure-generic-function 'reserved-val :lambda-list '(m))
(cl:defmethod reserved-val ((m <MLARoadLaneIdInfo>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:reserved-val is deprecated.  Use mla_localization_lad_msgs-msg:reserved instead.")
  (reserved m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <MLARoadLaneIdInfo>) ostream)
  "Serializes a message object of type '<MLARoadLaneIdInfo>"
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'ur_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'ur_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'tile_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'tile_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'tile_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'tile_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'road_count)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'road_count)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'road_count)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'road_count)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'lane_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'lane_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'lane_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'lane_id)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'reserved)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'reserved)) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <MLARoadLaneIdInfo>) istream)
  "Deserializes a message object of type '<MLARoadLaneIdInfo>"
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'ur_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'ur_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'tile_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'tile_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'tile_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'tile_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'road_count)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'road_count)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'road_count)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'road_count)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'lane_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'lane_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'lane_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'lane_id)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'reserved)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'reserved)) (cl:read-byte istream))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<MLARoadLaneIdInfo>)))
  "Returns string type for a message object of type '<MLARoadLaneIdInfo>"
  "mla_localization_lad_msgs/MLARoadLaneIdInfo")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'MLARoadLaneIdInfo)))
  "Returns string type for a message object of type 'MLARoadLaneIdInfo"
  "mla_localization_lad_msgs/MLARoadLaneIdInfo")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<MLARoadLaneIdInfo>)))
  "Returns md5sum for a message object of type '<MLARoadLaneIdInfo>"
  "6401b02517079499dbfd18d5fa820bef")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'MLARoadLaneIdInfo)))
  "Returns md5sum for a message object of type 'MLARoadLaneIdInfo"
  "6401b02517079499dbfd18d5fa820bef")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<MLARoadLaneIdInfo>)))
  "Returns full string definition for message of type '<MLARoadLaneIdInfo>"
  (cl:format cl:nil "#MSG: mla_localization_lad_msgs/MLARoadLaneIdInfo~%uint16 ur_id~%uint32 tile_id~%uint32 road_count~%uint32 lane_id~%uint16 reserved~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'MLARoadLaneIdInfo)))
  "Returns full string definition for message of type 'MLARoadLaneIdInfo"
  (cl:format cl:nil "#MSG: mla_localization_lad_msgs/MLARoadLaneIdInfo~%uint16 ur_id~%uint32 tile_id~%uint32 road_count~%uint32 lane_id~%uint16 reserved~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <MLARoadLaneIdInfo>))
  (cl:+ 0
     2
     4
     4
     4
     2
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <MLARoadLaneIdInfo>))
  "Converts a ROS message object to a list"
  (cl:list 'MLARoadLaneIdInfo
    (cl:cons ':ur_id (ur_id msg))
    (cl:cons ':tile_id (tile_id msg))
    (cl:cons ':road_count (road_count msg))
    (cl:cons ':lane_id (lane_id msg))
    (cl:cons ':reserved (reserved msg))
))
