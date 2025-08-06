import rclpy
from rclpy.node import Node
from px4_msgs.msg import VehicleLocalPosition
from geometry_msgs.msg import Twist
from rclpy.qos import qos_profile_sensor_data

class VehiclePositionVelocityNode(Node):
    def __init__(self):
        super().__init__('px4_position_velocity_node')
        
        # Subscriber to PX4 local position
        self.subscription = self.create_subscription(
            VehicleLocalPosition,
            '/fmu/out/vehicle_local_position',
            self.position_callback,
            qos_profile_sensor_data)
        
        # Publisher for velocity commands
        self.velocity_pub = self.create_publisher(
            Twist,
            '/mavros/setpoint_velocity/cmd_vel_unstamped',
            10)
        
        # Timer for publishing velocity commands at fixed rate
        self.timer = self.create_timer(0.1, self.publish_velocity)  # 10 Hz
        
        # Current position and velocity variables
        self.current_position = None
        self.target_velocity = Twist()  # Initialize with zero velocity
        
        self.get_logger().info("PX4 Position-Velocity node started")

    def position_callback(self, msg):
        """Callback for PX4 local position updates"""
        self.current_position = msg
        self.get_logger().info(f""" Received Vehicle Local Position: Timestamp: {msg.timestamp} X: {msg.x} m Y: {msg.y} m Z: {msg.z} m """)

    def publish_velocity(self):
        """Publish velocity commands"""
        if self.current_position is not None:
            # Example: Simple velocity command (modify as needed)
            # Here we're just publishing whatever is in self.target_velocity
            # You can implement your velocity control logic here
            Xd=22
            Yd=30
            Errx=self.current_position.x-Xd
            Erry=self.current_position.y-Yd
            Vx=-0.5*Errx
            Vy=-0.5*Erry

            self.set_velocity(linear_y=Vx,linear_x=Vy)
            
            self.velocity_pub.publish(self.target_velocity)
            self.get_logger().debug(
                f"Publishing Velocity - Linear: {self.target_velocity.linear}, Angular: {self.target_velocity.angular}",
                throttle_duration_sec=1.0)

    def set_velocity(self, linear_x=0.0, linear_y=0.0, linear_z=0.0, angular_z=0.0):
        """Helper method to set target velocity"""
        self.target_velocity.linear.x = float(linear_x)
        self.target_velocity.linear.y = float(linear_y)
        self.target_velocity.linear.z = float(linear_z)
        self.target_velocity.angular.z = float(angular_z)

def main(args=None):
    rclpy.init(args=args)
    
    node = VehiclePositionVelocityNode()
    
    # Example: Set a constant velocity (modify or make dynamic as needed)
    #node.set_velocity(linear_x=0.05)  # Move forward at 0.5 m/s
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("Shutting down...")
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()