"""
Self-Pulsing Spark Discharge Dashboard with Current-Limited Power Supply
Accurate simulation for CX-300A and similar supplies
Author: Srikar
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Current-Limited Spark Simulator", layout="wide", page_icon="⚡")

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem; 
        font-weight: bold; 
        color: #FF4B4B; 
        text-align: center;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        margin-bottom: 10px;
    }
    .sub-header {
        font-size: 1.8rem; 
        font-weight: bold; 
        color: #0068C9; 
        margin-top: 30px;
        border-bottom: 3px solid #0068C9;
        padding-bottom: 5px;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 15px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
        margin: 10px 0;
    }
    .metric-value {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 10px 0;
    }
    .metric-label {
        font-size: 1.1rem;
        opacity: 0.9;
    }
    .warning-box {
        background-color: #FFF3CD;
        border-left: 5px solid #FFC107;
        padding: 15px;
        margin: 15px 0;
        border-radius: 5px;
    }
    .success-box {
        background-color: #D4EDDA;
        border-left: 5px solid #28A745;
        padding: 15px;
        margin: 15px 0;
        border-radius: 5px;
    }
    .info-box {
        background-color: #D1ECF1;
        border-left: 5px solid #17A2B8;
        padding: 15px;
        margin: 15px 0;
        border-radius: 5px;
    }
    .cc-mode {
        background-color: #F8D7DA;
        border-left: 5px solid #DC3545;
        padding: 15px;
        margin: 15px 0;
        border-radius: 5px;
    }
    .cv-mode {
        background-color: #D4EDDA;
        border-left: 5px solid #28A745;
        padding: 15px;
        margin: 15px 0;
        border-radius: 5px;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">⚡ Current-Limited Power Supply Spark Simulator ⚡</p>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: gray;">Accurate Model for CX-300A and Similar Current-Limited HV Supplies</p>', unsafe_allow_html=True)

# Sidebar configuration
st.sidebar.markdown("## ⚙️ Power Supply Settings")

with st.sidebar.expander("🔌 CX-300A Power Supply", expanded=True):
    V_set = st.number_input("Voltage Setting (kV)", 
                           min_value=0.5, max_value=30.0, value=3.0, step=0.1,
                           help="Voltage knob setting on power supply")
    
    I_limit_mA = st.number_input("Current Limit (mA)", 
                                 min_value=0.1, max_value=20.0, value=10.0, step=0.1,
                                 help="Maximum current supply can deliver (typically 10 mA for CX-300A)")
    
    show_mode_indicator = st.checkbox("Show CV/CC Mode Indicator", value=True,
                                     help="Display whether supply is in Constant Voltage or Constant Current mode")

with st.sidebar.expander("🔧 Load Circuit Parameters", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        R_Mohm = st.number_input("Resistance (MΩ)", 
                                 min_value=0.1, max_value=50.0, value=2.0, step=0.1)
    with col2:
        num_needles = st.slider("Number of Needles", 
                               min_value=1, max_value=20, value=7)
    
    # Capacitor configuration
    st.markdown("**Capacitor Configuration:**")
    cap_config = st.radio("Capacitor Setup", 
                         ["Single Capacitor", "Two in Series", "Three or More in Series"],
                         help="Choose how capacitors are connected per needle")
    
    if cap_config == "Single Capacitor":
        C_total_pF = st.number_input("Capacitance (pF)", 
                                     min_value=1.0, max_value=10000.0, value=100.0, step=10.0,
                                     help="Single capacitor value per needle")
        C1_pF = C_total_pF
        C2_pF = None
        cap_display = f"{C_total_pF:.0f} pF (single)"
        
    elif cap_config == "Two in Series":
        C1_pF = st.number_input("Capacitor C1 (pF)", 
                               min_value=1.0, max_value=10000.0, value=100.0, step=10.0,
                               help="First capacitor")
        
        C2_pF = st.number_input("Capacitor C2 (pF)", 
                               min_value=1.0, max_value=10000.0, value=200.0, step=10.0,
                               help="Second capacitor in series with C1")
        
        C_total_pF = 1 / (1/C1_pF + 1/C2_pF)
        cap_display = f"{C1_pF:.0f} pF + {C2_pF:.0f} pF series = {C_total_pF:.2f} pF"
        
    else:  # Three or More
        num_caps = st.number_input("Number of capacitors in series", 
                                   min_value=3, max_value=10, value=3, step=1)
        
        st.markdown("**Enter capacitor values:**")
        cap_values = []
        cols = st.columns(min(num_caps, 3))
        for i in range(num_caps):
            col_idx = i % len(cols)
            with cols[col_idx]:
                cap_val = st.number_input(f"C{i+1} (pF)", 
                                         min_value=1.0, max_value=10000.0, 
                                         value=100.0, step=10.0,
                                         key=f"cap_{i}")
                cap_values.append(cap_val)
        
        # Calculate series capacitance: 1/C_total = 1/C1 + 1/C2 + 1/C3 + ...
        C_total_pF = 1 / sum([1/c for c in cap_values])
        C1_pF = cap_values[0]
        C2_pF = cap_values[1] if len(cap_values) > 1 else None
        
        cap_display = " + ".join([f"{c:.0f}" for c in cap_values]) + f" pF = {C_total_pF:.2f} pF"

with st.sidebar.expander("⚡ Spark Parameters", expanded=True):
    V_breakdown_kV = st.number_input("Breakdown Voltage (kV)", 
                                     min_value=0.5, max_value=10.0, 
                                     value=2.5, step=0.1)
    
    spark_R_ohm = st.number_input("Arc Resistance (Ω)", 
                                  min_value=10, max_value=10000, value=100, step=10)
    
    spark_duration_ns = st.number_input("Spark Duration (ns)", 
                                        min_value=1.0, max_value=1000.0, value=10.0, step=1.0)

with st.sidebar.expander("📈 Simulation Settings", expanded=False):
    sim_time_ms = st.number_input("Simulation Time (ms)", 
                                  min_value=0.1, max_value=100.0, value=2.0, step=0.1)

# Calculate parameters
R = R_Mohm * 1e6
C_total = C_total_pF * 1e-12  # Already calculated above based on configuration
tau = R * C_total
V_set_V = V_set * 1e3
I_limit = I_limit_mA * 1e-3
V_breakdown = V_breakdown_kV * 1e3
spark_duration = spark_duration_ns * 1e-9

# Calculate equivalent load resistance
R_eq = R / num_needles

# Determine operating mode
I_demand_initial = V_set_V / R_eq  # Current demand when capacitors are empty
is_current_limited = I_demand_initial > I_limit

# Calculate actual operating voltage in CC mode
if is_current_limited:
    V_actual_operating = I_limit * R_eq
    supply_mode = "CC (Current Limited)"
    mode_color = "cc-mode"
else:
    V_actual_operating = V_set_V
    supply_mode = "CV (Voltage Controlled)"
    mode_color = "cv-mode"

# Check if breakdown is possible
breakdown_possible = V_breakdown < V_actual_operating

if not breakdown_possible:
    st.error(f"⚠️ ERROR: Breakdown voltage ({V_breakdown_kV:.2f} kV) must be less than actual operating voltage ({V_actual_operating/1e3:.2f} kV)!")
    st.stop()

# Calculate charging current per needle
if is_current_limited:
    I_charge_per_needle = I_limit / num_needles  # Shared equally in CC mode
    I_charge_per_needle_avg = I_charge_per_needle  # Same for CC mode
    charging_mode = "Linear (Constant Current)"
    # Linear charging time
    t_charge = (C_total * V_breakdown) / I_charge_per_needle
else:
    # Exponential charging in CV mode
    I_charge_per_needle_avg = 0.632 * V_actual_operating / R
    I_charge_per_needle = I_charge_per_needle_avg  # Average value for display
    charging_mode = "Exponential (RC)"
    # Exponential charging time
    t_charge = -tau * np.log(1 - V_breakdown/V_actual_operating) if V_breakdown < V_actual_operating else np.inf

freq_per_needle = 1/t_charge if t_charge < np.inf else 0
energy_per_spark = 0.5 * C_total * V_breakdown**2
tau_discharge = spark_R_ohm * C_total

# Peak spark current (dual sources)
I_spark_capacitor = V_breakdown / spark_R_ohm
I_spark_supply = V_actual_operating / (R + spark_R_ohm)
peak_spark_current = I_spark_capacitor + I_spark_supply

# Average supply current
if is_current_limited:
    I_avg_supply = I_limit  # Always at limit in CC mode
else:
    I_avg_supply = num_needles * I_charge_per_needle_avg  # Sum of all needles in CV mode

# Main content
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "📈 Waveforms", "🔍 Operating Mode", "📋 Data Export"])

with tab1:
    st.markdown('<p class="sub-header">Power Supply Status</p>', unsafe_allow_html=True)
    
    # Show operating mode
    if show_mode_indicator:
        if is_current_limited:
            st.markdown(f"""
            <div class="cc-mode">
                <h3>⚠️ CC MODE - CURRENT LIMITED</h3>
                <p><b>Your power supply is operating in Constant Current mode!</b></p>
                <p>• Voltage setting: <b>{V_set:.1f} kV</b></p>
                <p>• Current demand: <b>{I_demand_initial*1e3:.1f} mA</b> (exceeds {I_limit_mA:.1f} mA limit)</p>
                <p>• Actual output voltage: <b>{V_actual_operating/1e3:.2f} kV</b> (dropped to limit current)</p>
                <p>• Actual current: <b>{I_limit_mA:.1f} mA</b> (at limit)</p>
                <p><b>⚡ Increasing voltage setting above {V_actual_operating/1e3:.1f} kV won't change output!</b></p>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="cv-mode">
                <h3>✅ CV MODE - VOLTAGE CONTROLLED</h3>
                <p><b>Your power supply is operating in Constant Voltage mode!</b></p>
                <p>• Voltage setting: <b>{V_set:.1f} kV</b></p>
                <p>• Actual output: <b>{V_actual_operating/1e3:.2f} kV</b></p>
                <p>• Current demand: <b>{I_demand_initial*1e3:.1f} mA</b> (below {I_limit_mA:.1f} mA limit)</p>
                <p>• Supply can deliver full voltage to load ✓</p>
            </div>
            """, unsafe_allow_html=True)
    
    # Circuit diagram
    st.markdown('<p class="sub-header">Circuit Configuration</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Power Supply & Load")
        
        # Build capacitor diagram dynamically
        if cap_config == "Single Capacitor":
            cap_diagram = f"""   Needle  Needle  ...  Needle  ← Sharp tips (in air gap)
     ↓        ↓             ↓
   [{C_total_pF:.0f}p]   [{C_total_pF:.0f}p]  ...  [{C_total_pF:.0f}p]  ← Single capacitor to GND"""
        elif cap_config == "Two in Series":
            cap_diagram = f"""   Needle  Needle  ...  Needle  ← Sharp tips (in air gap)
     ↓        ↓             ↓
   [{C1_pF:.0f}p]   [{C1_pF:.0f}p]  ...  [{C1_pF:.0f}p]  ← C1
     |        |             |
   [{C2_pF:.0f}p]   [{C2_pF:.0f}p]  ...  [{C2_pF:.0f}p]  ← C2 (series to GND)"""
        else:
            cap_diagram = f"""   Needle  Needle  ...  Needle  ← Sharp tips
     ↓        ↓             ↓
   {cap_display} (to GND)"""
        
        circuit_text = f"""
```
CX-300A Power Supply
  Setting: {V_set:.1f} kV, Limit: {I_limit_mA:.1f} mA
  Mode: {supply_mode}
  Actual: {V_actual_operating/1e3:.2f} kV at {I_avg_supply*1e3:.1f} mA
     |
     +----+----+----+--- ... ({num_needles} parallel circuits)
     |    |    |    |
   [R1] [R2] [R3] [R{num_needles}]  ← {R_Mohm:.1f} MΩ each
     |    |    |    |
     +----+----+----+---- Common HV Node (after resistors)
     |    |    |    |
{cap_diagram}
     |    |    |    |
     +----+----+----+---- GND
     
Physical layout per needle:
  +HV → [R] → Needle tip (sharp point)
              ↓
            [C1, C2, ...] to GND
            (capacitors in parallel with air gap)

When spark occurs:
  - Air gap becomes conductive
  - Both capacitors AND supply feed current through spark
  
Equivalent load: {R_eq/1e6:.2f} MΩ
Total C per needle: {C_total*1e12:.2f} pF ({cap_display})
τ per needle: {tau*1e6:.1f} μs
```
        """
        st.code(circuit_text, language="")
    
    with col2:
        st.markdown("### Operating Characteristics")
        st.markdown(f"""
        **Power Supply Behavior:**
        - Voltage demand: {V_set:.1f} kV
        - Current demand: {I_demand_initial*1e3:.1f} mA
        - {'⚠️ Exceeds limit!' if is_current_limited else '✓ Within limit'}
        
        **Actual Operation:**
        - Output voltage: **{V_actual_operating/1e3:.2f} kV**
        - Output current: **{I_avg_supply*1e3:.2f} mA**
        - Charging mode: **{charging_mode}**
        - Current/needle: **{I_charge_per_needle*1e3:.2f} mA**
        
        **Spark Behavior:**
        - Frequency: **{freq_per_needle/1e3:.2f} kHz** per needle
        - Total rate: **{freq_per_needle*num_needles/1e3:.1f} kHz**
        - Energy/spark: **{energy_per_spark*1e9:.1f} nJ**
        """)
    
    # Key metrics
    st.markdown('<p class="sub-header">Performance Metrics</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    metrics = [
        ("Actual Voltage", f"{V_actual_operating/1e3:.2f}", "kV"),
        ("Supply Current", f"{I_avg_supply*1e3:.2f}", "mA"),
        ("Spark Freq", f"{freq_per_needle/1e3:.2f}", "kHz/needle"),
        ("Energy/Spark", f"{energy_per_spark*1e9:.1f}", "nJ"),
        ("Peak Current", f"{peak_spark_current*1e3:.1f}", "mA"),
    ]
    
    for col, (label, value, unit) in zip([col1, col2, col3, col4, col5], metrics):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{unit}</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Detailed comparison
    st.markdown('<p class="sub-header">Comparison: Set vs Actual</p>', unsafe_allow_html=True)
    
    comparison_df = pd.DataFrame({
        'Parameter': ['Voltage', 'Current Demand', 'Actual Current', 'Operating Mode'],
        'Set/Expected': [
            f"{V_set:.2f} kV",
            f"{I_demand_initial*1e3:.1f} mA",
            f"{I_demand_initial*1e3:.1f} mA",
            "CV (if load permits)"
        ],
        'Actual Output': [
            f"{V_actual_operating/1e3:.2f} kV {'⚠️' if is_current_limited else '✓'}",
            f"Limited to {I_limit_mA:.1f} mA" if is_current_limited else f"{I_demand_initial*1e3:.1f} mA",
            f"{I_avg_supply*1e3:.2f} mA",
            f"{supply_mode}"
        ],
        'Status': [
            'Reduced' if is_current_limited else 'OK',
            'Limited' if is_current_limited else 'OK',
            'At Limit' if is_current_limited else 'OK',
            'CC Mode' if is_current_limited else 'CV Mode'
        ]
    })
    
    st.dataframe(comparison_df, use_container_width=True, hide_index=True)
    
    # Power analysis
    st.markdown('<p class="sub-header">Power Analysis</p>', unsafe_allow_html=True)
    
    avg_power_per_needle = freq_per_needle * energy_per_spark
    total_power = V_actual_operating * I_avg_supply
    power_in_sparks = num_needles * avg_power_per_needle
    power_in_resistors = total_power - power_in_sparks
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Power Draw", f"{total_power:.2f} W")
    with col2:
        st.metric("Power in Sparks", f"{power_in_sparks:.2f} W")
    with col3:
        st.metric("Power in Resistors", f"{power_in_resistors:.2f} W")
    with col4:
        efficiency = (power_in_sparks / total_power * 100) if total_power > 0 else 0
        st.metric("Spark Efficiency", f"{efficiency:.1f}%")

with tab2:
    st.markdown('<p class="sub-header">Voltage & Current Waveforms</p>', unsafe_allow_html=True)
    
    # Generate waveforms
    t_max = sim_time_ms * 1e-3
    n_points = min(int(t_max / (tau / 100)), 10000)
    t = np.linspace(0, t_max, n_points)
    
    # Generate voltage and current for one needle
    V_cap = np.zeros_like(t)
    I_charge = np.zeros_like(t)
    V_supply_actual = np.zeros_like(t)
    spark_markers = []
    
    num_cycles = int(t_max / t_charge) + 1
    for i in range(num_cycles):
        t_start = i * t_charge
        t_end = (i + 1) * t_charge
        if t_start > t_max:
            break
        
        mask = (t >= t_start) & (t < t_end)
        t_rel = t[mask] - t_start
        
        if is_current_limited:
            # Linear charging (constant current)
            V_cap[mask] = (I_charge_per_needle / C_total) * t_rel
            V_cap[mask] = np.minimum(V_cap[mask], V_breakdown)
            I_charge[mask] = I_charge_per_needle
            V_supply_actual[mask] = V_actual_operating
        else:
            # Exponential charging (RC)
            V_cap[mask] = V_actual_operating * (1 - np.exp(-t_rel / tau))
            I_charge[mask] = (V_actual_operating - V_cap[mask]) / R
            V_supply_actual[mask] = V_actual_operating
        
        if t_end <= t_max:
            spark_markers.append(t_end)
    
    # Create plots
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    
    # Plot 1: Capacitor voltage with supply voltage
    ax = axes[0, 0]
    ax.plot(t * 1e6, V_supply_actual / 1e3, 'g--', linewidth=2, alpha=0.5, 
            label=f'Supply Output: {V_actual_operating/1e3:.2f} kV')
    ax.plot(t * 1e6, V_cap / 1e3, 'b-', linewidth=1.5, label='Capacitor Voltage')
    ax.axhline(V_breakdown / 1e3, color='r', linestyle='--', linewidth=2, 
               alpha=0.7, label=f'Breakdown: {V_breakdown_kV:.2f} kV')
    
    for spark_t in spark_markers[:20]:
        ax.axvline(spark_t * 1e6, color='red', alpha=0.2, linewidth=1)
    
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Voltage (kV)', fontsize=11)
    title_mode = "LINEAR" if is_current_limited else "EXPONENTIAL"
    ax.set_title(f'Capacitor Voltage ({title_mode} Charging - {supply_mode})', 
                fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Plot 2: Charging current
    ax = axes[0, 1]
    ax.plot(t * 1e6, I_charge * 1e3, 'g-', linewidth=1.5)
    if is_current_limited:
        ax.axhline(I_charge_per_needle * 1e3, color='orange', linestyle='--', 
                   linewidth=2, label=f'Constant: {I_charge_per_needle*1e3:.2f} mA')
    else:
        avg_I = np.mean(I_charge) * 1e3
        ax.axhline(avg_I, color='orange', linestyle='--', 
                   linewidth=2, label=f'Average: {avg_I:.2f} mA')
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Current (mA)', fontsize=11)
    ax.set_title(f'Charging Current per Needle ({charging_mode})', 
                fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Plot 3: Comparison of charging modes
    ax = axes[1, 0]
    
    # Show what WOULD happen with unlimited current
    t_compare = np.linspace(0, t_charge * 2, 1000)
    
    if is_current_limited:
        # Show actual (linear) vs theoretical (exponential)
        V_linear = (I_charge_per_needle / C_total) * t_compare
        V_linear = np.minimum(V_linear, V_breakdown)
        
        V_exponential = V_actual_operating * (1 - np.exp(-t_compare / tau))
        V_exponential = np.minimum(V_exponential, V_breakdown)
        
        ax.plot(t_compare * 1e6, V_linear / 1e3, 'b-', linewidth=2.5, 
                label=f'Actual (CC): Linear, {t_charge*1e6:.1f} μs')
        ax.plot(t_compare * 1e6, V_exponential / 1e3, 'r--', linewidth=2, 
                alpha=0.5, label='Theoretical (no limit): Exponential')
        ax.axhline(V_breakdown / 1e3, color='orange', linestyle='--', linewidth=2)
    else:
        # Show exponential charging
        V_expo = V_actual_operating * (1 - np.exp(-t_compare / tau))
        ax.plot(t_compare * 1e6, V_expo / 1e3, 'b-', linewidth=2.5, 
                label=f'CV Mode: Exponential')
        ax.axhline(V_breakdown / 1e3, color='orange', linestyle='--', linewidth=2)
    
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Voltage (kV)', fontsize=11)
    ax.set_title('Single Charging Cycle Detail', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Plot 4: Total system current
    ax = axes[1, 1]
    I_total_system = I_charge * num_needles
    ax.plot(t * 1e6, I_total_system * 1e3, 'b-', linewidth=1.5, alpha=0.7)
    ax.axhline(I_avg_supply * 1e3, color='red', linestyle='--', linewidth=2, 
               label=f'Average: {I_avg_supply*1e3:.1f} mA')
    if is_current_limited:
        ax.axhline(I_limit * 1e3, color='orange', linestyle='-', linewidth=2.5, 
                   label=f'Supply Limit: {I_limit_mA:.1f} mA')
        ax.fill_between(t * 1e6, 0, I_limit * 1e3, alpha=0.1, color='red')
    
    ax.fill_between(t * 1e6, 0, I_total_system * 1e3, alpha=0.3)
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Total Current (mA)', fontsize=11)
    ax.set_title(f'Total System Current ({num_needles} Needles)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Charging Time", f"{t_charge*1e6:.1f} μs")
    with col2:
        st.metric("Spark Frequency", f"{freq_per_needle/1e3:.2f} kHz")
    with col3:
        num_sparks = int(t_max / t_charge) * num_needles
        st.metric(f"Sparks in {sim_time_ms:.1f} ms", f"{num_sparks:.0f}")
    with col4:
        st.metric("Charging Mode", charging_mode)

with tab3:
    st.markdown('<p class="sub-header">Operating Mode Analysis</p>', unsafe_allow_html=True)
    
    # Mode transition analysis
    st.markdown("### Voltage vs Current Demand")
    
    # Calculate CV/CC boundary
    V_cv_to_cc = I_limit * R_eq / 1e3  # Voltage where mode changes
    
    # Generate curves
    V_range = np.linspace(0.5, min(30, V_set * 2), 100)
    I_demand = (V_range * 1e3) / R_eq * 1e3  # mA
    I_actual = np.minimum(I_demand, I_limit * 1e3)  # mA, limited
    V_actual_range = (I_actual * 1e-3) * R_eq / 1e3  # kV
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    
    # Plot 1: Current vs Voltage Setting
    ax1.plot(V_range, I_demand, 'b--', linewidth=2, label='Current Demand', alpha=0.7)
    ax1.plot(V_range, I_actual, 'r-', linewidth=2.5, label='Actual Current')
    ax1.axhline(I_limit_mA, color='orange', linestyle='--', linewidth=2, 
                label=f'Current Limit: {I_limit_mA:.1f} mA')
    ax1.axvline(V_cv_to_cc, color='green', linestyle=':', linewidth=2, 
                label=f'CV→CC Transition: {V_cv_to_cc:.2f} kV')
    
    # Mark current operating point
    ax1.plot(V_set, I_avg_supply * 1e3, 'ko', markersize=12, 
             label=f'Your Setting: {V_set:.1f} kV')
    
    # Shade CV and CC regions
    ax1.fill_between(V_range[V_range <= V_cv_to_cc], 0, I_limit_mA * 1.5, 
                     alpha=0.1, color='green', label='CV Region')
    ax1.fill_between(V_range[V_range > V_cv_to_cc], 0, I_limit_mA * 1.5, 
                     alpha=0.1, color='red', label='CC Region')
    
    ax1.set_xlabel('Voltage Setting (kV)', fontsize=12)
    ax1.set_ylabel('Current (mA)', fontsize=12)
    ax1.set_title('Current vs Voltage Setting', fontsize=13, fontweight='bold')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=9)
    ax1.set_ylim([0, I_limit_mA * 1.5])
    
    # Plot 2: Actual Output Voltage vs Setting
    ax2.plot(V_range, V_range, 'b--', linewidth=2, label='Ideal (no limit)', alpha=0.7)
    ax2.plot(V_range, V_actual_range, 'r-', linewidth=2.5, label='Actual Output')
    ax2.axvline(V_cv_to_cc, color='green', linestyle=':', linewidth=2, 
                label=f'CV→CC: {V_cv_to_cc:.2f} kV')
    
    # Mark current operating point
    ax2.plot(V_set, V_actual_operating / 1e3, 'ko', markersize=12, 
             label=f'Your Point: {V_actual_operating/1e3:.2f} kV out')
    
    ax2.set_xlabel('Voltage Setting (kV)', fontsize=12)
    ax2.set_ylabel('Actual Output Voltage (kV)', fontsize=12)
    ax2.set_title('Output Voltage vs Setting', fontsize=13, fontweight='bold')
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=9)
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Mode recommendations
    st.markdown("### Operating Mode Recommendations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(f"""
        **CV Mode (Recommended for stability)**
        
        ✓ Voltage remains constant  
        ✓ Predictable exponential charging  
        ✓ Clean spark behavior  
        ✓ Better for research/reproducibility
        
        **To stay in CV mode:**
        - Set voltage < **{V_cv_to_cc:.2f} kV**
        - Current demand < {I_limit_mA:.1f} mA
        - Reduce number of needles, or
        - Increase resistance per needle
        
        **Recommended settings:**
        - Voltage: **{V_cv_to_cc * 0.8:.1f}-{V_cv_to_cc * 0.95:.1f} kV**
        - Expected current: **{(V_cv_to_cc * 0.9 * 1e3 / R_eq) * 1e3:.1f} mA**
        """)
    
    with col2:
        st.markdown(f"""
        **CC Mode (Maximum power)**
        
        ⚠️ Voltage drops to limit current  
        ⚠️ Linear charging (constant I)  
        ✓ Maximum available power  
        ✓ Self-regulating current
        
        **CC mode active when:**
        - Set voltage > **{V_cv_to_cc:.2f} kV**
        - Current demand > {I_limit_mA:.1f} mA
        - Supply automatically limits
        
        **Current configuration:**
        - **Mode: {supply_mode}**
        - Voltage setting: **{V_set:.1f} kV**
        - Actual output: **{V_actual_operating/1e3:.2f} kV**
        - Current: **{I_avg_supply*1e3:.2f} mA**
        
        {'⚠️ Supply is current-limiting!' if is_current_limited else '✓ Operating normally'}
        """)
    
    # What happens if you change settings
    st.markdown("### What If Analysis")
    
    settings_to_try = [
        ("Recommended CV", V_cv_to_cc * 0.9, "Stay below CC limit"),
        ("At CC boundary", V_cv_to_cc, "Just touching limit"),
        ("Your current", V_set, "Current setting"),
        ("High voltage", min(30, V_set * 1.5), "Much higher"),
    ]
    
    what_if_data = []
    for name, v_test, desc in settings_to_try:
        i_demand = (v_test * 1e3) / R_eq
        if i_demand > I_limit:
            mode = "CC"
            v_out = I_limit * R_eq / 1e3
            i_out = I_limit * 1e3
        else:
            mode = "CV"
            v_out = v_test
            i_out = i_demand * 1e3
        
        t_chg = (C_total * V_breakdown) / (i_out * 1e-3 / num_needles)
        freq = 1 / t_chg * 1e-3
        
        what_if_data.append({
            'Scenario': name,
            'Set (kV)': f"{v_test:.2f}",
            'Output (kV)': f"{v_out:.2f}",
            'Current (mA)': f"{i_out:.1f}",
            'Mode': mode,
            'Frequency (kHz)': f"{freq:.2f}",
            'Description': desc
        })
    
    st.dataframe(pd.DataFrame(what_if_data), use_container_width=True, hide_index=True)

with tab4:
    st.markdown('<p class="sub-header">Configuration Export</p>', unsafe_allow_html=True)
    
    # Export data
    export_data = {
        'Parameter': [
            '=== POWER SUPPLY ===',
            'Model',
            'Voltage Setting (kV)',
            'Current Limit (mA)',
            'Operating Mode',
            'Actual Output Voltage (kV)',
            'Actual Output Current (mA)',
            '',
            '=== CIRCUIT ===',
            'Number of Needles',
            'Resistance per Needle (MΩ)',
            'Capacitor Configuration',
            'Total C per Needle (pF)',
            'Equivalent Load (kΩ)',
            'Time Constant τ (μs)',
            '',
            '=== SPARK ===',
            'Breakdown Voltage (kV)',
            'Arc Resistance (Ω)',
            'Spark Duration (ns)',
            '',
            '=== PERFORMANCE ===',
            'Charging Mode',
            'Charging Time (μs)',
            'Spark Frequency (kHz)',
            'Energy per Spark (nJ)',
            'Current per Needle (mA)',
            'Peak Capacitor Current (mA)',
            'Peak Supply Current (mA)',
            'Peak Total Current (mA)',
            'Total System Power (W)',
            'Power in Sparks (W)',
            'Efficiency (%)',
        ],
        'Value': [
            '',
            'CX-300A (or similar)',
            f"{V_set:.2f}",
            f"{I_limit_mA:.2f}",
            supply_mode,
            f"{V_actual_operating/1e3:.2f}",
            f"{I_avg_supply*1e3:.2f}",
            '',
            '',
            f"{num_needles}",
            f"{R_Mohm:.2f}",
            cap_display,
            f"{C_total*1e12:.2f}",
            f"{R_eq/1e3:.2f}",
            f"{tau*1e6:.2f}",
            '',
            '',
            f"{V_breakdown_kV:.2f}",
            f"{spark_R_ohm:.0f}",
            f"{spark_duration_ns:.1f}",
            '',
            '',
            charging_mode,
            f"{t_charge*1e6:.2f}",
            f"{freq_per_needle/1e3:.3f}",
            f"{energy_per_spark*1e9:.2f}",
            f"{I_charge_per_needle*1e3:.3f}",
            f"{I_spark_capacitor*1e3:.2f}",
            f"{I_spark_supply*1e3:.2f}",
            f"{peak_spark_current*1e3:.2f}",
            f"{total_power:.3f}",
            f"{power_in_sparks:.3f}",
            f"{efficiency:.2f}",
        ]
    }
    
    df_export = pd.DataFrame(export_data)
    st.dataframe(df_export, use_container_width=True, hide_index=True)
    
    # Download
    csv = df_export.to_csv(index=False)
    st.download_button(
        label="📥 Download Full Configuration",
        data=csv,
        file_name=f'cx300a_config_{V_set:.0f}kV_{num_needles}needles.csv',
        mime='text/csv',
    )

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 20px;'>
    <p style='font-size: 1.1rem;'><b>💡 CX-300A Current-Limited Supply Simulator</b></p>
    <p><b>Key Insight:</b> Your 10 mA current limit determines actual behavior more than voltage setting!</p>
    <p style='margin-top: 15px;'>⚡ Developed for Plasma Physics Research ⚡</p>
</div>
""", unsafe_allow_html=True)
