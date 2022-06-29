#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
from rclpy.qos import ReliabilityPolicy, QoSProfile

class SimpleSubscriber(Node):

    def __init__(self):
        super().__init__('cmd_vel_republisher')
        self.subscriber= self.create_subscription(
            Twist,
            '/cmd_vel',
            self.listener_callback,
            QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT))

        self.publisher_ = self.create_publisher(String, '/godot_cmd_vel', 1)        

    def listener_callback(self, msg):        
        self.get_logger().info('I receive: "%s"' % str(msg))
        self.publisher_.publish(self.stringify_cmd_msg(msg))

    def stringify_cmd_msg(self,cmd_vel_msg):
        string_cmd = String()
        string_cmd.data = str(cmd_vel_msg.linear.x) + "_" + str(cmd_vel_msg.angular.z)
        return string_cmd
        
            
def main(args=None):
    rclpy.init(args=args)
    simple_subscriber = SimpleSubscriber()
    rclpy.spin(simple_subscriber)
    simple_subscriber.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()