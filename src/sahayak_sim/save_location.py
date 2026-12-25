import rclpy
import json
import math
import time

from pathlib import Path
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    ReliabilityPolicy,
    DurabilityPolicy,
    HistoryPolicy
)
from geometry_msgs.msg import PoseWithCovarianceStamped


# JSON file location
JSON_FILE = (
    Path.home() /
    "sahayak/src/sahayak_sim/config/sahayak_locations.json"
)


class LocationSaver(Node):

    def __init__(self):
        super().__init__('location_saver')

        self.current_pose = None

        # Match AMCL publisher QoS
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.TRANSIENT_LOCAL,
            history=HistoryPolicy.KEEP_LAST,
            depth=1
        )

        # Subscribe to AMCL pose
        self.subscription = self.create_subscription(
            PoseWithCovarianceStamped,
            '/amcl_pose',
            self.pose_callback,
            qos_profile
        )

    def pose_callback(self, msg):
        self.current_pose = msg.pose.pose


def main():

    print("\n===== SAHAYAK LOCATION SAVER =====\n")

    location_name = input("Enter location name: ").strip()

    if not location_name:
        print("Error: Location name cannot be empty.")
        return

    rclpy.init()

    node = LocationSaver()

    print("\nWaiting for current AMCL position...")

    # Wait for AMCL pose
    start_time = time.time()

    while rclpy.ok() and node.current_pose is None:

        rclpy.spin_once(node, timeout_sec=0.5)

        if time.time() - start_time > 15:
            print("\nError: Could not receive AMCL position.")
            print("Check whether Gazebo and Nav2 are running.")

            node.destroy_node()
            rclpy.shutdown()
            return

    # Read current pose
    pose = node.current_pose

    x = pose.position.x
    y = pose.position.y

    # Convert quaternion to yaw
    q = pose.orientation

    yaw = math.atan2(
        2.0 * (q.w * q.z + q.x * q.y),
        1.0 - 2.0 * (q.y * q.y + q.z * q.z)
    )

    node.destroy_node()
    rclpy.shutdown()

    # Load existing JSON
    if JSON_FILE.exists():

        with open(JSON_FILE, 'r') as file:
            data = json.load(file)

    else:

        data = {
            "map": "sahayak_environment",
            "startup_pose": None,
            "locations": {}
        }

    # Ensure locations dictionary exists
    data.setdefault("locations", {})

    # Save the current location
    data["locations"][location_name] = {
        "x": round(x, 6),
        "y": round(y, 6),
        "yaw": round(yaw, 6)
    }

    # Create directory if it does not exist
    JSON_FILE.parent.mkdir(parents=True, exist_ok=True)

    # Write JSON file
    with open(JSON_FILE, 'w') as file:
        json.dump(data, file, indent=4)

    print("\n========== LOCATION SAVED ==========")

    print(f"Name : {location_name}")
    print(f"X    : {x:.6f}")
    print(f"Y    : {y:.6f}")
    print(f"Yaw  : {yaw:.6f} rad")

    print("\nSaved in:")
    print(JSON_FILE)

    print("\n====================================")


if __name__ == '__main__':
    main()