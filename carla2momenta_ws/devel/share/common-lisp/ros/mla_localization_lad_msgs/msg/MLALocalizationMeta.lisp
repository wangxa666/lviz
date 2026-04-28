; Auto-generated. Do not edit!


(cl:in-package mla_localization_lad_msgs-msg)


;//! \htmlinclude MLALocalizationMeta.msg.html

(cl:defclass <MLALocalizationMeta> (roslisp-msg-protocol:ros-message)
  ((timestamp_us
    :reader timestamp_us
    :initarg :timestamp_us
    :type cl:integer
    :initform 0)
   (seq
    :reader seq
    :initarg :seq
    :type cl:integer
    :initform 0))
)

(cl:defclass MLALocalizationMeta (<MLALocalizationMeta>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <MLALocalizationMeta>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'MLALocalizationMeta)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name mla_localization_lad_msgs-msg:<MLALocalizationMeta> is deprecated: use mla_localization_lad_msgs-msg:MLALocalizationMeta instead.")))

(cl:ensure-generic-function 'timestamp_us-val :lambda-list '(m))
(cl:defmethod timestamp_us-val ((m <MLALocalizationMeta>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:timestamp_us-val is deprecated.  Use mla_localization_lad_msgs-msg:timestamp_us instead.")
  (timestamp_us m))

(cl:ensure-generic-function 'seq-val :lambda-list '(m))
(cl:defmethod seq-val ((m <MLALocalizationMeta>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:seq-val is deprecated.  Use mla_localization_lad_msgs-msg:seq instead.")
  (seq m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <MLALocalizationMeta>) ostream)
  "Serializes a message object of type '<MLALocalizationMeta>"
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 32) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 40) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 48) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 56) (cl:slot-value msg 'timestamp_us)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 32) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 40) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 48) (cl:slot-value msg 'seq)) ostream)
  (cl:write-byte (cl:ldb (cl:byte 8 56) (cl:slot-value msg 'seq)) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <MLALocalizationMeta>) istream)
  "Deserializes a message object of type '<MLALocalizationMeta>"
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 32) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 40) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 48) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 56) (cl:slot-value msg 'timestamp_us)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 0) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 8) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 16) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 24) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 32) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 40) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 48) (cl:slot-value msg 'seq)) (cl:read-byte istream))
    (cl:setf (cl:ldb (cl:byte 8 56) (cl:slot-value msg 'seq)) (cl:read-byte istream))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<MLALocalizationMeta>)))
  "Returns string type for a message object of type '<MLALocalizationMeta>"
  "mla_localization_lad_msgs/MLALocalizationMeta")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'MLALocalizationMeta)))
  "Returns string type for a message object of type 'MLALocalizationMeta"
  "mla_localization_lad_msgs/MLALocalizationMeta")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<MLALocalizationMeta>)))
  "Returns md5sum for a message object of type '<MLALocalizationMeta>"
  "b4492f5a97b4207064078261b17a4e9b")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'MLALocalizationMeta)))
  "Returns md5sum for a message object of type 'MLALocalizationMeta"
  "b4492f5a97b4207064078261b17a4e9b")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<MLALocalizationMeta>)))
  "Returns full string definition for message of type '<MLALocalizationMeta>"
  (cl:format cl:nil "#MSG: mla_localization_lad_msgs/MLALocalizationMeta~%uint64 timestamp_us~%uint64 seq~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'MLALocalizationMeta)))
  "Returns full string definition for message of type 'MLALocalizationMeta"
  (cl:format cl:nil "#MSG: mla_localization_lad_msgs/MLALocalizationMeta~%uint64 timestamp_us~%uint64 seq~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <MLALocalizationMeta>))
  (cl:+ 0
     8
     8
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <MLALocalizationMeta>))
  "Converts a ROS message object to a list"
  (cl:list 'MLALocalizationMeta
    (cl:cons ':timestamp_us (timestamp_us msg))
    (cl:cons ':seq (seq msg))
))
