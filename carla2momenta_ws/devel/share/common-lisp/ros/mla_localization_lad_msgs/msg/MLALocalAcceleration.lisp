; Auto-generated. Do not edit!


(cl:in-package mla_localization_lad_msgs-msg)


;//! \htmlinclude MLALocalAcceleration.msg.html

(cl:defclass <MLALocalAcceleration> (roslisp-msg-protocol:ros-message)
  ((ax
    :reader ax
    :initarg :ax
    :type cl:float
    :initform 0.0)
   (ay
    :reader ay
    :initarg :ay
    :type cl:float
    :initform 0.0)
   (az
    :reader az
    :initarg :az
    :type cl:float
    :initform 0.0))
)

(cl:defclass MLALocalAcceleration (<MLALocalAcceleration>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <MLALocalAcceleration>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'MLALocalAcceleration)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name mla_localization_lad_msgs-msg:<MLALocalAcceleration> is deprecated: use mla_localization_lad_msgs-msg:MLALocalAcceleration instead.")))

(cl:ensure-generic-function 'ax-val :lambda-list '(m))
(cl:defmethod ax-val ((m <MLALocalAcceleration>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:ax-val is deprecated.  Use mla_localization_lad_msgs-msg:ax instead.")
  (ax m))

(cl:ensure-generic-function 'ay-val :lambda-list '(m))
(cl:defmethod ay-val ((m <MLALocalAcceleration>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:ay-val is deprecated.  Use mla_localization_lad_msgs-msg:ay instead.")
  (ay m))

(cl:ensure-generic-function 'az-val :lambda-list '(m))
(cl:defmethod az-val ((m <MLALocalAcceleration>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:az-val is deprecated.  Use mla_localization_lad_msgs-msg:az instead.")
  (az m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <MLALocalAcceleration>) ostream)
  "Serializes a message object of type '<MLALocalAcceleration>"
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'ax))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'ay))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
  (cl:let ((bits (roslisp-utils:encode-double-float-bits (cl:slot-value msg 'az))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 32) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 40) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 48) bits) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 56) bits) ostream))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <MLALocalAcceleration>) istream)
  "Deserializes a message object of type '<MLALocalAcceleration>"
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'ax) (roslisp-utils:decode-double-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'ay) (roslisp-utils:decode-double-float-bits bits)))
    (cl:let ((bits 0))
      (cl:setf (cl:ldb (cl:byte 8 0) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 32) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 40) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 48) bits) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 56) bits) (cl:read-byte istream))
    (cl:setf (cl:slot-value msg 'az) (roslisp-utils:decode-double-float-bits bits)))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<MLALocalAcceleration>)))
  "Returns string type for a message object of type '<MLALocalAcceleration>"
  "mla_localization_lad_msgs/MLALocalAcceleration")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'MLALocalAcceleration)))
  "Returns string type for a message object of type 'MLALocalAcceleration"
  "mla_localization_lad_msgs/MLALocalAcceleration")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<MLALocalAcceleration>)))
  "Returns md5sum for a message object of type '<MLALocalAcceleration>"
  "271a8351f08a1993852d2e5e55f1efa1")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'MLALocalAcceleration)))
  "Returns md5sum for a message object of type 'MLALocalAcceleration"
  "271a8351f08a1993852d2e5e55f1efa1")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<MLALocalAcceleration>)))
  "Returns full string definition for message of type '<MLALocalAcceleration>"
  (cl:format cl:nil "float64 ax~%float64 ay~%float64 az~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'MLALocalAcceleration)))
  "Returns full string definition for message of type 'MLALocalAcceleration"
  (cl:format cl:nil "float64 ax~%float64 ay~%float64 az~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <MLALocalAcceleration>))
  (cl:+ 0
     8
     8
     8
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <MLALocalAcceleration>))
  "Converts a ROS message object to a list"
  (cl:list 'MLALocalAcceleration
    (cl:cons ':ax (ax msg))
    (cl:cons ':ay (ay msg))
    (cl:cons ':az (az msg))
))
