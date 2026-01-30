# Multi-Channel Customer Service Centre Simulation

## Overview
This project implements a **Discrete Event Simulation (DES)** model for a multi-channel customer service centre handling phone calls, emails, and live chat interactions.

## Project Structure
```
simulation-techniques-des-customer-service/
│
├── README.md
├── QUICK_START.md
├── ASSIGNMENT_GUIDE.md
├── REPORT_TEMPLATE.md
├── Simulation_Techniques_Portfolio.md
│
├── customer_service_simulation.py
├── visualization_analysis.py
├── requirements.txt
│
├── customer_data_baseline.csv
├── customer_data_peak_demand.csv
├── customer_data_improvement.csv
├── simulation_results.csv
│
├── visualizations/
│   ├── overview_comparison.png
│   ├── channel_performance.png
│   ├── resource_utilization.png
│   └── cost_benefit_analysis.png
```

## Features
- **Three Communication Channels**: Phone, Email, Live Chat
- **Flexible Resource Management**: Specialized and multi-channel agents
- **Customer Abandonment**: Simulates customers leaving due to long wait times
- **Comprehensive KPIs**: 
  - Wait times (average, maximum)
  - Service times
  - Queue lengths
  - Resource utilization
  - Abandonment rates
- **Multiple Scenarios**:
  - **Baseline**: Normal operation
  - **Peak Demand**: 50% increase in customer arrivals
  - **Improvement**: Optimized staffing for peak demand

## Installation

1. Ensure Python 3.8+ is installed
2. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Step 1: Run the Simulation
```bash
python customer_service_simulation.py
```

This will:
- Run all three scenarios (Baseline, Peak, Improvement)
- Display KPI summaries in the console
- Generate CSV files with results:
  - `simulation_results.csv` - Comparison of all scenarios
  - `customer_data_baseline.csv` - Detailed customer data for Baseline
  - `customer_data_peak_demand.csv` - Detailed customer data for Peak
  - `customer_data_improvement.csv` - Detailed customer data for Improvement

### Step 2: Generate Visualizations
```bash
python visualization_analysis.py
```

This will:
- Create visualizations in the `visualizations/` folder:
  - `overview_comparison.png` - Overall KPI comparison
  - `channel_performance.png` - Channel-specific metrics
  - `resource_utilization.png` - Resource utilization analysis
  - `cost_benefit_analysis.png` - Cost and ROI analysis
- Print formatted tables for the report

## Simulation Parameters

### Baseline Scenario
- **Simulation Duration**: 480 minutes (8 hours)
- **Arrival Rates**: 
  - Phone: 20/hour
  - Email: 15/hour
  - Chat: 25/hour
- **Service Times** (mean):
  - Phone: 8 minutes
  - Email: 10 minutes
  - Chat: 5 minutes
- **Staffing**:
  - Phone agents: 5
  - Email agents: 3
  - Chat agents: 4
  - Multi-channel agents: 2

### Peak Demand Scenario
- Same staffing as Baseline
- **50% increase** in arrival rates for all channels

### Improvement Scenario
- Same arrival rates as Peak Demand
- **Enhanced staffing**:
  - Phone agents: 7 (+2)
  - Email agents: 4 (+1)
  - Chat agents: 6 (+2)
  - Multi-channel agents: 3 (+1)

## Key Performance Indicators (KPIs)

1. **Customer Throughput**: Total served vs. abandoned
2. **Abandonment Rate**: Percentage of customers who leave
3. **Average Wait Time**: Time spent in queue
4. **Average Service Time**: Time spent being served
5. **Resource Utilization**: Percentage of time agents are busy
6. **Queue Length**: Number of customers waiting

## Model Assumptions

1. **Arrival Process**: Exponential inter-arrival times (Poisson arrivals)
2. **Service Process**: Exponential service times
3. **Queue Discipline**: First-Come-First-Served (FCFS)
4. **Customer Patience**:
   - Phone: 10 minutes
   - Email: 60 minutes
   - Chat: 5 minutes
5. **Multi-channel agents** can serve any channel type
6. **No priority customers** (all treated equally)
7. **No breaks** for agents during simulation period

## Technical Implementation

### SimPy DES Framework
The simulation uses **SimPy**, a process-based discrete-event simulation framework:
- **Resources**: Model agents (limited capacity)
- **Processes**: Customer arrivals and service
- **Events**: Customer arrival, service start, service completion
- **Environment**: Manages simulation time

### Key Classes
- `SimulationConfig`: Stores scenario parameters
- `CustomerServiceCenter`: Main simulation model
- `CustomerMetrics`: Tracks individual customer journey
- `SimulationAnalyzer`: Calculates KPIs from results
- `SimulationVisualizer`: Creates charts and tables

## Results Interpretation

### Good Performance Indicators:
- Abandonment rate < 5%
- Average wait time < 5 minutes
- Resource utilization: 70-85% (optimal range)

### Poor Performance Indicators:
- Abandonment rate > 10%
- Average wait time > 10 minutes
- Resource utilization > 95% (overworked) or < 50% (underutilized)

## Customization

You can modify simulation parameters by editing the configuration functions in `customer_service_simulation.py`:
- `get_baseline_config()` - Baseline scenario
- `get_peak_config()` - Peak demand scenario
- `get_improvement_config()` - Improvement scenario

## For the Report

The simulation generates all necessary data for the assignment:

**Task 1 - Conceptual Model**: 
- See code documentation for entity-resource-queue description
- KPIs are clearly defined in `calculate_kpis()` method

**Task 2 - Implementation**:
- Full SimPy implementation provided
- Multiple scenarios with different configurations
- Model validation through KPI tracking

**Task 3 - Results**:
- CSV files contain all raw data
- Visualizations folder has publication-ready charts
- Console output provides formatted tables

## License
Academic use only - Part of BSc Computer Science coursework

## Author
BSc Computer Science and Digitisation  
Module: Simulation Techniques  
Date: January 2026
