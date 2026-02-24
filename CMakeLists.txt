cmake_minimum_required(VERSION 3.8)
project(tb3_vacuum_autonomy)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)

rosidl_generate_interfaces(${PROJECT_NAME}
  "srv/RoomCommand.srv"
)

ament_package()
