import trimesh
import numpy as np
import os

# Load the original CAD assembly
scene = trimesh.load("meshes/source/assembled_robot.glb")

# Create output directory
os.makedirs("meshes/ros", exist_ok=True)

# CAD to ROS: rotate 90 degrees around X
cad_to_ros = trimesh.transformations.rotation_matrix(
    np.radians(90), [1, 0, 0]
)

# Base link origin in CAD coordinates
base_origin_cad = np.array([-259.25, 0, 190])

# Convert base origin into ROS coordinates
base_origin_ros = trimesh.transformations.transform_points(
    [base_origin_cad], cad_to_ros
)[0]

# Extract base mesh
transform, geometry_name = scene.graph.get("base")
base = scene.geometry[geometry_name].copy()
base.apply_transform(transform)

# Convert CAD coordinates to ROS coordinates
base.apply_transform(cad_to_ros)

# Shift mesh so base_link origin becomes (0, 0, 0)
base.apply_translation(-base_origin_ros)

# Export
base.export("meshes/ros/base.stl")

print("Base mesh exported successfully.")
print("Base link origin:", base_origin_ros)
print("Base mesh bounds:", base.bounds)

# ---------------- COVER MESH ----------------

transform, geometry_name = scene.graph.get("cover")
cover = scene.geometry[geometry_name].copy()
cover.apply_transform(transform)

# Convert CAD coordinates to ROS coordinates
cover.apply_transform(cad_to_ros)

# Cover local origin: centre of its bottom face
cover_origin = np.array([
    cover.bounds[:, 0].mean(),
    cover.bounds[:, 1].mean(),
    cover.bounds[0, 2]
])

# Position cover relative to its own origin
cover.apply_translation(-cover_origin)

# Export cover
cover.export("meshes/ros/cover.stl")

print("\nCover mesh exported successfully.")
print("Cover origin in base_link:", cover_origin - np.array([0, 0, 0])
      + np.array([0, 0, 0]))
print("Cover local bounds:", cover.bounds)

# ---------------- DRIVE WHEELS ----------------

wheel_names = {
    "left_drive_wheel": "left_wheel.stl",
    "right_drive_wheel": "right_wheel.stl"
}

for name, filename in wheel_names.items():

    transform, geometry_name = scene.graph.get(name)
    wheel = scene.geometry[geometry_name].copy()
    wheel.apply_transform(transform)

    # Convert CAD coordinates to ROS coordinates
    wheel.apply_transform(cad_to_ros)

    # Wheel axle centre = centre of its bounding box
    wheel_origin = wheel.bounds.mean(axis=0)

    # Shift wheel geometry to its local axle frame
    wheel.apply_translation(-wheel_origin)

    # Export
    wheel.export(f"meshes/ros/{filename}")

    print(f"\n{name} exported.")
    print("Wheel origin in CAD/ROS assembly frame:", wheel_origin)
    print("Local bounds:", wheel.bounds)

# ---------------- CASTER WHEELS ----------------

caster_names = {
    "front_caster": "front_caster.stl",
    "rear_caster": "rear_caster.stl"
}

for name, filename in caster_names.items():

    transform, geometry_name = scene.graph.get(name)
    caster = scene.geometry[geometry_name].copy()
    caster.apply_transform(transform)

    # Convert CAD coordinates to ROS coordinates
    caster.apply_transform(cad_to_ros)

    # Use bounding-box centre as local origin
    caster_origin = caster.bounds.mean(axis=0)

    # Shift to local coordinates
    caster.apply_translation(-caster_origin)

    # Export
    caster.export(f"meshes/ros/{filename}")

    print(f"\n{name} exported.")
    print("Caster origin in assembly frame:", caster_origin)
    print("Local bounds:", caster.bounds)
