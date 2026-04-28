;; Auto-generated. Do not edit!


(when (boundp 'mla_localization_lad_msgs::MLAVelocity)
  (if (not (find-package "MLA_LOCALIZATION_LAD_MSGS"))
    (make-package "MLA_LOCALIZATION_LAD_MSGS"))
  (shadow 'MLAVelocity (find-package "MLA_LOCALIZATION_LAD_MSGS")))
(unless (find-package "MLA_LOCALIZATION_LAD_MSGS::MLAVELOCITY")
  (make-package "MLA_LOCALIZATION_LAD_MSGS::MLAVELOCITY"))

(in-package "ROS")
;;//! \htmlinclude MLAVelocity.msg.html


(intern "*MLA_ANGVEL_LOCAL*" (find-package "MLA_LOCALIZATION_LAD_MSGS::MLAVELOCITY"))
(shadow '*MLA_ANGVEL_LOCAL* (find-package "MLA_LOCALIZATION_LAD_MSGS::MLAVELOCITY"))
(defconstant mla_localization_lad_msgs::MLAVelocity::*MLA_ANGVEL_LOCAL* 1)

(defun mla_localization_lad_msgs::MLAVelocity-to-symbol (const)
  (cond
        ((= const 1) 'mla_localization_lad_msgs::MLAVelocity::*MLA_ANGVEL_LOCAL*)
        (t nil)))

(defclass mla_localization_lad_msgs::MLAVelocity
  :super ros::object
  :slots (_available _angvelocity_local ))

(defmethod mla_localization_lad_msgs::MLAVelocity
  (:init
   (&key
    ((:available __available) 0)
    ((:angvelocity_local __angvelocity_local) (instance mla_localization_lad_msgs::MLAAngVelLocal :init))
    )
   (send-super :init)
   (setq _available (round __available))
   (setq _angvelocity_local __angvelocity_local)
   self)
  (:available
   (&optional __available)
   (if __available (setq _available __available)) _available)
  (:angvelocity_local
   (&rest __angvelocity_local)
   (if (keywordp (car __angvelocity_local))
       (send* _angvelocity_local __angvelocity_local)
     (progn
       (if __angvelocity_local (setq _angvelocity_local (car __angvelocity_local)))
       _angvelocity_local)))
  (:serialization-length
   ()
   (+
    ;; uint8 _available
    1
    ;; mla_localization_lad_msgs/MLAAngVelLocal _angvelocity_local
    (send _angvelocity_local :serialization-length)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; uint8 _available
       (write-byte _available s)
     ;; mla_localization_lad_msgs/MLAAngVelLocal _angvelocity_local
       (send _angvelocity_local :serialize s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; uint8 _available
     (setq _available (sys::peek buf ptr- :char)) (incf ptr- 1)
   ;; mla_localization_lad_msgs/MLAAngVelLocal _angvelocity_local
     (send _angvelocity_local :deserialize buf ptr-) (incf ptr- (send _angvelocity_local :serialization-length))
   ;;
   self)
  )

(setf (get mla_localization_lad_msgs::MLAVelocity :md5sum-) "cd220ef097e8f1e2a3db27ebde03a77c")
(setf (get mla_localization_lad_msgs::MLAVelocity :datatype-) "mla_localization_lad_msgs/MLAVelocity")
(setf (get mla_localization_lad_msgs::MLAVelocity :definition-)
      "#MSG: mla_localization_lad_msgs/MLAAngularVelocity
uint8 MLA_ANGVEL_LOCAL = 1
uint8 available
mla_localization_lad_msgs/MLAAngVelLocal angvelocity_local
================================================================================
MSG: mla_localization_lad_msgs/MLAAngVelLocal
#MSG: mla_localization_lad_msgs/MLAAngVelLocal
float64 vx
float64 vy
float64 vz
")



(provide :mla_localization_lad_msgs/MLAVelocity "cd220ef097e8f1e2a3db27ebde03a77c")


