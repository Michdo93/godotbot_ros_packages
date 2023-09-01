#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from geometry_msgs.msg import Twist
from rclpy.qos import ReliabilityPolicy, QoSProfile
# AI Imports
import torch
from transformers import T5Tokenizer, T5ForConditionalGeneration


class AiCmdVel(object):

    def __init__(self):
        self.MODEL_PATH = '/home/tgrip/TheConstruct/GenAI/gen_ai_course/generative_ai_solutions/gen_ai_basics/robot_ai_exercise_1/custom_t5_robot_model'
        self.MAX_LENGTH = 1024
        # Load the trained model and tokenizer
        self.model = T5ForConditionalGeneration.from_pretrained(self.MODEL_PATH)
        self.tokenizer = T5Tokenizer.from_pretrained(self.MODEL_PATH)

        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        self.model.eval()  # Ensure the model is in evaluation mode

    def generate_robot_command(self, description):
        '''Generate robot command from a given movement description'''

        with torch.no_grad():
            input_text = description
            input_tensor = self.tokenizer(input_text, return_tensors="pt", truncation=True, padding='max_length', max_length=self.MAX_LENGTH).input_ids.to(self.device)
            output_tensor = self.model.generate(input_tensor, max_length=self.MAX_LENGTH)  # Adjust as needed
            output_text = self.tokenizer.decode(output_tensor[0], skip_special_tokens=True)
            command = output_text

            return command

    def prompt_to_cmd_vel(self, description):

        command = self.generate_robot_command(description)
        print("Description="+description+",Generated Command="+command)

        return command



class SimpleSubscriber(Node):

    def __init__(self):
        super().__init__('cmd_vel_republisher')

        self.ai_cmd_vel_obj = AiCmdVel()

        self.subscriber= self.create_subscription(
            String,
            '/ai_command',
            self.listener_callback,
            QoSProfile(depth=1, reliability=ReliabilityPolicy.BEST_EFFORT))

        self.publisher_ = self.create_publisher(String, '/godot_cmd_vel', 1)        

    def listener_callback(self, msg):        
        self.get_logger().info('I receive: "%s"' % str(msg.data))

        ai_cmd_vel_string = self.ai_cmd_vel_obj.prompt_to_cmd_vel(msg.data)
        cmd_vel_msg = self.unstringify_cmd_msg(ai_cmd_vel_string)

        self.publisher_.publish(self.stringify_cmd_msg(cmd_vel_msg))

    
    def unstringify_cmd_msg(self,cmd_vel_msg):
        sequence_cmd_list = cmd_vel_msg.split("/")
        # TODO: Manage multi sequences
        seq0 = sequence_cmd_list[0]
        cmd_vel_list = seq0.split("_")
        
        left_wheel = float(cmd_vel_list[0])
        right_wheel = float(cmd_vel_list[1])
        duration = float(cmd_vel_list[2])

        cmd_vel_msg = self.wheel_to_cmdvel(left_wheel, right_wheel)

        return cmd_vel_msg

    def wheel_to_cmdvel(self, left, right):
        cmdvel = Twist()
        linear_speed = 1.0
        angular_speed = 1.0
        self.get_logger().warning("IN VALUES="+str(left)+","+str(right))


        if left > 0 and right > 0:
            # Forwards
            cmdvel.linera.x = linear_speed
        elif left < 0 and right < 0:
            # Backwards
            cmdvel.linera.x = -linear_speed
        elif left > 0 and right < 0:
            # Right
            cmdvel.angular.z = -angular_speed
        elif left < 0 and right > 0:
            # Left
            cmdvel.angular.z = angular_speed
        elif left == 0 and right == 0:
            # Stop
            pass
        else:
            self.get_logger().error("WRONG VALUES="+str(left)+","+str(right))


        self.get_logger().warning("OUT VALUES="+str(cmdvel))

        return cmdvel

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