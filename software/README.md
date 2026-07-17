## Whats done:
1) Trained the 12 dof robot to walk in isaacsim and connected it to ros2 to with the help of the ros2 isaacsim bridge to control the robot with my joystick. 
2) Imported ArUco markers I generated into the isaacsim workspace and can view and send that data using a ros2 topic. (can be accessed in rviz2) (yet to access the data and change anything)
3) Have the urdf file for the robodog along with the training policy.

## Problems faced:
1) Had a very hard time importing the robot to urdf.
2) Tried for few days with pybullet and inverse kinematics with a few models which turned out too difficult to work with so decided to switch and learn isaacsim. (Wrote and tested multiple times before ending up switching)
3) Isaacsim interface and isaaclab issues with training rewards and python3 compatibility.
