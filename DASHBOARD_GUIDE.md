# Interactive Spark Discharge Dashboard - Quick Start Guide

## 🚀 How to Run

### Option 1: Local Installation

```bash
# Install required packages
pip install streamlit numpy matplotlib pandas

# Run the dashboard
streamlit run spark_discharge_dashboard.py
```

The dashboard will automatically open in your web browser at `http://localhost:8501`

### Option 2: Direct Command

```bash
streamlit run spark_discharge_dashboard.py
```

---

## 🎮 Dashboard Features

### 1. **Circuit Configuration Panel** (Left Sidebar)

Control all circuit parameters in real-time:

#### DC Supply Parameters
- **Supply Voltage (0.5-30 kV)**: Your constant HV DC supply
  - Default: 3 kV
  - Adjust based on your power supply capabilities

#### RC Circuit Parameters
- **Resistance (0.1-50 MΩ)**: Charging resistor
  - 2 MΩ → faster charging, more frequent sparks, higher current
  - 10 MΩ → slower charging, fewer sparks, lower current
  
- **Number of Needles (1-20)**: Independent RC circuits
  - Default: 7 needles
  - Each operates independently

- **Capacitor C1 (1-10,000 pF)**: First series capacitor
  - Default: 100 pF

- **Capacitor C2 (1-10,000 pF)**: Second series capacitor
  - Default: 100 pF
  - Total: C_total = 1/(1/C1 + 1/C2)

#### Spark Parameters
- **Breakdown Voltage (0.5-30 kV)**: When spark occurs
  - Default: 2.5 kV
  - Must be less than supply voltage!
  - Sharp needles lower this (field enhancement)

- **Arc Resistance (10-10,000 Ω)**: Resistance during spark
  - Default: 100 Ω
  - Determines peak discharge current

- **Spark Duration (1-1000 ns)**: How long each spark lasts
  - Default: 10 ns
  - Typical for transient sparks

#### Simulation Settings
- **Simulation Time (0.1-100 ms)**: Duration to simulate
  - Default: 1 ms
  - Longer times show more spark cycles

- **Single Needle Detail**: Toggle detailed view
  - Select which needle to analyze in detail

---

## 📊 Dashboard Tabs

### Tab 1: Dashboard
**Main overview with key metrics:**

- **Circuit Overview**: Text-based circuit diagram
- **Operating Principle**: How self-pulsing works
- **Performance Metrics**: 5 key metrics in colored cards
  - Spark Frequency (kHz per needle)
  - Average Current (mA per needle)
  - Total Current (mA)
  - Energy per Spark (nJ)
  - Peak Current (mA)
- **Detailed Parameters**: Complete circuit specifications
- **Power Analysis**: Power consumption and efficiency

**Example metrics with 2 MΩ, 50 pF:**
- Frequency: ~5.6 kHz per needle
- Avg Current: ~0.9 mA per needle
- Total Current: ~6.5 mA (7 needles)
- Energy/Spark: 156 nJ
- Peak Current: 25 mA

### Tab 2: Waveforms
**Time-domain visualization:**

Four plots:
1. **Capacitor Voltage**: Sawtooth waveform showing charge/discharge
   - Shows breakdown level
   - Marks spark events
   
2. **Charging Current**: Current through resistor
   - Exponential decay during each cycle
   - Average current marked

3. **Frequency Spectrum**: Fundamental frequency + harmonics
   - Shows spectral content of sparks
   
4. **Total System Current**: Combined current from all needles
   - Shows random phasing of independent needles
   - Average total current marked

**Statistics shown:**
- Sparks per second (one needle)
- Total system spark rate
- Total number of sparks in simulation

### Tab 3: Single Spark
**Nanosecond-scale analysis of one spark event:**

Four detailed plots:
1. **Voltage During Spark**: 200 ns window
   - Charging phase (approaching breakdown)
   - Discharge phase (exponential decay)
   
2. **Discharge Current**: Peak current during spark
   - Typically 25-100 mA
   - Fast (~10 ns duration)

3. **Instantaneous Power**: Power dissipated in arc
   - Log scale (can reach hundreds of Watts!)
   - Very brief

4. **Cumulative Energy**: Energy released
   - Should match calculated energy (0.5 × C × V²)

**Key metrics:**
- Discharge time constant
- Peak power
- Energy released
- Charge transferred

### Tab 4: Data Export
**Save and compare configurations:**

- **Export Table**: All parameters and calculated values
- **Download CSV**: Save configuration for documentation
- **Comparison Tool**: "What if" scenarios
  - Double/half resistance
  - Change capacitance
  - See immediate impact on all metrics

---

## 💡 Usage Examples

### Example 1: Understanding Your Current Setup

**Goal**: Analyze 7 needles with 2 MΩ, 100+100 pF

1. Set parameters:
   - Voltage: 3 kV
   - Resistance: 2 MΩ
   - C1: 100 pF, C2: 100 pF
   - Breakdown: 2.5 kV
   - Needles: 7

2. Check Dashboard tab:
   - See ~5.6 kHz spark rate
   - Total current ~6.5 mA
   - 156 nJ per spark

3. View Waveforms tab:
   - Observe sawtooth voltage
   - See charging current decay
   - Note total system behavior

4. Examine Single Spark tab:
   - Zoom into nanosecond scale
   - See rapid discharge (~10 ns)
   - Peak current ~25 mA

### Example 2: Comparing 2 MΩ vs 10 MΩ

**Goal**: Understand resistance effect

**Setup A: 2 MΩ**
1. Set R = 2 MΩ
2. Note metrics:
   - Frequency: 5.6 kHz
   - Current: 6.5 mA total
   - τ = 100 μs

**Setup B: 10 MΩ**
1. Change R to 10 MΩ
2. Compare metrics:
   - Frequency: 1.1 kHz (5× slower!)
   - Current: 1.1 mA (5× lower!)
   - τ = 500 μs (5× longer)

**Conclusion**: Resistance primarily controls current and frequency

### Example 3: Capacitance Effect

**Goal**: See what changing C1 + C2 does

**Setup A: 100+100 pF (50 pF total)**
- Frequency: 5.6 kHz
- Energy: 156 nJ
- Current: 6.5 mA

**Setup B: 100+200 pF (66.7 pF total)**
- Frequency: 4.2 kHz (25% slower)
- Energy: 208 nJ (33% higher!)
- Current: ~6.5 mA (same!)

**Conclusion**: Capacitance affects energy and frequency, but NOT average current

### Example 4: Optimizing for Application

**For maximum spark rate:**
- Lower R (use 1 MΩ or less)
- Lower C (use 50 pF)
- → Frequent, small energy pulses

**For maximum energy per spark:**
- Keep R moderate (2 MΩ)
- Increase C (use 200+ pF)
- → Fewer, but stronger sparks

**For minimum power consumption:**
- Increase R (10 MΩ)
- → Low current, low frequency
- Same peak spark intensity!

---

## 🎯 Key Parameters to Understand

### Time Constant (τ = RC)
- **Physical meaning**: Time for capacitor to charge to 63% of supply voltage
- **Impact**: Determines charging time and spark frequency
- **Your setup**: 
  - 2 MΩ × 50 pF = 100 μs
  - 10 MΩ × 50 pF = 500 μs

### Charging Time
- **Formula**: t = -τ × ln(1 - V_breakdown/V_supply)
- **For 2.5 kV breakdown from 3 kV**: t ≈ 1.79 × τ
- **Your setup**:
  - 2 MΩ: ~179 μs
  - 10 MΩ: ~896 μs

### Spark Frequency
- **Formula**: f = 1 / charging_time
- **Your setup**:
  - 2 MΩ: ~5.6 kHz per needle
  - 10 MΩ: ~1.1 kHz per needle
  - Total (7 needles): ~39 kHz or ~8 kHz

### Energy Per Spark
- **Formula**: E = 0.5 × C × V²
- **Your setup**:
  - 50 pF, 2.5 kV: 156 nJ
  - 67 pF, 2.5 kV: 208 nJ
- **Independent of R!**

### Average Current
- **Approximate**: I ≈ 0.6-0.7 × V_supply / R
- **Your setup**:
  - 2 MΩ: ~0.9 mA per needle, 6.3 mA total
  - 10 MΩ: ~0.18 mA per needle, 1.3 mA total

### Peak Discharge Current
- **Formula**: I_peak = V_breakdown / R_arc
- **Your setup**: 2.5 kV / 100 Ω = 25 mA
- **Independent of R and C!** (set by arc)

---

## 🔍 Troubleshooting

### Problem: "Breakdown voltage must be less than supply"
**Solution**: Reduce breakdown voltage or increase supply voltage

### Problem: Dashboard not updating
**Solution**: Make sure to change values in sidebar, plots auto-update

### Problem: Waveforms look wrong
**Solution**: Check that:
- Breakdown < Supply voltage
- Time constant is reasonable (1-1000 μs)
- Simulation time is at least 5× τ

### Problem: Want to see more/fewer cycles
**Solution**: Adjust "Simulation Time" in sidebar
- More time → more cycles shown
- Less time → zoom into behavior

---

## 📚 Advanced Features

### Comparison Tool (Tab 4)
Quickly compare scenarios:
1. Select baseline configuration
2. Choose "What if" scenario
3. See immediate comparison
4. No need to manually change parameters

### Export Functionality
Save your configurations:
1. Set desired parameters
2. Go to Data Export tab
3. Click "Download Configuration as CSV"
4. File includes all parameters and metrics
5. Use for documentation or analysis

### Multi-Needle Simulation
Realistic phasing:
- Each needle has random phase offset
- Total current shows combined effect
- See how independent operation looks

---

## 🎓 Learning Objectives

After using this dashboard, you should understand:

1. **Self-pulsing mechanism**: How RC time constant creates automatic repetition
2. **R vs C effects**: 
   - R controls frequency AND current
   - C controls energy/spark and frequency
   - C does NOT control average current
3. **Time scales**:
   - Charging: microseconds
   - Sparking: nanoseconds
   - 1000× difference!
4. **Current types**:
   - Average (DC): set by R
   - Peak (discharge): set by arc
5. **Power distribution**:
   - Most time charging (low power)
   - Brief sparks (high power)
   - Average determines total

---

## 📞 Support & Feedback

For questions or issues:
1. Check parameter ranges in sidebar
2. Verify breakdown < supply voltage
3. Try default values (2 MΩ, 50 pF, 3 kV)

**Developed for plasma physics research**
**Version**: 1.0
**Author**: Srikar
**Date**: February 2026

---

## 🌟 Tips for Best Results

1. **Start with defaults**: Get familiar with baseline behavior
2. **Change one thing**: Vary R, then C, then voltage separately
3. **Use comparison tool**: Quick "what if" analysis
4. **Export configs**: Save interesting configurations
5. **Watch waveforms**: Understanding comes from visualization
6. **Check single spark**: See nanosecond dynamics
7. **Verify calculations**: Match your measurements

---

Enjoy exploring your self-pulsing transient spark discharge system! ⚡
