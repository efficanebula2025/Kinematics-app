import streamlit as st
import numpy as np
import math
import plotly.graph_objects as go
import json
from io import StringIO

# Page configuration
st.set_page_config(
    page_title="NEBULA KNOWLAB",
    page_icon=" ** NEBULA KNOWLAB ** ",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS - Smaller sliders, larger visualization
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1E88E5;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.4rem;
        color: #0D47A1;
        border-bottom: 2px solid #64B5F6;
        padding-bottom: 0.3rem;
        margin-top: 1rem;
    }
    .info-box {
        background-color: #E3F2FD;
        padding: 0.7rem;
        border-radius: 0.5rem;
        margin-bottom: 0.7rem;
    }
    /* Scale sliders to 50% size */
    input[type=range] {
        transform: scaleY(0.5);
        margin: 0.05rem 0;
    }
    .stSlider {
        margin-bottom: 0.4rem;
    }
    .stSlider > div > div > div > div {
        font-size: 0.75rem;
    }
</style>
""", unsafe_allow_html=True)

# Title
st.markdown('<h1 class="main-header">Nebula Robotics Kinematics Platform</h1>', unsafe_allow_html=True)
st.markdown("""
<div class="info-box">
    Interactive platform for learning forward and inverse kinematics with real-time 3D visualization.
</div>
""", unsafe_allow_html=True)

# Robot configurations
robot_configs = {
    "UR5": {
        "type": "articulated",
        "dh_params": [
            {"a": 0.0, "d": 0.1625, "alpha": math.pi/2, "theta": 0.0},
            {"a": -0.425, "d": 0.0, "alpha": 0.0, "theta": 0.0},
            {"a": -0.3922, "d": 0.0, "alpha": 0.0, "theta": 0.0},
            {"a": 0.0, "d": 0.1333, "alpha": math.pi/2, "theta": 0.0},
            {"a": 0.0, "d": 0.0997, "alpha": -math.pi/2, "theta": 0.0},
            {"a": 0.0, "d": 0.0996, "alpha": 0.0, "theta": 0.0}
        ],
        "joint_types": ["revolute"] * 6,
        "joint_limits": [(-math.pi, math.pi)] * 6
    },
    "SCARA": {
        "type": "scara",
        "dh_params": [
            {"a": 0.35, "d": 0.0, "alpha": 0.0, "theta": 0.0},
            {"a": 0.25, "d": 0.0, "alpha": 0.0, "theta": 0.0},
            {"a": 0.0, "d": 0.15, "alpha": 0.0, "theta": 0.0},
            {"a": 0.0, "d": 0.0, "alpha": 0.0, "theta": 0.0}
        ],
        "joint_types": ["revolute", "revolute", "prismatic", "revolute"],
        "joint_limits": [(-math.pi, math.pi), (-math.pi, math.pi), (0.0, 0.2), (-math.pi, math.pi)]
    },
    "Cartesian": {
        "type": "cartesian",
        "dh_params": [
            {"a": 0.0, "d": 0.0, "alpha": 0.0, "theta": 0.0},
            {"a": 0.0, "d": 0.0, "alpha": math.pi/2, "theta": 0.0},
            {"a": 0.0, "d": 0.0, "alpha": 0.0, "theta": 0.0}
        ],
        "joint_types": ["prismatic", "prismatic", "prismatic"],
        "joint_limits": [(-0.5, 0.5), (-0.5, 0.5), (0.0, 0.5)]
    },
    "Custom": {
        "type": "custom",
        "dh_params": [],
        "joint_types": [],
        "joint_limits": []
    }
}

# Sidebar
st.sidebar.header("Robot Configuration")
selected_robot = st.sidebar.selectbox("Select Robot Type", list(robot_configs.keys()), index=0)

# File upload
uploaded_file = st.sidebar.file_uploader("Upload JSON Config", type=["json"])
if uploaded_file:
    try:
        config_data = json.load(StringIO(uploaded_file.getvalue().decode("utf-8")))
        robot_configs["Custom"] = config_data
        selected_robot = "Custom"
        st.sidebar.success("Configuration loaded!")
    except:
        st.sidebar.error("Invalid JSON file")

# Custom robot setup
if selected_robot == "Custom":
    st.sidebar.subheader("Custom Configuration")
    num_joints = st.sidebar.number_input("Joints", min_value=1, max_value=8, value=3)
    
    dh_list = []
    joint_types_list = []
    joint_limits_list = []
    
    for i in range(num_joints):
        st.sidebar.markdown(f"**Joint {i+1}**")
        joint_type = st.sidebar.selectbox(f"Type {i+1}", ["revolute", "prismatic"], key=f"type{i}")
        
        a = st.sidebar.number_input(f"a{i+1}", value=0.2, key=f"a{i}")
        d = st.sidebar.number_input(f"d{i+1}", value=0.1, key=f"d{i}")
        alpha_deg = st.sidebar.number_input(f"α{i+1} (deg)", value=0.0, key=f"alpha{i}")
        
        if joint_type == "revolute":
            min_deg = st.sidebar.number_input(f"Min θ{i+1}", value=-180.0, key=f"min{i}")
            max_deg = st.sidebar.number_input(f"Max θ{i+1}", value=180.0, key=f"max{i}")
            limits = (math.radians(min_deg), math.radians(max_deg))
        else:
            min_d = st.sidebar.number_input(f"Min d{i+1}", value=0.0, key=f"min{i}")
            max_d = st.sidebar.number_input(f"Max d{i+1}", value=0.5, key=f"max{i}")
            limits = (min_d, max_d)
        
        dh_list.append({"a": a, "d": d, "alpha": math.radians(alpha_deg), "theta": 0.0})
        joint_types_list.append(joint_type)
        joint_limits_list.append(limits)
    
    robot_configs["Custom"]["dh_params"] = dh_list
    robot_configs["Custom"]["joint_types"] = joint_types_list
    robot_configs["Custom"]["joint_limits"] = joint_limits_list

# Get configuration
config = robot_configs[selected_robot]
dh_params = config.get("dh_params", [])
joint_types = config.get("joint_types", [])
joint_limits = config.get("joint_limits", [])
robot_type = config.get("type", "articulated")

# Core functions
def dh_matrix(a, d, alpha, theta):
    """DH transformation matrix"""
    ct, st = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)
    
    return np.array([
        [ct, -st*ca, st*sa, a*ct],
        [st, ct*ca, -ct*sa, a*st],
        [0, sa, ca, d],
        [0, 0, 0, 1]
    ])

def compute_fk(robot_type, dh_params, joint_values, joint_types):
    """Forward kinematics computation"""
    if not dh_params or not joint_values:
        raise ValueError("Missing parameters or joint values")
    
    if len(joint_values) < len(dh_params):
        raise ValueError(f"Need {len(dh_params)} joint values")
    
    # Cartesian robot special case
    if robot_type == "cartesian":
        x, y, z = joint_values[0], joint_values[1], joint_values[2]
        joints = [
            np.array([0, 0, 0]),
            np.array([x, 0, 0]),
            np.array([x, y, 0]),
            np.array([x, y, z])
        ]
        transforms = [np.eye(4) for _ in range(len(joints)-1)]
        transforms[-1][:3, 3] = joints[-1]
        return joints, transforms[-1], transforms
    
    # DH-based kinematics
    T = np.eye(4)
    joints = [np.array([0, 0, 0])]
    transforms = []
    
    for i, params in enumerate(dh_params):
        a = params["a"]
        d = params["d"]
        alpha = params["alpha"]
        theta = params["theta"]
        
        if i < len(joint_values):
            if joint_types[i] == "revolute":
                theta += joint_values[i]
            else:
                d += joint_values[i]
        
        Ti = dh_matrix(a, d, alpha, theta)
        T = T @ Ti
        joints.append(T[:3, 3].copy())
        transforms.append(T.copy())
    
    return joints, T, transforms

def ik_2r_planar(x, y, l1, l2):
    """2R planar IK for SCARA"""
    d = math.sqrt(x*x + y*y)
    if d > l1 + l2 or d < abs(l1 - l2):
        raise ValueError("Target unreachable")
    
    cos_theta2 = (x*x + y*y - l1*l1 - l2*l2) / (2*l1*l2)
    cos_theta2 = max(-1, min(1, cos_theta2))
    theta2 = math.acos(cos_theta2)
    
    k1 = l1 + l2*math.cos(theta2)
    k2 = l2*math.sin(theta2)
    theta1 = math.atan2(y, x) - math.atan2(k2, k1)
    
    return theta1, theta2

def ik_6dof_simple(pos, dh_params):
    """Simplified 6DOF IK"""
    x, y, z = pos
    theta1 = math.atan2(y, x)
    
    angles = [theta1]
    for i in range(1, min(6, len(dh_params))):
        if i == 1:
            angles.append(math.atan2(z, math.sqrt(x*x + y*y)) * 0.5)
        elif i == 2:
            angles.append(-0.3 * theta1)
        else:
            angles.append(0.1 * math.sin(i))
    
    return angles

def create_arrow(start, end, color="red", name="Arrow"):
    """Create arrow with cone head"""
    start, end = np.array(start), np.array(end)
    direction = end - start
    length = np.linalg.norm(direction)
    
    if length < 1e-6:
        return []
    
    direction = direction / length
    head_length = max(0.03, length * 0.25)
    shaft_end = end - direction * head_length
    
    # Shaft
    shaft = go.Scatter3d(
        x=[start[0], shaft_end[0]],
        y=[start[1], shaft_end[1]], 
        z=[start[2], shaft_end[2]],
        mode='lines',
        line=dict(width=8, color=color),
        name=name,
        showlegend=True
    )
    
    # Head (cone)
    try:
        head = go.Cone(
            x=[shaft_end[0]], y=[shaft_end[1]], z=[shaft_end[2]],
            u=[direction[0]], v=[direction[1]], w=[direction[2]],
            sizemode='absolute',
            sizeref=head_length * 1.5,
            anchor='tip',
            colorscale=[[0, color], [1, color]],
            showscale=False,
            showlegend=False
        )
        return [shaft, head]
    except:
        return [shaft]

def plot_robot(joints, transforms=None, target=None, height=1000):
    """3D robot visualization"""
    fig = go.Figure()
    
    # Robot links
    x_vals = [j[0] for j in joints]
    y_vals = [j[1] for j in joints]
    z_vals = [j[2] for j in joints]
    
    fig.add_trace(go.Scatter3d(
        x=x_vals, y=y_vals, z=z_vals,
        mode='lines+markers',
        line=dict(width=10, color='blue'),
        marker=dict(size=8, color='red'),
        name='Robot'
    ))
    
    # Joint markers
    for i, joint in enumerate(joints):
        fig.add_trace(go.Scatter3d(
            x=[joint[0]], y=[joint[1]], z=[joint[2]],
            mode='markers',
            marker=dict(size=12, color='orange', symbol='diamond'),
            name=f'Joint{i}',
            showlegend=i<3
        ))
    
    # End-effector frame
    if joints and transforms:
        ee = joints[-1]
        T = transforms[-1] if transforms else np.eye(4)
        
        for i, (color, label) in enumerate([('red', 'X'), ('green', 'Y'), ('blue', 'Z')]):
            axis_end = ee + T[:3, i] * 0.12
            arrows = create_arrow(ee, axis_end, color, f'EE_{label}')
            for arrow in arrows:
                fig.add_trace(arrow)
    
    # Target
    if target is not None:
        fig.add_trace(go.Scatter3d(
            x=[target[0]], y=[target[1]], z=[target[2]],
            mode='markers',
            marker=dict(size=15, color='lime', symbol='square-open'),
            name='Target'
        ))
        
        if joints:
            fig.add_trace(go.Scatter3d(
                x=[0, target[0]], y=[0, target[1]], z=[0, target[2]],
                mode='lines',
                line=dict(width=4, color='orange', dash='dash'),
                name='Base→Target'
            ))
    
    # World frame
    origin = np.array([0, 0, 0])
    for axis, color, label in [([0.15,0,0], 'red', 'X'), ([0,0.15,0], 'green', 'Y'), ([0,0,0.15], 'blue', 'Z')]:
        arrows = create_arrow(origin, origin + np.array(axis), color, f'World_{label}')
        for arrow in arrows:
            fig.add_trace(arrow)
    
    fig.update_layout(
        scene=dict(
            xaxis=dict(title='X (m)', range=[-1, 1]),
            yaxis=dict(title='Y (m)', range=[-1, 1]),
            zaxis=dict(title='Z (m)', range=[-0.5, 1.5]),
            camera=dict(eye=dict(x=1.5, y=1.5, z=1.2))
        ),
        height=height,
        showlegend=True,
        margin=dict(l=0, r=0, t=0, b=0)
    )
    
    return fig

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["Forward Kinematics", "Inverse Kinematics", "Transformations", "Documentation"])

with tab1:
    st.markdown('<h2 class="sub-header">Forward Kinematics</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Joint Controls")
        joint_values = []
        
        for i, (jtype, limits) in enumerate(zip(joint_types, joint_limits)):
            if jtype == "revolute":
                min_deg, max_deg = math.degrees(limits[0]), math.degrees(limits[1])
                val = st.slider(f"θ{i+1} (deg)", min_deg, max_deg, 0.0, key=f"fk{i}")
                joint_values.append(math.radians(val))
            else:
                val = st.slider(f"d{i+1} (m)", limits[0], limits[1], 0.0, key=f"fk{i}")
                joint_values.append(val)
        
        try:
            joints, T, transforms = compute_fk(robot_type, dh_params, joint_values, joint_types)
            ee_pos = joints[-1]
            
            st.markdown("### Results")
            st.write(f"**Position:** X={ee_pos[0]:.3f}, Y={ee_pos[1]:.3f}, Z={ee_pos[2]:.3f}")
            
            with st.expander("Transformation Matrix"):
                st.write(T)
                
        except Exception as e:
            st.error(f"FK Error: {e}")
            joints, transforms = None, None
    
    with col2:
        st.markdown("### 3D Visualization")
        if joints:
            fig = plot_robot(joints, transforms, height=1100)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.error("Cannot display - FK error")

with tab2:
    st.markdown('<h2 class="sub-header">Inverse Kinematics</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### Target Position")
        
        target_x = st.slider("X (m)", -0.8, 0.8, 0.4, key="ik_x")
        target_y = st.slider("Y (m)", -0.8, 0.8, 0.3, key="ik_y")
        target_z = st.slider("Z (m)", -0.2, 1.0, 0.2, key="ik_z")
        
        target_pos = np.array([target_x, target_y, target_z])
        
        try:
            if robot_type == "cartesian":
                solution = [target_x, target_y, target_z]
                st.success(" Cartesian IK solved")
                
            elif robot_type == "scara" and len(dh_params) >= 2:
                l1, l2 = abs(dh_params[0]["a"]), abs(dh_params[1]["a"])
                theta1, theta2 = ik_2r_planar(target_x, target_y, l1, l2)
                solution = [theta1, theta2, target_z, 0.0][:len(dh_params)]
                st.success(" SCARA IK solved")
                
            elif len(dh_params) >= 6:
                solution = ik_6dof_simple(target_pos, dh_params)
                st.success(" 6DOF IK solved (approximate)")
                
            else:
                raise ValueError("IK not available for this configuration")
            
            # Display solution
            st.markdown("### Joint Solution")
            for i, val in enumerate(solution):
                if i < len(joint_types):
                    if joint_types[i] == "revolute":
                        st.write(f"θ{i+1}: {math.degrees(val):.2f}°")
                    else:
                        st.write(f"d{i+1}: {val:.4f} m")
            
            # Verify with FK
            try:
                padded_solution = list(solution) + [0.0] * (len(dh_params) - len(solution))
                ik_joints, ik_T, ik_transforms = compute_fk(robot_type, dh_params, padded_solution[:len(dh_params)], joint_types)
                achieved = ik_joints[-1]
                error = np.linalg.norm(achieved - target_pos)
                
                st.markdown("### Verification")
                st.write(f"**Achieved:** X={achieved[0]:.3f}, Y={achieved[1]:.3f}, Z={achieved[2]:.3f}")
                st.write(f"**Error:** {error:.4f} m")
                
                if error < 0.01:
                    st.success("✅ Accurate solution")
                else:
                    st.warning("⚠️ Approximate solution")
                
            except Exception as e:
                st.error(f"Verification failed: {e}")
                ik_joints, ik_transforms = None, None
                
        except Exception as e:
            st.error(f"IK Error: {e}")
            ik_joints, ik_transforms = None, None
    
    with col2:
        st.markdown("### IK Visualization")
        if 'ik_joints' in locals() and ik_joints:
            fig = plot_robot(ik_joints, ik_transforms, target_pos, height=1100)
            st.plotly_chart(fig, use_container_width=True)
        else:
            # Show target only
            fig = go.Figure()
            fig.add_trace(go.Scatter3d(
                x=[target_x], y=[target_y], z=[target_z],
                mode='markers',
                marker=dict(size=15, color='red', symbol='square-open'),
                name='Target'
            ))
            
            # World frame
            for axis, color in [([0.2,0,0], 'red'), ([0,0.2,0], 'green'), ([0,0,0.2], 'blue')]:
                arrows = create_arrow([0,0,0], axis, color)
                for arrow in arrows:
                    fig.add_trace(arrow)
            
            fig.update_layout(
                scene=dict(
                    xaxis=dict(range=[-1, 1]), 
                    yaxis=dict(range=[-1, 1]), 
                    zaxis=dict(range=[-0.5, 1.5])
                ),
                height=1100
            )
            st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.markdown('<h2 class="sub-header">Transformation Concepts</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Translation")
        tx = st.slider("X", -1.0, 1.0, 0.3, key="tx")
        ty = st.slider("Y", -1.0, 1.0, 0.2, key="ty")
        tz = st.slider("Z", -1.0, 1.0, 0.1, key="tz")
        
        T_trans = np.array([
            [1, 0, 0, tx],
            [0, 1, 0, ty], 
            [0, 0, 1, tz],
            [0, 0, 0, 1]
        ])
        
        with st.expander("Translation Matrix"):
            st.write(T_trans)
    
    with col2:
        st.markdown("### Rotation")
        roll = st.slider("Roll (deg)", -180, 180, 30, key="roll")
        pitch = st.slider("Pitch (deg)", -180, 180, 20, key="pitch")
        yaw = st.slider("Yaw (deg)", -180, 180, 45, key="yaw")
        
        r, p, y = map(math.radians, [roll, pitch, yaw])
        
        Rx = np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])
        Ry = np.array([[math.cos(p), 0, math.sin(p)], [0, 1, 0], [-math.sin(p), 0, math.cos(p)]])
        Rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
        
        R = Rz @ Ry @ Rx
        T_rot = np.eye(4)
        T_rot[:3, :3] = R
        
        with st.expander("Rotation Matrix"):
            st.write(T_rot)
    
    st.markdown("### Combined Transformation")
    T_combined = T_trans @ T_rot
    
    with st.expander("Combined Matrix"):
        st.write(T_combined)
    
    # Visualization
    fig = go.Figure()
    
    # Original frame
    origin = np.array([0, 0, 0])
    for axis, color, label in [([0.4,0,0], 'darkred', 'Orig_X'), ([0,0.4,0], 'darkgreen', 'Orig_Y'), ([0,0,0.4], 'darkblue', 'Orig_Z')]:
        arrows = create_arrow(origin, axis, color, label)
        for arrow in arrows:
            fig.add_trace(arrow)
    
    # Transformed frame
    new_origin = T_combined[:3, 3]
    for i, (color, label) in enumerate([('red', 'Trans_X'), ('lime', 'Trans_Y'), ('cyan', 'Trans_Z')]):
        axis_end = new_origin + T_combined[:3, i] * 0.4
        arrows = create_arrow(new_origin, axis_end, color, label)
        for arrow in arrows:
            fig.add_trace(arrow)
    
    # Origin markers
    fig.add_trace(go.Scatter3d(
        x=[0, new_origin[0]], y=[0, new_origin[1]], z=[0, new_origin[2]],
        mode='markers',
        marker=dict(size=[10, 12], color=['black', 'gold'], symbol=['circle', 'square']),
        name='Origins'
    ))
    
    fig.update_layout(
        scene=dict(
            xaxis=dict(range=[-1.5, 1.5]),
            yaxis=dict(range=[-1.5, 1.5]), 
            zaxis=dict(range=[-1.5, 1.5])
        ),
        height=1000
    )
    
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.markdown('<h2 class="sub-header">Documentation</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    ## NEBULA KNOWLAB ||| Kinematics Platform
    
    ### Features
    - **Forward Kinematics**: Calculate end-effector position from joint angles
    - **Inverse Kinematics**: Calculate joint angles for target positions  
    - **3D Visualization**: Real-time robot visualization with coordinate frames
    - **Multiple Robots**: UR5, SCARA, Cartesian, and custom configurations
    - **Transformations**: Interactive transformation matrix visualization
    
    # Robotics Kinematics: Theoretical Calculations and Examples
                
    ##1. Denavit-Hartenberg (DH) Transformation Matrix
                
    ### Formula:
    ### The DH transformation matrix relates consecutive coordinate frames:
                
        T_i = 
                
          [cos(θ_i)  -sin(θ_i)cos(α_i)   sin(θ_i)sin(α_i)   a_i*cos(θ_i)]
                
          [sin(θ_i)   cos(θ_i)cos(α_i)  -cos(θ_i)sin(α_i)   a_i*sin(θ_i)]
                
          [   0            sin(α_i)           cos(α_i)            d_i      ]
                
          [   0               0                  0                1        ]
    
    ### Example Calculation:
        For a joint with DH parameters: a = 0.5m, d = 0.2m, α = 90°, θ = 30°
                
        Step 1: Convert angles to radians

        θ = 30° = π/6 = 0.524 rad
        α = 90° = π/2 = 1.571 rad

        Step 2: Calculate trigonometric values

        cos(30°) = 0.866, sin(30°) = 0.5
        cos(90°) = 0, sin(90°) = 1

        Step 3: Substitute into matrix
                
        T_1 = 
          [0.866  -0.5×0   0.5×1   0.5×0.866]
          [0.5     0.866×0  -0.866×1  0.5×0.5 ]
          [0       1        0         0.2     ]
          [0       0        0         1       ]

        T_1 = 
          [0.866   0    0.5   0.433]
          [0.5     0   -0.866  0.25 ]
          [0       1    0      0.2  ]
          [0       0    0      1    ]
                    
    ## 2. Forward Kinematics (FK)
    
    ### Formula:
        T_0^n = T_0^1 × T_1^2 × ... × T_(n-1)^n
       
    ### Example: 2-DOF Planar Robot
        Given:

        Joint 1: a₁ = 0.3m, d₁ = 0, α₁ = 0°, θ₁ = 45°
                
        Joint 2: a₂ = 0.2m, d₂ = 0, α₂ = 0°, θ₂ = 30°

        Step 1: Calculate T₀¹
                
        T_0^1 = 
            [cos(45°)  -sin(45°)  0  0.3×cos(45°)]
            [sin(45°)   cos(45°)  0  0.3×sin(45°)]
            [   0          0      1       0      ]
            [   0          0      0       1      ]

        T_0^1 = [0.707  -0.707  0  0.212]
            [0.707   0.707  0  0.212]
            [  0       0    1    0  ]
            [  0       0    0    1  ]
                    
        Step 2: Calculate T₁²
                    
        T_1^2 = 
            [cos(30°)  -sin(30°)  0  0.2×cos(30°)]
            [sin(30°)   cos(30°)  0  0.2×sin(30°)]
            [   0          0      1       0      ]
            [   0          0      0       1      ]

        T_1^2 = 
            [0.866  -0.5  0  0.173]
            [0.5    0.866 0  0.1  ]
            [ 0       0   1   0   ]
            [ 0       0   0   1   ]
                    
        Step 3: Calculate T₀²
                    
        T_0^2 = T_0^1 × T_1^2

        T_0^2 = 
            [0.612  -0.789  0  0.356]
            [0.789   0.612  0  0.270]
            [  0       0    1    0  ]
            [  0       0    0    1  ]
    
    ### End-effector position: (0.356m, 0.270m, 0m)
                    
    ## 3. Inverse Kinematics (IK)
                    
    ### 2R Planar Robot Formula:
    
      For target position (x, y):
      θ₂ = ±arccos((x² + y² - L₁² - L₂²)/(2×L₁×L₂))
      θ₁ = arctan2(y, x) - arctan2(L₂×sin(θ₂), L₁ + L₂×cos(θ₂))
    
    ### Example Calculation:
        
        Given: L₁ = 0.3m, L₂ = 0.2m, Target = (0.4m, 0.3m)
                    
        Step 1: Check reachability

        Distance = √(0.4² + 0.3²) = √0.25 = 0.5m
        Max reach = L₁ + L₂ = 0.5m ✓ (reachable)
        Min reach = |L₁ - L₂| = 0.1m ✓ (reachable)

        Step 2: Calculate θ₂
                    
        cos(θ₂) = (0.4² + 0.3² - 0.3² - 0.2²)/(2×0.3×0.2)
        cos(θ₂) = (0.16 + 0.09 - 0.09 - 0.04)/0.12 = 0.12/0.12 = 1
        θ₂ = arccos(1) = 0°
                    
        Step 3: Calculate θ₁
                    
        θ₁ = arctan2(0.3, 0.4) - arctan2(0.2×sin(0°), 0.3 + 0.2×cos(0°))
        θ₁ = arctan2(0.3, 0.4) - arctan2(0, 0.5)
        θ₁ = 36.87° - 0° = 36.87°
        Solution: θ₁ = 36.87°, θ₂ = 0°
                    
    ## 4. Rotation Matrices
                    
    ### Euler Angles (Roll-Pitch-Yaw):
    ### Roll (rotation about X-axis):
        R_x(φ) = [1    0      0   ]
                 [0  cos(φ) -sin(φ)]
                 [0  sin(φ)  cos(φ)]
                    
    ### Pitch (rotation about Y-axis):
        R_y(θ) = [cos(θ)  0  sin(θ)]
                 [  0     1    0   ]
                 [-sin(θ) 0  cos(θ)]
    
    ### Yaw (rotation about Z-axis):
                    
        R_z(ψ) = [cos(ψ) -sin(ψ)  0]
                 [sin(ψ)  cos(ψ)  0]
                 [  0       0     1]
                    
    ### Example: Roll=30°, Pitch=45°, Yaw=60°
                    
        Step 1: Individual matrices
        R_x(30°) = [1   0     0   ]     R_y(45°) = [0.707  0  0.707]
                   [0  0.866 -0.5 ]                [  0    1    0  ]
                   [0  0.5   0.866]                [-0.707 0  0.707]

        R_z(60°) = [0.5  -0.866  0]
                   [0.866  0.5   0]
                   [  0     0    1]
    
        Step 2: Combined rotation R = R_z × R_y × R_x
        R = [0.433  -0.75   0.5  ]
            [0.901   0.25   0.354]
            [-0.25   0.612  0.75 ]
                    
    ## 5. SCARA Robot Kinematics
                
    ### Forward Kinematics:
    ### For SCARA with joints θ₁, θ₂, d₃, θ₄:
        x = L₁×cos(θ₁) + L₂×cos(θ₁ + θ₂)
        y = L₁×sin(θ₁) + L₂×sin(θ₁ + θ₂)
        z = d₃
        φ = θ₁ + θ₂ + θ₄
    
    ### Example Calculation:
        
        Given: L₁ = 0.35m, L₂ = 0.25m, θ₁ = 30°, θ₂ = 45°, d₃ = 0.1m, θ₄ = 0°
        x = 0.35×cos(30°) + 0.25×cos(30°+45°)
        x = 0.35×0.866 + 0.25×cos(75°) = 0.303 + 0.065 = 0.368m

        y = 0.35×sin(30°) + 0.25×sin(75°)
        y = 0.35×0.5 + 0.25×0.966 = 0.175 + 0.242 = 0.417m

        z = 0.1m
        φ = 30° + 45° + 0° = 75°
    
    ### End-effector pose: (0.368m, 0.417m, 0.1m, 75°)
                    
    ## 6. Transformation Composition
    ### Translation Matrix:
    
    ### T_trans = 
                [1  0  0  t_x]
                [0  1  0  t_y]
                [0  0  1  t_z]
                [0  0  0   1 ]
    
    ### Combined Transformation:
    ### T_combined = T_translation × T_rotation
    ### Example:
        Translation: (0.2, 0.3, 0.1), Rotation: 45° about Z-axis
                
        T_trans = [1  0  0  0.2]    T_rot = [0.707 -0.707  0  0]
                  [0  1  0  0.3]            [0.707  0.707  0  0]
                  [0  0  1  0.1]            [  0      0    1  0]
                  [0  0  0   1 ]            [  0      0    0  1]

        T_combined = [0.707 -0.707  0  0.2]
                     [0.707  0.707  0  0.3]
                     [  0      0    1  0.1]
                     [  0      0    0   1 ]
    """)
    
    # Export configuration
    st.markdown("### Export Configuration")
    try:
        export_data = {
            "robot_type": selected_robot,
            "dh_params": dh_params,
            "joint_types": joint_types,
            "joint_limits": joint_limits
        }
        
        config_json = json.dumps(export_data, indent=2, default=str)
        st.download_button(
            "Download Config",
            config_json,
            f"{selected_robot}_config.json",
            "application/json"
        )
        
    except Exception as e:
        st.error(f"Export error: {e}")

# Footer
st.markdown("---")
st.markdown("**NEBULA KNOWLAB** | Advanced Robotics Education Platform")
