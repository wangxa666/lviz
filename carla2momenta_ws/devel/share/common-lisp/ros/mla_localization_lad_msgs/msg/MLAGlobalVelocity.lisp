; Auto-generated. Do not edit!


(cl:in-package mla_localization_lad_msgs-msg)


;//! \htmlinclude MLAGlobalVelocity.msg.html

(cl:defclass <MLAGlobalVelocity> (roslisp-msg-protocol:ros-message)
  ((ve
    :reader ve
    :initarg :ve
    :type cl:float
    :initform 0.0)
   (vn
    :reader vn
    :initarg :vn
    :type cl:float
    :initform 0.0)
   (vu
    :reader vu
    :initarg :vu
    :type cl:float
    :initform 0.0))
)

(cl:defclass MLAGlobalVelocity (<MLAGlobalVelocity>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <MLAGlobalVelocity>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'MLAGlobalVelocity)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name mla_localization_lad_msgs-msg:<MLAGlobalVelocity> is deprecated: use mla_localization_lad_msgs-msg:MLAGlobalVelocity instead.")))

(cl:ensure-generic-function 've-val :lambda-list '(m))
(cl:defmethod ve-val ((m <MLAGlobalVelocity>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:ve-val is deprecated.  Use mla_localization_lad_msgs-msg:ve instead.")
  (ve m))

(cl:ensure-generic-function 'vn-val :lambda-list '(m))
(cl:defmethod vn-val ((m <MLAGlobalVelocity>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:vn-val is deprecated.  Use mla_localization_lad_msgs-msg:vn instead.")
  (vn m))

(cl:ensure-generic-function 'vu-val :lambda-list '(m))
(cl:defmethod vu-val ((m <MLAGlobalVelocity>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:vu-val is deprecated.  Use mla_localization_lad_msgs-msg:vu instead.")
  (vu m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <MLAGlobalVelocity>) ostream)
  "Serializes a message object of type '<MLAGlobalVelocity>"
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 've))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'vn))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'vu))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <MLAGlobalVelocity>) istream)
  "Deserializes a message object of type '<MLAGlobalVelocity>"
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 've) (roslisp-utils:decode-double-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'vn) (roslisp-utils:decode-double-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'vu) (roslisp-utils:decode-double-float-bits bits)))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<MLAGlobalVelocity>)))
  "Returns string type for a message object of type '<MLAGlobalVelocity>"
  "mla_localization_lad_msgs/MLAGlobalVelocity")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'MLAGlobalVelocity)))
  "Returns string type for a message object of type 'MLAGlobalVelocity"
  "mla_localization_lad_msgs/MLAGlobalVelocity")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<MLAGlobalVelocity>)))
  "Returns md5sum for a message object of type '<MLAGlobalVelocity>"
  "1b16a288a0ff22beae511ece39b20beb")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'MLAGlobalVelocity)))
  "Returns md5sum for a message object of type 'MLAGlobalVelocity"
  "1b16a288a0ff22beae511ece39b20beb")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<MLAGlobalVelocity>)))
  "Returns full string definition for message of type '<MLAGlobalVelocity>"
  (cl:format cl:nil "float64 ve  # 东向速度~%float64 vn  # 北向速度~%float64 vu  # 上向速度~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'MLAGlobalVelocity)))
  "Returns full string definition for message of type 'MLAGlobalVelocity"
  (cl:format cl:nil "float64 ve  # 东向速度~%float64 vn  # 北向速度~%float64 vu  # 上向速度~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <MLAGlobalVelocity>))
  (cl:+ 0
     8
     8
     8
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <MLAGlobalVelocity>))
  "Converts a ROS message object to a list"
  (cl:list 'MLAGlobalVelocity
    (cl:cons ':ve (ve msg))
    (cl:cons ':vn (vn msg))
    (cl:cons ':vu (vu msg))
))
