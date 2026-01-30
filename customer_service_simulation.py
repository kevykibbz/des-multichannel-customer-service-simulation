"""
Discrete Event Simulation (DES) for Multi-Channel Customer Service Centre
Author: [Your Name]
Date: January 2026

This simulation models a customer service centre with three channels:
- Phone calls
- Email
- Live chat

The simulation tracks customer arrivals, queueing, service, and completion.
"""

import simpy
import random
import numpy as np
import pandas as pd
from dataclasses import dataclass, field
from typing import List, Dict
import json


@dataclass
class CustomerMetrics:
    """Stores metrics for each customer"""
    customer_id: int
    channel: str
    arrival_time: float
    service_start_time: float
    service_end_time: float
    wait_time: float
    service_time: float
    abandoned: bool = False
    
    
@dataclass
class SimulationConfig:
    """Configuration parameters for simulation scenarios"""
    scenario_name: str
    
    # Simulation parameters
    simulation_duration: int = 480  # 8 hours in minutes
    warmup_period: int = 60  # First hour as warmup
    
    # Arrival rates (customers per hour for each channel)
    phone_arrival_rate: float = 20
    email_arrival_rate: float = 15
    chat_arrival_rate: float = 25
    
    # Service times (mean in minutes)
    phone_service_mean: float = 8
    email_service_mean: float = 10
    chat_service_mean: float = 5
    
    # Resources
    num_phone_agents: int = 5
    num_email_agents: int = 3
    num_chat_agents: int = 4
    num_multi_channel_agents: int = 2  # Can handle any channel
    
    # Customer patience (max wait time in minutes before abandonment)
    phone_patience: float = 10
    email_patience: float = 60
    chat_patience: float = 5
    
    # Random seed for reproducibility
    random_seed: int = 42


class CustomerServiceCenter:
    """Main simulation class for the customer service centre"""
    
    def __init__(self, env: simpy.Environment, config: SimulationConfig):
        self.env = env
        self.config = config
        
        # Create resources (agents)
        self.phone_agents = simpy.Resource(env, capacity=config.num_phone_agents)
        self.email_agents = simpy.Resource(env, capacity=config.num_email_agents)
        self.chat_agents = simpy.Resource(env, capacity=config.num_chat_agents)
        self.multi_channel_agents = simpy.Resource(env, capacity=config.num_multi_channel_agents)
        
        # Metrics collection
        self.customer_metrics: List[CustomerMetrics] = []
        self.customer_counter = 0
        
        # Queue tracking for utilization
        self.queue_lengths: Dict[str, List[tuple]] = {
            'phone': [],
            'email': [],
            'chat': []
        }
        
        # Resource utilization tracking
        self.resource_utilization: Dict[str, List[tuple]] = {
            'phone': [],
            'email': [],
            'chat': [],
            'multi_channel': []
        }
        
    def customer_arrival(self, channel: str):
        """Generator for customer arrivals for a specific channel"""
        while True:
            # Calculate inter-arrival time based on arrival rate
            if channel == 'phone':
                rate = self.config.phone_arrival_rate
                patience = self.config.phone_patience
            elif channel == 'email':
                rate = self.config.email_arrival_rate
                patience = self.config.email_patience
            else:  # chat
                rate = self.config.chat_arrival_rate
                patience = self.config.chat_patience
            
            # Exponential inter-arrival time
            inter_arrival = random.expovariate(rate / 60)  # Convert to per minute
            yield self.env.timeout(inter_arrival)
            
            # Create new customer
            self.customer_counter += 1
            self.env.process(self.customer_service(self.customer_counter, channel, patience))
    
    def customer_service(self, customer_id: int, channel: str, patience: float):
        """Process for a single customer going through the service"""
        arrival_time = self.env.now
        
        # Record queue length
        queue_length = self.get_queue_length(channel)
        self.queue_lengths[channel].append((self.env.now, queue_length))
        
        # Determine which resources to try
        if channel == 'phone':
            primary_resource = self.phone_agents
            service_mean = self.config.phone_service_mean
        elif channel == 'email':
            primary_resource = self.email_agents
            service_mean = self.config.email_service_mean
        else:  # chat
            primary_resource = self.chat_agents
            service_mean = self.config.chat_service_mean
        
        # Try to get a specialized agent first
        primary_request = primary_resource.request()
        
        # Wait for specialized agent with patience timeout
        patience_timeout = self.env.timeout(patience)
        results = yield primary_request | patience_timeout
        
        # Check if we got the primary resource
        if primary_request in results:
            # Got specialized agent
            assigned_resource = primary_resource
            assigned_request = primary_request
        else:
            # Primary agent not available, try multi-channel agent
            primary_resource.release(primary_request)
            
            # Try multi-channel agent
            multi_request = self.multi_channel_agents.request()
            remaining_patience = patience - (self.env.now - arrival_time)
            
            if remaining_patience <= 0:
                # Customer already waited too long
                self.multi_channel_agents.release(multi_request)
                metrics = CustomerMetrics(
                    customer_id=customer_id,
                    channel=channel,
                    arrival_time=arrival_time,
                    service_start_time=self.env.now,
                    service_end_time=self.env.now,
                    wait_time=self.env.now - arrival_time,
                    service_time=0,
                    abandoned=True
                )
                self.customer_metrics.append(metrics)
                return
            
            # Wait for multi-channel agent
            patience_timeout2 = self.env.timeout(remaining_patience)
            results2 = yield multi_request | patience_timeout2
            
            if multi_request not in results2:
                # Customer abandoned
                self.multi_channel_agents.release(multi_request)
                metrics = CustomerMetrics(
                    customer_id=customer_id,
                    channel=channel,
                    arrival_time=arrival_time,
                    service_start_time=self.env.now,
                    service_end_time=self.env.now,
                    wait_time=self.env.now - arrival_time,
                    service_time=0,
                    abandoned=True
                )
                self.customer_metrics.append(metrics)
                return
            
            # Got multi-channel agent
            assigned_resource = self.multi_channel_agents
            assigned_request = multi_request
        
        # Service starts
        service_start_time = self.env.now
        wait_time = service_start_time - arrival_time
        
        # Service time follows exponential distribution
        service_time = random.expovariate(1 / service_mean)
        yield self.env.timeout(service_time)
        
        # Release the agent
        assigned_resource.release(assigned_request)
        
        service_end_time = self.env.now
        
        # Record metrics
        metrics = CustomerMetrics(
            customer_id=customer_id,
            channel=channel,
            arrival_time=arrival_time,
            service_start_time=service_start_time,
            service_end_time=service_end_time,
            wait_time=wait_time,
            service_time=service_time,
            abandoned=False
        )
        self.customer_metrics.append(metrics)
    
    def get_queue_length(self, channel: str) -> int:
        """Get current queue length for a channel"""
        if channel == 'phone':
            return len(self.phone_agents.queue)
        elif channel == 'email':
            return len(self.email_agents.queue)
        else:  # chat
            return len(self.chat_agents.queue)
    
    def track_resource_utilization(self):
        """Periodically track resource utilization"""
        while True:
            yield self.env.timeout(1)  # Check every minute
            
            # Record utilization for each resource type
            phone_util = self.phone_agents.count / self.phone_agents.capacity
            email_util = self.email_agents.count / self.email_agents.capacity
            chat_util = self.chat_agents.count / self.chat_agents.capacity
            multi_util = self.multi_channel_agents.count / self.multi_channel_agents.capacity
            
            self.resource_utilization['phone'].append((self.env.now, phone_util))
            self.resource_utilization['email'].append((self.env.now, email_util))
            self.resource_utilization['chat'].append((self.env.now, chat_util))
            self.resource_utilization['multi_channel'].append((self.env.now, multi_util))


class SimulationAnalyzer:
    """Analyzes simulation results and calculates KPIs"""
    
    def __init__(self, center: CustomerServiceCenter):
        self.center = center
        self.config = center.config
        self.df = self.create_dataframe()
    
    def create_dataframe(self) -> pd.DataFrame:
        """Convert customer metrics to pandas DataFrame"""
        data = []
        for metric in self.center.customer_metrics:
            data.append({
                'customer_id': metric.customer_id,
                'channel': metric.channel,
                'arrival_time': metric.arrival_time,
                'service_start_time': metric.service_start_time,
                'service_end_time': metric.service_end_time,
                'wait_time': metric.wait_time,
                'service_time': metric.service_time,
                'abandoned': metric.abandoned
            })
        return pd.DataFrame(data)
    
    def calculate_kpis(self) -> Dict:
        """Calculate Key Performance Indicators"""
        # Filter out warmup period
        df_analysis = self.df[self.df['arrival_time'] >= self.config.warmup_period].copy()
        
        kpis = {
            'scenario': self.config.scenario_name,
            'total_customers': len(df_analysis),
            'total_served': len(df_analysis[~df_analysis['abandoned']]),
            'total_abandoned': len(df_analysis[df_analysis['abandoned']]),
            'abandonment_rate': len(df_analysis[df_analysis['abandoned']]) / len(df_analysis) * 100 if len(df_analysis) > 0 else 0,
        }
        
        # Overall metrics
        served_df = df_analysis[~df_analysis['abandoned']]
        if len(served_df) > 0:
            kpis['avg_wait_time'] = served_df['wait_time'].mean()
            kpis['max_wait_time'] = served_df['wait_time'].max()
            kpis['avg_service_time'] = served_df['service_time'].mean()
            kpis['avg_total_time'] = (served_df['wait_time'] + served_df['service_time']).mean()
        else:
            kpis['avg_wait_time'] = 0
            kpis['max_wait_time'] = 0
            kpis['avg_service_time'] = 0
            kpis['avg_total_time'] = 0
        
        # Per-channel metrics
        for channel in ['phone', 'email', 'chat']:
            channel_df = df_analysis[df_analysis['channel'] == channel]
            channel_served = channel_df[~channel_df['abandoned']]
            
            prefix = f'{channel}_'
            kpis[f'{prefix}customers'] = len(channel_df)
            kpis[f'{prefix}served'] = len(channel_served)
            kpis[f'{prefix}abandoned'] = len(channel_df[channel_df['abandoned']])
            kpis[f'{prefix}abandonment_rate'] = len(channel_df[channel_df['abandoned']]) / len(channel_df) * 100 if len(channel_df) > 0 else 0
            
            if len(channel_served) > 0:
                kpis[f'{prefix}avg_wait_time'] = channel_served['wait_time'].mean()
                kpis[f'{prefix}max_wait_time'] = channel_served['wait_time'].max()
                kpis[f'{prefix}avg_service_time'] = channel_served['service_time'].mean()
            else:
                kpis[f'{prefix}avg_wait_time'] = 0
                kpis[f'{prefix}max_wait_time'] = 0
                kpis[f'{prefix}avg_service_time'] = 0
        
        # Resource utilization
        for resource in ['phone', 'email', 'chat', 'multi_channel']:
            util_data = self.center.resource_utilization[resource]
            if util_data:
                # Filter warmup period
                util_filtered = [(t, u) for t, u in util_data if t >= self.config.warmup_period]
                if util_filtered:
                    avg_util = np.mean([u for t, u in util_filtered])
                    kpis[f'{resource}_utilization'] = avg_util * 100
                else:
                    kpis[f'{resource}_utilization'] = 0
            else:
                kpis[f'{resource}_utilization'] = 0
        
        return kpis
    
    def print_kpi_summary(self, kpis: Dict):
        """Print a formatted summary of KPIs"""
        print(f"\n{'='*60}")
        print(f"Simulation Results: {kpis['scenario']}")
        print(f"{'='*60}\n")
        
        print(f"Overall Metrics:")
        print(f"  Total Customers: {kpis['total_customers']}")
        print(f"  Served: {kpis['total_served']}")
        print(f"  Abandoned: {kpis['total_abandoned']}")
        print(f"  Abandonment Rate: {kpis['abandonment_rate']:.2f}%")
        print(f"  Avg Wait Time: {kpis['avg_wait_time']:.2f} min")
        print(f"  Max Wait Time: {kpis['max_wait_time']:.2f} min")
        print(f"  Avg Service Time: {kpis['avg_service_time']:.2f} min")
        print(f"  Avg Total Time: {kpis['avg_total_time']:.2f} min\n")
        
        for channel in ['phone', 'email', 'chat']:
            prefix = f'{channel}_'
            print(f"{channel.capitalize()} Channel:")
            print(f"  Customers: {kpis[f'{prefix}customers']}")
            print(f"  Served: {kpis[f'{prefix}served']}")
            print(f"  Abandoned: {kpis[f'{prefix}abandoned']}")
            print(f"  Abandonment Rate: {kpis[f'{prefix}abandonment_rate']:.2f}%")
            print(f"  Avg Wait Time: {kpis[f'{prefix}avg_wait_time']:.2f} min")
            print(f"  Max Wait Time: {kpis[f'{prefix}max_wait_time']:.2f} min\n")
        
        print(f"Resource Utilization:")
        print(f"  Phone Agents: {kpis['phone_utilization']:.2f}%")
        print(f"  Email Agents: {kpis['email_utilization']:.2f}%")
        print(f"  Chat Agents: {kpis['chat_utilization']:.2f}%")
        print(f"  Multi-Channel Agents: {kpis['multi_channel_utilization']:.2f}%")
        print(f"\n{'='*60}\n")


def run_simulation(config: SimulationConfig) -> tuple:
    """Run a single simulation with given configuration"""
    # Set random seed for reproducibility
    random.seed(config.random_seed)
    np.random.seed(config.random_seed)
    
    # Create environment
    env = simpy.Environment()
    
    # Create service center
    center = CustomerServiceCenter(env, config)
    
    # Start customer arrival processes
    env.process(center.customer_arrival('phone'))
    env.process(center.customer_arrival('email'))
    env.process(center.customer_arrival('chat'))
    
    # Start resource utilization tracking
    env.process(center.track_resource_utilization())
    
    # Run simulation
    env.run(until=config.simulation_duration)
    
    # Analyze results
    analyzer = SimulationAnalyzer(center)
    kpis = analyzer.calculate_kpis()
    
    return center, analyzer, kpis


def get_baseline_config() -> SimulationConfig:
    """Baseline scenario configuration"""
    return SimulationConfig(
        scenario_name="Baseline",
        simulation_duration=480,  # 8 hours
        warmup_period=60,
        
        # Normal arrival rates
        phone_arrival_rate=20,
        email_arrival_rate=15,
        chat_arrival_rate=25,
        
        # Service times
        phone_service_mean=8,
        email_service_mean=10,
        chat_service_mean=5,
        
        # Current staffing
        num_phone_agents=5,
        num_email_agents=3,
        num_chat_agents=4,
        num_multi_channel_agents=2,
        
        # Customer patience
        phone_patience=10,
        email_patience=60,
        chat_patience=5,
        
        random_seed=42
    )


def get_peak_config() -> SimulationConfig:
    """Peak demand scenario configuration"""
    config = get_baseline_config()
    config.scenario_name = "Peak Demand"
    
    # Increase arrival rates by 50%
    config.phone_arrival_rate = 30
    config.email_arrival_rate = 22
    config.chat_arrival_rate = 37
    
    # Keep same staffing
    return config


def get_improvement_config() -> SimulationConfig:
    """Improved scenario configuration"""
    config = get_peak_config()
    config.scenario_name = "Improvement"
    
    # Increase staffing for peak demand
    config.num_phone_agents = 7
    config.num_email_agents = 4
    config.num_chat_agents = 6
    config.num_multi_channel_agents = 3
    
    return config


def main():
    """Main function to run all scenarios"""
    print("Multi-Channel Customer Service Centre Simulation")
    print("=" * 60)
    
    # Define scenarios
    scenarios = [
        get_baseline_config(),
        get_peak_config(),
        get_improvement_config()
    ]
    
    # Store all results
    all_kpis = []
    
    # Run each scenario
    for config in scenarios:
        print(f"\nRunning {config.scenario_name} scenario...")
        center, analyzer, kpis = run_simulation(config)
        all_kpis.append(kpis)
        analyzer.print_kpi_summary(kpis)
    
    # Create comparison DataFrame
    comparison_df = pd.DataFrame(all_kpis)
    
    # Save results
    comparison_df.to_csv('simulation_results.csv', index=False)
    print("\nResults saved to 'simulation_results.csv'")
    
    # Save detailed customer data for each scenario
    for config in scenarios:
        center, analyzer, _ = run_simulation(config)
        filename = f"customer_data_{config.scenario_name.lower().replace(' ', '_')}.csv"
        analyzer.df.to_csv(filename, index=False)
        print(f"Detailed data for {config.scenario_name} saved to '{filename}'")
    
    return comparison_df


if __name__ == "__main__":
    main()
