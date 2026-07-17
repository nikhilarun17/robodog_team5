import isaaclab.sim as sim_utils
from isaaclab.actuators import DCMotorCfg
from isaaclab.assets.articulation import ArticulationCfg
import os

##
# TQ1 custom quadruped configuration -- v2
#
#   - trunk mass 3.0 kg (per request; total robot ~4.2 kg). NOTE: verify against
#     the real build -- STS3215 torque margin is slim at this weight.
#   - joint limits now baked in URDF (asymmetric per leg):
#       hip +/-0.5 rad; thigh -0.6 extend / +0.8 fold; calf -0.6 / +0.9
#       (fold direction mirrors left/right)
#   - spawn: extra crouch of 10 deg thigh / 20 deg calf beyond the baked stand
#     pose -> lower CoM, more torque headroom. FK-verified feet at z=-0.2685,
#     so trunk spawns at 0.29 m.
##

CUSTOM_QUAD_CFG = ArticulationCfg(
    spawn=sim_utils.UsdFileCfg(
        usd_path=os.environ["HOME"]
        + "/IsaacLab/source/isaaclab_tasks/isaaclab_tasks/manager_based/locomotion/velocity/config/custom_quadruped/tq1_isaac/tq1_isaac.usd",
        activate_contact_sensors=True,
        rigid_props=sim_utils.RigidBodyPropertiesCfg(
            rigid_body_enabled=True,
            disable_gravity=False,
            retain_accelerations=False,
            linear_damping=0.0,
            angular_damping=0.0,
            max_linear_velocity=1000.0,
            max_angular_velocity=1000.0,
            max_depenetration_velocity=1.0,
        ),
        articulation_props=sim_utils.ArticulationRootPropertiesCfg(
            enabled_self_collisions=False,
            solver_position_iteration_count=4,
            solver_velocity_iteration_count=0,
        ),
    ),
    init_state=ArticulationCfg.InitialStateCfg(
        pos=(0.0, 0.0, 0.29),
        # crouch relative to the baked stand pose; fold direction mirrors L/R
        joint_pos={
            ".*_hip_joint": 0.0,
            "FL_thigh_joint": -0.175,
            "RL_thigh_joint": -0.175,
            "FR_thigh_joint": 0.175,
            "RR_thigh_joint": 0.175,
            "FL_calf_joint": -0.35,
            "RL_calf_joint": -0.35,
            "FR_calf_joint": 0.35,
            "RR_calf_joint": 0.35,
        },
        joint_vel={".*": 0.0},
    ),
    soft_joint_pos_limit_factor=0.9,
    actuators={
        # Feetech STS3215 @7.4V: ~1.9 N*m stall, ~4.7 rad/s no-load.
        # stiffness/damping raised for the heavier 4.2 kg build.
        "base_legs": DCMotorCfg(
            joint_names_expr=[".*_hip_joint", ".*_thigh_joint", ".*_calf_joint"],
            effort_limit=1.5,
            saturation_effort=1.9,
            velocity_limit=3.0,
            stiffness=30.0,
            damping=0.8,
            friction=0.0,
        ),
    },
)
