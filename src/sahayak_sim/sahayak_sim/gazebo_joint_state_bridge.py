
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState

from gz.transport13 import Node as GazeboNode
from gz.msgs10.model_pb2 import Model


class GazeboJointStateBridge(Node):

    def __init__(self):
        super().__init__('gazebo_joint_state_bridge')

        # ROS 2 publisher
        self.publisher = self.create_publisher(
            JointState,
            '/joint_states',
            10
        )

        # Gazebo Transport node
        self.gz_node = GazeboNode()

        # Gazebo joint state topic
        self.gz_topic = (
            '/world/sahayak_custom_world/model/sahayak/joint_state'
        )

        # Subscribe to Gazebo joint states
        self.gz_node.subscribe(
            Model,
            self.gz_topic,
            self.gz_joint_callback
        )

        self.get_logger().info(
            'Listening to Gazebo joint states: ' + self.gz_topic
        )

    def gz_joint_callback(self, msg):

        # Create ROS 2 JointState message
        joint_state = JointState()

        joint_state.header.stamp = self.get_clock().now().to_msg()

        # Extract joint names, positions and velocities
        for joint in msg.joint:

            joint_state.name.append(joint.name)

            joint_state.position.append(
                joint.axis1.position
            )

            joint_state.velocity.append(
                joint.axis1.velocity
            )

        # Publish converted joint states
        if joint_state.name:

            self.publisher.publish(joint_state)

            # self.get_logger().info(
            #     f'Published ROS joint states: {joint_state.name}'
            # )


def main(args=None):

    rclpy.init(args=args)

    node = GazeboJointStateBridge()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
