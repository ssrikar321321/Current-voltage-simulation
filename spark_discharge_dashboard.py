"""
Interactive Self-Pulsing Transient Spark Discharge Dashboard
Real-time simulation and analysis
Author: Srikar
"""

import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import Rectangle
import time

st.set_page_config(page_title="Spark Discharge Simulator", layout="wide", page_icon="⚡")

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
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">⚡ Self-Pulsing Spark Discharge Simulator ⚡</p>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; font-size: 1.2rem; color: gray;">Interactive Analysis for Independent RC Circuits with Transient Spark Discharge</p>', unsafe_allow_html=True)

# Sidebar configuration
st.sidebar.markdown("## ⚙️ Circuit Configuration")

with st.sidebar.expander("📊 DC Supply Parameters", expanded=True):
    V_supply = st.number_input("Supply Voltage (kV)", 
                               min_value=0.5, max_value=30.0, value=3.0, step=0.1,
                               help="DC high voltage supply")
    
with st.sidebar.expander("🔧 RC Circuit Parameters", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        R_Mohm = st.number_input("Resistance (MΩ)", 
                                 min_value=0.1, max_value=50.0, value=2.0, step=0.1,
                                 help="Charging resistance")
    with col2:
        num_needles = st.slider("Number of Needles", 
                               min_value=1, max_value=20, value=7,
                               help="Number of independent RC circuits")
    
    C1_pF = st.number_input("Capacitor C1 (pF)", 
                           min_value=1.0, max_value=10000.0, value=100.0, step=10.0,
                           help="First capacitor in series")
    
    C2_pF = st.number_input("Capacitor C2 (pF)", 
                           min_value=1.0, max_value=10000.0, value=100.0, step=10.0,
                           help="Second capacitor in series")

with st.sidebar.expander("⚡ Spark Parameters", expanded=True):
    V_breakdown_kV = st.number_input("Breakdown Voltage (kV)", 
                                     min_value=0.5, max_value=V_supply*1000, 
                                     value=min(2.5, V_supply*0.9), step=0.1,
                                     help="Voltage at which spark occurs")
    
    spark_R_ohm = st.number_input("Arc Resistance (Ω)", 
                                  min_value=10, max_value=10000, value=100, step=10,
                                  help="Resistance during spark discharge")
    
    spark_duration_ns = st.number_input("Spark Duration (ns)", 
                                        min_value=1.0, max_value=1000.0, value=10.0, step=1.0,
                                        help="Duration of each spark pulse")

with st.sidebar.expander("📈 Simulation Settings", expanded=False):
    sim_time_ms = st.number_input("Simulation Time (ms)", 
                                  min_value=0.1, max_value=100.0, value=1.0, step=0.1,
                                  help="Total simulation duration")
    
    show_single_needle = st.checkbox("Show Single Needle Detail", value=True,
                                     help="Display detailed view of one needle")
    
    selected_needle = 1
    if show_single_needle and num_needles > 1:
        selected_needle = st.slider("Select Needle for Detail", 
                                   min_value=1, max_value=num_needles, value=1)

# Calculate derived parameters
R = R_Mohm * 1e6
C_total = 1 / (1/C1_pF + 1/C2_pF) * 1e-12
tau = R * C_total
V_supply_V = V_supply * 1e3
V_breakdown = V_breakdown_kV * 1e3
spark_duration = spark_duration_ns * 1e-9

# Check if breakdown is possible
breakdown_possible = V_breakdown < V_supply_V

if not breakdown_possible:
    st.error("⚠️ ERROR: Breakdown voltage must be less than supply voltage!")
    st.stop()

# Calculate key metrics
t_charge = -tau * np.log(1 - V_breakdown/V_supply_V) if V_breakdown < V_supply_V else np.inf
freq_per_needle = 1/t_charge if t_charge < np.inf else 0
energy_per_spark = 0.5 * C_total * V_breakdown**2
tau_discharge = spark_R_ohm * C_total

# Peak spark current has TWO contributions (needles in PARALLEL with capacitors!):
# 1. Capacitor discharge: I_C = V_breakdown / R_spark
# 2. Supply through resistor: I_supply = V_supply / (R + R_spark)
I_spark_capacitor = V_breakdown / spark_R_ohm
I_spark_supply = V_supply_V / (R + spark_R_ohm)
peak_spark_current = I_spark_capacitor + I_spark_supply

# Estimate average charging current (integrate over one cycle)
I_avg_per_needle = 0.632 * V_supply_V / R  # Approximate average
I_total_avg = num_needles * I_avg_per_needle

# Main content area
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "📈 Waveforms", "🔍 Single Spark", "📋 Data Export"])

with tab1:
    st.markdown('<p class="sub-header">Circuit Overview</p>', unsafe_allow_html=True)
    
    # Circuit diagram (text-based)
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("### Circuit Configuration")
        circuit_text = f"""
```
        +{V_supply:.1f} kV DC
             |
    +--------+--------+--- ... ({num_needles} needles)
    |        |        |
  [{R_Mohm:.1f}M] [{R_Mohm:.1f}M] [{R_Mohm:.1f}M]  ← Charging resistors
    |        |        |
    +--------+--------+---- Common HV Node
    |        |        |
  [{C1_pF:.0f}p] [{C1_pF:.0f}p] [{C1_pF:.0f}p]  ← Capacitor C1
    |        |        |
  [{C2_pF:.0f}p] [{C2_pF:.0f}p] [{C2_pF:.0f}p]  ← Capacitor C2
    |        |        |
    +--------+--------+---- GND
    
  Needles (parallel to capacitors):
  Common Node → Needle tip → Air gap → GND
  
Total Capacitance per needle: {C_total*1e12:.2f} pF
Time Constant τ = {tau*1e6:.1f} μs
```
        """
        st.code(circuit_text, language="")
    
    with col2:
        st.markdown("### Operating Principle")
        st.markdown(f"""
        **Self-Pulsing Cycle:**
        1. 🔋 **Charging**: Capacitor charges through {R_Mohm:.1f} MΩ resistor
           - Needle is non-conducting (air gap open)
        2. ⚡ **Breakdown**: Sharp needle tip creates spark at {V_breakdown_kV:.2f} kV
           - High E-field at sharp tip initiates breakdown
        3. 💥 **Discharge**: TWO current sources feed the spark!
           - Capacitor: ~{I_spark_capacitor*1e3:.1f} mA (fast, ~{spark_duration_ns:.0f} ns)
           - Supply via R: ~{I_spark_supply*1e3:.1f} mA (continuous)
           - **Total peak**: ~{peak_spark_current*1e3:.1f} mA
        4. 🔄 **Repeat**: After capacitor empties, spark extinguishes, cycle repeats
        
        **Key: Needles in PARALLEL with capacitors**
        
        **Repetition Rate**: {freq_per_needle/1e3:.2f} kHz per needle
        
        **Total System Rate**: {freq_per_needle*num_needles/1e3:.1f} kHz
        """)
    
    # Key metrics in colored cards
    st.markdown('<p class="sub-header">Performance Metrics</p>', unsafe_allow_html=True)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    metrics = [
        ("Spark Frequency", f"{freq_per_needle/1e3:.2f}", "kHz/needle"),
        ("Avg Current", f"{I_avg_per_needle*1e3:.2f}", "mA/needle"),
        ("Total Current", f"{I_total_avg*1e3:.1f}", "mA"),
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
    
    # Detailed analysis table
    st.markdown('<p class="sub-header">Detailed Parameters</p>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Circuit Parameters**")
        params_df = pd.DataFrame({
            'Parameter': [
                'Supply Voltage',
                'Charging Resistance',
                'Total Capacitance',
                'Time Constant τ',
                'Breakdown Voltage',
                'Arc Resistance'
            ],
            'Value': [
                f"{V_supply:.2f} kV",
                f"{R_Mohm:.2f} MΩ",
                f"{C_total*1e12:.2f} pF",
                f"{tau*1e6:.1f} μs",
                f"{V_breakdown_kV:.2f} kV",
                f"{spark_R_ohm:.0f} Ω"
            ]
        })
        st.dataframe(params_df, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("**Performance Metrics**")
        perf_df = pd.DataFrame({
            'Metric': [
                'Charging Time',
                'Discharge Time Constant',
                'Spark Frequency',
                'Energy per Spark',
                'Average Current per Needle',
                'Total System Current'
            ],
            'Value': [
                f"{t_charge*1e6:.1f} μs",
                f"{tau_discharge*1e9:.2f} ns",
                f"{freq_per_needle/1e3:.2f} kHz",
                f"{energy_per_spark*1e9:.1f} nJ",
                f"{I_avg_per_needle*1e3:.2f} mA",
                f"{I_total_avg*1e3:.1f} mA"
            ]
        })
        st.dataframe(perf_df, use_container_width=True, hide_index=True)
    
    # Power analysis
    st.markdown('<p class="sub-header">Power Analysis</p>', unsafe_allow_html=True)
    
    # Add important note about parallel configuration
    st.markdown("""
    <div class="info-box">
        <b>⚡ Important: Needles in PARALLEL with Capacitors</b><br>
        During spark discharge, <b>TWO current sources</b> contribute:<br>
        1. <b>Capacitor discharge</b>: Dominant contributor (~{:.1f} mA peak), decays exponentially in ~{:.0f} ns<br>
        2. <b>Supply through resistor</b>: Continuous (~{:.2f} mA), limited by charging resistor<br>
        <b>Total peak current</b>: ~{:.1f} mA (both sources combined)
    </div>
    """.format(I_spark_capacitor*1e3, spark_duration_ns, I_spark_supply*1e3, peak_spark_current*1e3), 
    unsafe_allow_html=True)
    
    avg_power_per_needle = freq_per_needle * energy_per_spark
    total_power = num_needles * avg_power_per_needle
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Power per Needle", f"{avg_power_per_needle*1e3:.2f} mW")
    with col2:
        st.metric("Total System Power", f"{total_power:.2f} W")
    with col3:
        efficiency = (total_power / (V_supply_V * I_total_avg)) * 100 if I_total_avg > 0 else 0
        st.metric("Efficiency", f"{efficiency:.1f} %")

with tab2:
    st.markdown('<p class="sub-header">Voltage & Current Waveforms</p>', unsafe_allow_html=True)
    
    # Generate waveforms
    t_max = sim_time_ms * 1e-3
    n_points = min(int(t_max / (tau / 100)), 10000)  # Adaptive resolution
    t = np.linspace(0, t_max, n_points)
    
    # Generate sawtooth voltage pattern
    V_cap = np.zeros_like(t)
    I_charge = np.zeros_like(t)
    spark_markers = []
    
    num_cycles = int(t_max / t_charge) + 1
    for i in range(num_cycles):
        t_start = i * t_charge
        t_end = (i + 1) * t_charge
        if t_start > t_max:
            break
        
        mask = (t >= t_start) & (t < t_end)
        t_rel = t[mask] - t_start
        V_cap[mask] = V_supply_V * (1 - np.exp(-t_rel / tau))
        I_charge[mask] = (V_supply_V - V_cap[mask]) / R
        
        # Mark spark time
        if t_end <= t_max:
            spark_markers.append(t_end)
    
    # Create plots
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    
    # Plot 1: Capacitor voltage
    ax = axes[0, 0]
    ax.plot(t * 1e6, V_cap / 1e3, 'b-', linewidth=1.5, label='Capacitor Voltage')
    ax.axhline(V_breakdown / 1e3, color='r', linestyle='--', linewidth=2, alpha=0.7, label='Breakdown')
    
    for spark_t in spark_markers[:20]:  # Show first 20 sparks
        ax.axvline(spark_t * 1e6, color='red', alpha=0.2, linewidth=1)
    
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Voltage (kV)', fontsize=11)
    ax.set_title('Capacitor Voltage (One Needle)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    ax.set_ylim([0, V_supply * 1.1])
    
    # Plot 2: Charging current
    ax = axes[0, 1]
    ax.plot(t * 1e6, I_charge * 1e3, 'g-', linewidth=1.5)
    ax.axhline(I_avg_per_needle * 1e3, color='orange', linestyle='--', 
               linewidth=2, label=f'Average: {I_avg_per_needle*1e3:.2f} mA')
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Current (mA)', fontsize=11)
    ax.set_title('Charging Current (One Needle)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Plot 3: Frequency spectrum (bar chart of harmonics)
    ax = axes[1, 0]
    fundamental = freq_per_needle
    harmonics = [fundamental * i for i in range(1, 11)]
    amplitudes = [1/i for i in range(1, 11)]  # Approximate amplitudes
    
    ax.bar(np.array(harmonics)/1e3, amplitudes, width=0.5, alpha=0.7, color='purple')
    ax.set_xlabel('Frequency (kHz)', fontsize=11)
    ax.set_ylabel('Relative Amplitude', fontsize=11)
    ax.set_title('Frequency Content (Fundamental + Harmonics)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3, axis='y')
    
    # Plot 4: Total system current
    ax = axes[1, 1]
    # Simulate random phase for each needle
    I_total = np.zeros_like(t)
    for needle_idx in range(min(num_needles, 10)):  # Limit to 10 for visualization
        phase_offset = np.random.uniform(0, t_charge)
        for i in range(num_cycles):
            t_start = i * t_charge + phase_offset
            t_end = (i + 1) * t_charge + phase_offset
            if t_start > t_max:
                break
            
            mask = (t >= t_start) & (t < t_end)
            t_rel = t[mask] - t_start
            V_temp = V_supply_V * (1 - np.exp(-t_rel / tau))
            I_total[mask] += (V_supply_V - V_temp) / R
    
    ax.plot(t * 1e6, I_total * 1e3, 'b-', linewidth=1, alpha=0.7)
    ax.axhline(I_total_avg * 1e3, color='red', linestyle='--', 
               linewidth=2, label=f'Average: {I_total_avg*1e3:.1f} mA')
    ax.fill_between(t * 1e6, 0, I_total * 1e3, alpha=0.3)
    ax.set_xlabel('Time (μs)', fontsize=11)
    ax.set_ylabel('Total Current (mA)', fontsize=11)
    ax.set_title(f'Total Supply Current ({min(num_needles, 10)} Needles)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Statistics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Sparks per Second (One Needle)", f"{freq_per_needle:.0f} Hz")
    with col2:
        st.metric("Total System Sparks/sec", f"{freq_per_needle * num_needles/1e3:.1f} kHz")
    with col3:
        num_sparks_shown = min(len(spark_markers), int(t_max / t_charge))
        st.metric(f"Sparks in {sim_time_ms:.1f} ms", f"{num_sparks_shown * num_needles:.0f}")

with tab3:
    st.markdown('<p class="sub-header">Single Spark Event Analysis</p>', unsafe_allow_html=True)
    
    # Zoom into one spark event
    t_window = 200e-9  # 200 ns window
    t_spark = np.linspace(0, t_window, 1000)
    
    # Before spark: final charging
    t_before = t_spark[t_spark < 100e-9]
    V_before_start = V_breakdown * 0.95  # Start at 95% of breakdown
    V_before = V_before_start + (V_breakdown - V_before_start) * (t_before / 100e-9)
    
    # Spark discharge
    t_after = t_spark[t_spark >= 100e-9] - 100e-9
    V_after = V_breakdown * np.exp(-t_after / tau_discharge)
    
    # Current during discharge has TWO components (needles in parallel with capacitors!)
    I_capacitor = V_after / spark_R_ohm  # Decaying exponentially
    I_supply = V_supply_V / (R + spark_R_ohm) * np.ones_like(t_after)  # Constant
    I_discharge = I_capacitor + I_supply  # Total current
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    
    # Voltage during spark
    ax = axes[0, 0]
    ax.plot(t_before * 1e9, V_before / 1e3, 'b-', linewidth=3, label='Charging')
    ax.plot((t_after + 100e-9) * 1e9, V_after / 1e3, 'r-', linewidth=3, label='Discharge')
    ax.axvline(100, color='k', linestyle='--', linewidth=2, alpha=0.7, label='Breakdown')
    ax.set_xlabel('Time (ns)', fontsize=11)
    ax.set_ylabel('Voltage (kV)', fontsize=11)
    ax.set_title('Voltage During Single Spark Event', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    # Discharge current - showing BOTH sources
    ax = axes[0, 1]
    ax.plot((t_after + 100e-9) * 1e9, I_capacitor * 1e3, 'r--', linewidth=2, 
            alpha=0.7, label=f'Capacitor (~{max(I_capacitor)*1e3:.1f} mA)')
    ax.plot((t_after + 100e-9) * 1e9, I_supply * 1e3, 'g--', linewidth=2, 
            alpha=0.7, label=f'Supply (~{I_supply[0]*1e3:.2f} mA)')
    ax.plot((t_after + 100e-9) * 1e9, I_discharge * 1e3, 'b-', linewidth=3, 
            label=f'Total Peak: {max(I_discharge)*1e3:.1f} mA')
    ax.fill_between((t_after + 100e-9) * 1e9, 0, I_discharge * 1e3, alpha=0.2, color='blue')
    ax.axvline(100, color='k', linestyle='--', linewidth=2, alpha=0.7)
    ax.set_xlabel('Time (ns)', fontsize=11)
    ax.set_ylabel('Discharge Current (mA)', fontsize=11)
    ax.set_title('Spark Current: Capacitor + Supply Contributions', 
                fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=9)
    
    # Power dissipation
    ax = axes[1, 0]
    P_discharge = I_discharge**2 * spark_R_ohm
    ax.plot((t_after + 100e-9) * 1e9, P_discharge, 'orange', linewidth=3)
    ax.fill_between((t_after + 100e-9) * 1e9, 0, P_discharge, alpha=0.3, color='orange')
    ax.axvline(100, color='k', linestyle='--', linewidth=2, alpha=0.7)
    ax.set_xlabel('Time (ns)', fontsize=11)
    ax.set_ylabel('Power (W)', fontsize=11)
    ax.set_title(f'Instantaneous Power (Peak: {max(P_discharge):.1f} W)', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.set_yscale('log')
    
    # Energy release
    ax = axes[1, 1]
    E_cumulative = np.cumsum(P_discharge) * (t_after[1] - t_after[0]) if len(t_after) > 1 else np.zeros_like(P_discharge)
    ax.plot((t_after + 100e-9) * 1e9, E_cumulative * 1e9, 'purple', linewidth=3)
    ax.axhline(energy_per_spark * 1e9, color='r', linestyle='--', linewidth=2, 
               label=f'Total: {energy_per_spark*1e9:.1f} nJ')
    ax.axvline(100, color='k', linestyle='--', linewidth=2, alpha=0.7)
    ax.set_xlabel('Time (ns)', fontsize=11)
    ax.set_ylabel('Energy Released (nJ)', fontsize=11)
    ax.set_title('Cumulative Energy Release', fontsize=12, fontweight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend()
    
    plt.tight_layout()
    st.pyplot(fig)
    
    # Spark characteristics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Discharge Time (τ)", f"{tau_discharge*1e9:.2f} ns")
    with col2:
        st.metric("Peak Power", f"{max(P_discharge):.1f} W")
    with col3:
        st.metric("Energy Released", f"{energy_per_spark*1e9:.1f} nJ")
    with col4:
        charge_transferred = C_total * V_breakdown
        st.metric("Charge Transferred", f"{charge_transferred*1e12:.2f} pC")
    
    # Add breakdown of current contributions
    st.markdown("### Current Source Breakdown")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Capacitor Peak Current", f"{I_spark_capacitor*1e3:.2f} mA", 
                 help="Dominant fast discharge from capacitor")
    with col2:
        st.metric("Supply Contribution", f"{I_spark_supply*1e3:.2f} mA",
                 help="Continuous current through charging resistor")
    with col3:
        contribution_ratio = (I_spark_capacitor / peak_spark_current) * 100
        st.metric("Capacitor %", f"{contribution_ratio:.1f}%",
                 help="Percentage of peak current from capacitor")

with tab4:
    st.markdown('<p class="sub-header">Data Export & Comparison</p>', unsafe_allow_html=True)
    
    # Create comprehensive data table
    export_data = {
        'Parameter': [
            'Supply Voltage (kV)',
            'Resistance (MΩ)',
            'C1 (pF)',
            'C2 (pF)',
            'Total Capacitance (pF)',
            'Breakdown Voltage (kV)',
            'Arc Resistance (Ω)',
            'Spark Duration (ns)',
            'Number of Needles',
            '',  # Separator
            'Time Constant τ (μs)',
            'Charging Time (μs)',
            'Discharge τ (ns)',
            'Spark Frequency (kHz)',
            'Energy per Spark (nJ)',
            'Peak Discharge Current (mA)',
            'Capacitor Current Contribution (mA)',
            'Supply Current Contribution (mA)',
            'Avg Current per Needle (mA)',
            'Total System Current (mA)',
            'Power per Needle (mW)',
            'Total System Power (W)'
        ],
        'Value': [
            f"{V_supply:.2f}",
            f"{R_Mohm:.2f}",
            f"{C1_pF:.1f}",
            f"{C2_pF:.1f}",
            f"{C_total*1e12:.2f}",
            f"{V_breakdown_kV:.2f}",
            f"{spark_R_ohm:.0f}",
            f"{spark_duration_ns:.1f}",
            f"{num_needles}",
            '',
            f"{tau*1e6:.2f}",
            f"{t_charge*1e6:.2f}",
            f"{tau_discharge*1e9:.2f}",
            f"{freq_per_needle/1e3:.3f}",
            f"{energy_per_spark*1e9:.2f}",
            f"{peak_spark_current*1e3:.2f}",
            f"{I_spark_capacitor*1e3:.2f}",
            f"{I_spark_supply*1e3:.2f}",
            f"{I_avg_per_needle*1e3:.3f}",
            f"{I_total_avg*1e3:.2f}",
            f"{avg_power_per_needle*1e3:.3f}",
            f"{total_power:.3f}"
        ]
    }
    
    df_export = pd.DataFrame(export_data)
    
    st.dataframe(df_export, use_container_width=True, hide_index=True)
    
    # Download button
    csv = df_export.to_csv(index=False)
    st.download_button(
        label="📥 Download Configuration as CSV",
        data=csv,
        file_name=f'spark_discharge_config_{R_Mohm}M_{C_total*1e12:.0f}pF.csv',
        mime='text/csv',
    )
    
    # Comparison tool
    st.markdown("### 🔄 Quick Comparison Tool")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Current Configuration**")
        st.info(f"""
        - **R**: {R_Mohm:.1f} MΩ
        - **C**: {C_total*1e12:.1f} pF
        - **Frequency**: {freq_per_needle/1e3:.2f} kHz
        - **Current**: {I_avg_per_needle*1e3:.2f} mA/needle
        - **Energy/spark**: {energy_per_spark*1e9:.1f} nJ
        """)
    
    with col2:
        st.markdown("**What if...?**")
        
        # Quick comparison scenarios
        scenarios = {
            "Double R (slower, lower current)": 2.0,
            "Half R (faster, higher current)": 0.5,
            "1.5× C (slower, more energy)": 1.5,
            "0.75× C (faster, less energy)": 0.75
        }
        
        selected_scenario = st.selectbox("Select scenario:", list(scenarios.keys()))
        
        if "Double R" in selected_scenario or "Half R" in selected_scenario:
            R_new = R * scenarios[selected_scenario]
            C_new = C_total
        else:
            R_new = R
            C_new = C_total * scenarios[selected_scenario]
        
        tau_new = R_new * C_new
        t_charge_new = -tau_new * np.log(1 - V_breakdown/V_supply_V)
        freq_new = 1/t_charge_new
        I_avg_new = 0.632 * V_supply_V / R_new
        energy_new = 0.5 * C_new * V_breakdown**2
        
        st.success(f"""
        - **R**: {R_new/1e6:.1f} MΩ ({R_new/R:.2f}×)
        - **C**: {C_new*1e12:.1f} pF ({C_new/C_total:.2f}×)
        - **Frequency**: {freq_new/1e3:.2f} kHz ({freq_new/freq_per_needle:.2f}×)
        - **Current**: {I_avg_new*1e3:.2f} mA ({I_avg_new/I_avg_per_needle:.2f}×)
        - **Energy/spark**: {energy_new*1e9:.1f} nJ ({energy_new/energy_per_spark:.2f}×)
        """)

# Footer with instructions
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: gray; padding: 20px;'>
    <p style='font-size: 1.1rem;'><b>💡 How to Use This Dashboard:</b></p>
    <p>1. Adjust parameters in the left sidebar<br>
    2. View real-time calculations in the Dashboard tab<br>
    3. Analyze waveforms and spark characteristics<br>
    4. Export your configuration for documentation</p>
    <p style='margin-top: 20px; font-size: 0.9rem;'>
    ⚡ <b>Self-Pulsing Spark Discharge Simulator v1.0</b> | Developed for Plasma Physics Research ⚡
    </p>
</div>
""", unsafe_allow_html=True)
