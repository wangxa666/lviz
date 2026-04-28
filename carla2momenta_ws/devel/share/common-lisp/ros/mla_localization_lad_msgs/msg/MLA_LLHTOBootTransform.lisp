; Auto-generated. Do not edit!


(cl:in-package mla_localization_lad_msgs-msg)


;//! \htmlinclude MLA_LLHTOBootTransform.msg.html

(cl:defclass <MLA_LLHTOBootTransform> (roslisp-msg-protocol:ros-message)
  ((transform_q
    :reader transform_q
    :initarg :transform_q
    :type mla_localization_lad_msgs-msg:MLAQuaternion
    :initform (cl:make-instance 'mla_localization_lad_msgs-msg:MLAQuaternion))
   (transform_t
    :reader transform_t
    :initarg :transform_t
    :type mla_localization_lad_msgs-msg:MLALocalPosition
    :initform (cl:make-instance 'mla_localization_lad_msgs-msg:MLALocalPosition))
   (transform_center
    :reader transform_center
    :initarg :transform_center
    :type mla_localization_lad_msgs-msg:MLAGlobalPosition
    :initform (cl:make-instance 'mla_localization_lad_msgs-msg:MLAGlobalPosition)))
)

(cl:defclass MLA_LLHTOBootTransform (<MLA_LLHTOBootTransform>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <MLA_LLHTOBootTransform>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'MLA_LLHTOBootTransform)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name mla_localization_lad_msgs-msg:<MLA_LLHTOBootTransform> is deprecated: use mla_localization_lad_msgs-msg:MLA_LLHTOBootTransform instead.")))

(cl:ensure-generic-function 'transform_q-val :lambda-list '(m))
(cl:defmethod transform_q-val ((m <MLA_LLHTOBootTransform>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:transform_q-val is deprecated.  Use mla_localization_lad_msgs-msg:transform_q instead.")
  (transform_q m))

(cl:ensure-generic-function 'transform_t-val :lambda-list '(m))
(cl:defmethod transform_t-val ((m <MLA_LLHTOBootTransform>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:transform_t-val is deprecated.  Use mla_localization_lad_msgs-msg:transform_t instead.")
  (transform_t m))

(cl:ensure-generic-function 'transform_center-val :lambda-list '(m))
(cl:defmethod transform_center-val ((m <MLA_LLHTOBootTransform>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader mla_localization_lad_msgs-msg:transform_center-val is deprecated.  Use mla_localization_lad_msgs-msg:transform_center instead.")
  (transform_center m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <MLA_LLHTOBootTransform>) ostream)
  "Serializes a message object of type '<MLA_LLHTOBootTransform>"
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'transform_q) ostream)
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'transform_t) ostream)
  (roslisp-msg-protocol:serialize (cl:slot-value msg 'transform_center) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <MLA_LLHTOBootTransform>) istream)
  "Deserializes a message object of type '<MLA_LLHTOBootTransform>"
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'transform_q) istream)
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'transform_t) istream)
  (roslisp-msg-protocol:deserialize (cl:slot-value msg 'transform_center) istream)
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<MLA_LLHTOBootTransform>)))
  "Returns string type for a message object of type '<MLA_LLHTOBootTransform>"
  "mla_localization_lad_msgs/MLA_LLHTOBootTransform")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'MLA_LLHTOBootTransform)))
  "Returns string type for a message object of type 'MLA_LLHTOBootTransform"
  "mla_localization_lad_msgs/MLA_LLHTOBootTransform")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<MLA_LLHTOBootTransform>)))
  "Returns md5sum for a message object of type '<MLA_LLHTOBootTransform>"
  "a71623f72ebed93da4f6adb79297fa2b")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'MLA_LLHTOBootTransform)))
  "Returns md5sum for a message object of type 'MLA_LLHTOBootTransform"
  "a71623f72ebed93da4f6adb79297fa2b")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<MLA_LLHTOBootTransform>)))
  "Returns full string definition for message of type '<MLA_LLHTOBootTransform>"
  (cl:format cl:nil "MLAQuaternion transform_q~%MLALocalPosition transform_t~%MLAGlobalPosition transform_center~%~%================================================================================~%MSG: mla_localization_lad_msgs/MLAQuaternion~%#MSG: mla_localization_lad_msgs/MLAQuaternion~%float64 w~%float64 x~%float64 y~%float64 z~%================================================================================~%MSG: mla_localization_lad_msgs/MLALocalPosition~%float64 x~%float64 y~%float64 z~%#用于表示本地坐标系中的位置。~%================================================================================~%MSG: mla_localization_lad_msgs/MLAGlobalPosition~%float64 latitude~%float64 longitude~%float64 altitude~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'MLA_LLHTOBootTransform)))
  "Returns full string definition for message of type 'MLA_LLHTOBootTransform"
  (cl:format cl:nil "MLAQuaternion transform_q~%MLALocalPosition transform_t~%MLAGlobalPosition transform_center~%~%================================================================================~%MSG: mla_localization_lad_msgs/MLAQuaternion~%#MSG: mla_localization_lad_msgs/MLAQuaternion~%float64 w~%float64 x~%float64 y~%float64 z~%================================================================================~%MSG: mla_localization_lad_msgs/MLALocalPosition~%float64 x~%float64 y~%float64 z~%#用于表示本地坐标系中的位置。~%================================================================================~%MSG: mla_localization_lad_msgs/MLAGlobalPosition~%float64 latitude~%float64 longitude~%float64 altitude~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <MLA_LLHTOBootTransform>))
  (cl:+ 0
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'transform_q))
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'transform_t))
     (roslisp-msg-protocol:serialization-length (cl:slot-value msg 'transform_center))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <MLA_LLHTOBootTransform>))
  "Converts a ROS message object to a list"
  (cl:list 'MLA_LLHTOBootTransform
    (cl:cons ':transform_q (transform_q msg))
    (cl:cons ':transform_t (transform_t msg))
    (cl:cons ':transform_center (transform_center msg))
))
