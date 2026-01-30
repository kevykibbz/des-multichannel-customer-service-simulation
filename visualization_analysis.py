"""
Visualization and Analysis Script for Customer Service Centre Simulation
Author: [Your Name]
Date: January 2026

This script creates visualizations and detailed analysis of the simulation results.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# Set style for better-looking plots
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


class SimulationVisualizer:
    """Creates visualizations for simulation results"""
    
    def __init__(self, results_file: str = 'simulation_results.csv'):
        """Initialize with results CSV file"""
        self.df = pd.read_csv(results_file)
        self.output_dir = Path('visualizations')
        self.output_dir.mkdir(exist_ok=True)
    
    def plot_comparison_overview(self):
        """Create overview comparison of key metrics across scenarios"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Scenario Comparison - Key Performance Indicators', fontsize=16, fontweight='bold')
        
        scenarios = self.df['scenario'].tolist()
        
        # 1. Customer throughput
        ax = axes[0, 0]
        x = np.arange(len(scenarios))
        width = 0.35
        
        served = self.df['total_served'].tolist()
        abandoned = self.df['total_abandoned'].tolist()
        
        ax.bar(x - width/2, served, width, label='Served', color='#2ecc71')
        ax.bar(x + width/2, abandoned, width, label='Abandoned', color='#e74c3c')
        
        ax.set_xlabel('Scenario', fontweight='bold')
        ax.set_ylabel('Number of Customers', fontweight='bold')
        ax.set_title('Customer Throughput')
        ax.set_xticks(x)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 2. Abandonment rate
        ax = axes[0, 1]
        abandonment_rates = self.df['abandonment_rate'].tolist()
        colors = ['#3498db', '#e67e22', '#9b59b6']
        
        bars = ax.bar(scenarios, abandonment_rates, color=colors)
        ax.set_ylabel('Abandonment Rate (%)', fontweight='bold')
        ax.set_title('Customer Abandonment Rate')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}%', ha='center', va='bottom')
        
        # 3. Average wait times
        ax = axes[1, 0]
        wait_times = self.df['avg_wait_time'].tolist()
        
        bars = ax.bar(scenarios, wait_times, color=colors)
        ax.set_ylabel('Wait Time (minutes)', fontweight='bold')
        ax.set_title('Average Customer Wait Time')
        ax.grid(True, alpha=0.3, axis='y')
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}', ha='center', va='bottom')
        
        # 4. Overall resource utilization
        ax = axes[1, 1]
        
        # Calculate average utilization across all resources
        avg_utilization = []
        for idx, row in self.df.iterrows():
            util = (row['phone_utilization'] + row['email_utilization'] + 
                   row['chat_utilization'] + row['multi_channel_utilization']) / 4
            avg_utilization.append(util)
        
        bars = ax.bar(scenarios, avg_utilization, color=colors)
        ax.set_ylabel('Utilization (%)', fontweight='bold')
        ax.set_title('Average Resource Utilization')
        ax.axhline(y=80, color='r', linestyle='--', label='Target (80%)', linewidth=2)
        ax.grid(True, alpha=0.3, axis='y')
        ax.legend()
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.1f}%', ha='center', va='bottom')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'overview_comparison.png', dpi=300, bbox_inches='tight')
        print(f"Saved: {self.output_dir / 'overview_comparison.png'}")
        plt.close()
    
    def plot_channel_performance(self):
        """Compare performance across different channels"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        fig.suptitle('Channel-Specific Performance Metrics', fontsize=16, fontweight='bold')
        
        scenarios = self.df['scenario'].tolist()
        channels = ['phone', 'email', 'chat']
        x = np.arange(len(scenarios))
        width = 0.25
        
        # 1. Wait times by channel
        ax = axes[0, 0]
        for i, channel in enumerate(channels):
            wait_times = self.df[f'{channel}_avg_wait_time'].tolist()
            ax.bar(x + i*width, wait_times, width, label=channel.capitalize())
        
        ax.set_xlabel('Scenario', fontweight='bold')
        ax.set_ylabel('Average Wait Time (minutes)', fontweight='bold')
        ax.set_title('Wait Time by Channel')
        ax.set_xticks(x + width)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # 2. Abandonment rates by channel
        ax = axes[0, 1]
        for i, channel in enumerate(channels):
            abandonment = self.df[f'{channel}_abandonment_rate'].tolist()
            ax.bar(x + i*width, abandonment, width, label=channel.capitalize())
        
        ax.set_xlabel('Scenario', fontweight='bold')
        ax.set_ylabel('Abandonment Rate (%)', fontweight='bold')
        ax.set_title('Abandonment Rate by Channel')
        ax.set_xticks(x + width)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # 3. Customer volume by channel
        ax = axes[1, 0]
        for i, channel in enumerate(channels):
            customers = self.df[f'{channel}_customers'].tolist()
            ax.bar(x + i*width, customers, width, label=channel.capitalize())
        
        ax.set_xlabel('Scenario', fontweight='bold')
        ax.set_ylabel('Number of Customers', fontweight='bold')
        ax.set_title('Customer Volume by Channel')
        ax.set_xticks(x + width)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # 4. Service quality score (inverse of wait time + abandonment)
        ax = axes[1, 1]
        
        for i, channel in enumerate(channels):
            # Calculate quality score: higher is better
            # Score = 100 - (normalized wait time + abandonment rate)
            wait_times = np.array(self.df[f'{channel}_avg_wait_time'].tolist())
            abandonment = np.array(self.df[f'{channel}_abandonment_rate'].tolist())
            
            # Normalize wait times to 0-50 scale
            max_wait = wait_times.max() if wait_times.max() > 0 else 1
            normalized_wait = (wait_times / max_wait) * 50
            
            # Quality score (higher is better)
            quality_score = 100 - (normalized_wait + abandonment/2)
            
            ax.bar(x + i*width, quality_score, width, label=channel.capitalize())
        
        ax.set_xlabel('Scenario', fontweight='bold')
        ax.set_ylabel('Quality Score', fontweight='bold')
        ax.set_title('Service Quality Score by Channel')
        ax.set_xticks(x + width)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'channel_performance.png', dpi=300, bbox_inches='tight')
        print(f"Saved: {self.output_dir / 'channel_performance.png'}")
        plt.close()
    
    def plot_resource_utilization(self):
        """Plot resource utilization comparison"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        fig.suptitle('Resource Utilization Analysis', fontsize=16, fontweight='bold')
        
        scenarios = self.df['scenario'].tolist()
        resources = ['phone', 'email', 'chat', 'multi_channel']
        resource_labels = ['Phone', 'Email', 'Chat', 'Multi-Channel']
        
        # 1. Stacked bar chart
        ax = axes[0]
        x = np.arange(len(scenarios))
        
        utilization_data = []
        for resource in resources:
            utilization_data.append(self.df[f'{resource}_utilization'].tolist())
        
        bottom = np.zeros(len(scenarios))
        colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12']
        
        for i, (data, label, color) in enumerate(zip(utilization_data, resource_labels, colors)):
            ax.bar(scenarios, data, label=label, color=color, alpha=0.8)
        
        ax.set_ylabel('Utilization (%)', fontweight='bold')
        ax.set_title('Resource Utilization by Type')
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        ax.axhline(y=80, color='r', linestyle='--', label='Target (80%)', linewidth=2)
        
        # 2. Heatmap
        ax = axes[1]
        
        utilization_matrix = []
        for resource in resources:
            utilization_matrix.append(self.df[f'{resource}_utilization'].tolist())
        
        utilization_matrix = np.array(utilization_matrix)
        
        im = ax.imshow(utilization_matrix, cmap='RdYlGn', aspect='auto', vmin=0, vmax=100)
        
        ax.set_xticks(np.arange(len(scenarios)))
        ax.set_yticks(np.arange(len(resources)))
        ax.set_xticklabels(scenarios)
        ax.set_yticklabels(resource_labels)
        ax.set_title('Resource Utilization Heatmap')
        
        # Add text annotations
        for i in range(len(resources)):
            for j in range(len(scenarios)):
                text = ax.text(j, i, f'{utilization_matrix[i, j]:.1f}%',
                             ha="center", va="center", color="black", fontweight='bold')
        
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Utilization (%)', rotation=270, labelpad=20)
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'resource_utilization.png', dpi=300, bbox_inches='tight')
        print(f"Saved: {self.output_dir / 'resource_utilization.png'}")
        plt.close()
    
    def plot_cost_benefit_analysis(self):
        """Create cost-benefit analysis visualization"""
        fig, axes = plt.subplots(1, 2, figsize=(15, 6))
        fig.suptitle('Cost-Benefit Analysis', fontsize=16, fontweight='bold')
        
        scenarios = self.df['scenario'].tolist()
        
        # Assume costs per agent per day
        phone_agent_cost = 200
        email_agent_cost = 180
        chat_agent_cost = 190
        multi_agent_cost = 220
        
        # Assume revenue per served customer
        revenue_per_customer = 50
        
        # Calculate from baseline config (would need to be passed or loaded)
        # For now, use example values
        staffing = {
            'Baseline': {'phone': 5, 'email': 3, 'chat': 4, 'multi': 2},
            'Peak Demand': {'phone': 5, 'email': 3, 'chat': 4, 'multi': 2},
            'Improvement': {'phone': 7, 'email': 4, 'chat': 6, 'multi': 3}
        }
        
        # 1. Cost vs Revenue
        ax = axes[0]
        
        costs = []
        revenues = []
        
        for scenario in scenarios:
            staff = staffing[scenario]
            daily_cost = (staff['phone'] * phone_agent_cost + 
                         staff['email'] * email_agent_cost +
                         staff['chat'] * chat_agent_cost +
                         staff['multi'] * multi_agent_cost)
            costs.append(daily_cost)
            
            # Revenue based on served customers (scaled for 1 day)
            served = self.df[self.df['scenario'] == scenario]['total_served'].values[0]
            revenue = served * revenue_per_customer / 8  # Scale to per hour then per day
            revenues.append(revenue)
        
        x = np.arange(len(scenarios))
        width = 0.35
        
        ax.bar(x - width/2, costs, width, label='Daily Cost', color='#e74c3c')
        ax.bar(x + width/2, revenues, width, label='Daily Revenue', color='#2ecc71')
        
        ax.set_ylabel('Amount ($)', fontweight='bold')
        ax.set_title('Cost vs Revenue Comparison')
        ax.set_xticks(x)
        ax.set_xticklabels(scenarios)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add value labels
        for i, (cost, revenue) in enumerate(zip(costs, revenues)):
            ax.text(i - width/2, cost, f'${cost:.0f}', ha='center', va='bottom')
            ax.text(i + width/2, revenue, f'${revenue:.0f}', ha='center', va='bottom')
        
        # 2. ROI and Service Level
        ax = axes[1]
        
        roi = [(r - c) / c * 100 for r, c in zip(revenues, costs)]
        service_level = [100 - self.df[self.df['scenario'] == s]['abandonment_rate'].values[0] 
                        for s in scenarios]
        
        ax2 = ax.twinx()
        
        color1 = '#3498db'
        color2 = '#e67e22'
        
        p1 = ax.bar(x - width/2, roi, width, label='ROI', color=color1)
        p2 = ax2.bar(x + width/2, service_level, width, label='Service Level', color=color2)
        
        ax.set_ylabel('ROI (%)', fontweight='bold', color=color1)
        ax2.set_ylabel('Service Level (%)', fontweight='bold', color=color2)
        ax.set_title('ROI and Service Level')
        ax.set_xticks(x)
        ax.set_xticklabels(scenarios)
        ax.tick_params(axis='y', labelcolor=color1)
        ax2.tick_params(axis='y', labelcolor=color2)
        ax.grid(True, alpha=0.3, axis='y')
        
        # Add legends
        lines1, labels1 = ax.get_legend_handles_labels()
        lines2, labels2 = ax2.get_legend_handles_labels()
        ax.legend(lines1 + lines2, labels1 + labels2, loc='upper left')
        
        plt.tight_layout()
        plt.savefig(self.output_dir / 'cost_benefit_analysis.png', dpi=300, bbox_inches='tight')
        print(f"Saved: {self.output_dir / 'cost_benefit_analysis.png'}")
        plt.close()
    
    def create_summary_tables(self):
        """Create formatted summary tables for the report"""
        print("\n" + "="*80)
        print("SUMMARY TABLES FOR REPORT")
        print("="*80 + "\n")
        
        # Table 1: Overall Performance
        print("Table 1: Overall Performance Metrics")
        print("-" * 80)
        
        summary_cols = ['scenario', 'total_customers', 'total_served', 'total_abandoned', 
                       'abandonment_rate', 'avg_wait_time', 'avg_service_time']
        summary_df = self.df[summary_cols].copy()
        summary_df.columns = ['Scenario', 'Total Customers', 'Served', 'Abandoned', 
                             'Abandonment Rate (%)', 'Avg Wait (min)', 'Avg Service (min)']
        
        # Format numbers
        summary_df['Abandonment Rate (%)'] = summary_df['Abandonment Rate (%)'].round(2)
        summary_df['Avg Wait (min)'] = summary_df['Avg Wait (min)'].round(2)
        summary_df['Avg Service (min)'] = summary_df['Avg Service (min)'].round(2)
        
        print(summary_df.to_string(index=False))
        print()
        
        # Table 2: Channel-Specific Metrics
        print("\nTable 2: Channel-Specific Performance")
        print("-" * 80)
        
        for channel in ['phone', 'email', 'chat']:
            print(f"\n{channel.upper()} Channel:")
            channel_cols = ['scenario', f'{channel}_customers', f'{channel}_served', 
                          f'{channel}_abandoned', f'{channel}_abandonment_rate', 
                          f'{channel}_avg_wait_time']
            channel_df = self.df[channel_cols].copy()
            channel_df.columns = ['Scenario', 'Customers', 'Served', 'Abandoned', 
                                 'Abandonment Rate (%)', 'Avg Wait (min)']
            
            channel_df['Abandonment Rate (%)'] = channel_df['Abandonment Rate (%)'].round(2)
            channel_df['Avg Wait (min)'] = channel_df['Avg Wait (min)'].round(2)
            
            print(channel_df.to_string(index=False))
        
        # Table 3: Resource Utilization
        print("\n\nTable 3: Resource Utilization")
        print("-" * 80)
        
        util_cols = ['scenario', 'phone_utilization', 'email_utilization', 
                    'chat_utilization', 'multi_channel_utilization']
        util_df = self.df[util_cols].copy()
        util_df.columns = ['Scenario', 'Phone Agents (%)', 'Email Agents (%)', 
                          'Chat Agents (%)', 'Multi-Channel Agents (%)']
        
        for col in util_df.columns[1:]:
            util_df[col] = util_df[col].round(2)
        
        print(util_df.to_string(index=False))
        print("\n" + "="*80 + "\n")
    
    def generate_all_visualizations(self):
        """Generate all visualizations at once"""
        print("\nGenerating visualizations...")
        print("="*60)
        
        self.plot_comparison_overview()
        self.plot_channel_performance()
        self.plot_resource_utilization()
        self.plot_cost_benefit_analysis()
        self.create_summary_tables()
        
        print("\n" + "="*60)
        print("All visualizations generated successfully!")
        print(f"Output directory: {self.output_dir.absolute()}")
        print("="*60)


def main():
    """Main function to run visualizations"""
    # Check if results file exists
    results_file = 'simulation_results.csv'
    
    if not Path(results_file).exists():
        print(f"Error: {results_file} not found!")
        print("Please run the simulation first (customer_service_simulation.py)")
        return
    
    # Create visualizer and generate all plots
    viz = SimulationVisualizer(results_file)
    viz.generate_all_visualizations()


if __name__ == "__main__":
    main()
