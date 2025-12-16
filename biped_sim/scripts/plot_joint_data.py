#!/usr/bin/env python3

import pandas as pd
import matplotlib.pyplot as plt
import sys
import os

def plot_joint_data(csv_file):
    """Plot joint data from CSV log file"""
    
    # Read CSV
    df = pd.read_csv(csv_file)
    
    # Normalize timestamp to start at 0
    df['timestamp'] = df['timestamp'] - df['timestamp'].iloc[0]
    
    joint_names = [
        'left_hip_joint',
        'left_knee_joint', 
        'left_ankle_joint',
        'right_hip_joint',
        'right_knee_joint',
        'right_ankle_joint'
    ]
    
    # Create figure with subplots
    fig, axes = plt.subplots(4, 1, figsize=(14, 12))
    fig.suptitle('Biped Robot Joint Data', fontsize=16)
    
    # Plot positions
    ax = axes[0]
    for joint in joint_names:
        ax.plot(df['timestamp'], df[f'{joint}_position'], label=joint)
    ax.set_ylabel('Position (rad)')
    ax.set_title('Joint Positions')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True)
    
    # Plot velocities
    ax = axes[1]
    for joint in joint_names:
        ax.plot(df['timestamp'], df[f'{joint}_velocity'], label=joint)
    ax.set_ylabel('Velocity (rad/s)')
    ax.set_title('Joint Velocities')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True)
    
    # Plot accelerations
    ax = axes[2]
    for joint in joint_names:
        ax.plot(df['timestamp'], df[f'{joint}_acceleration'], label=joint)
    ax.set_ylabel('Acceleration (rad/s²)')
    ax.set_title('Joint Accelerations')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True)
    
    # Plot efforts (forces/torques)
    ax = axes[3]
    for joint in joint_names:
        ax.plot(df['timestamp'], df[f'{joint}_effort'], label=joint)
    ax.set_xlabel('Time (s)')
    ax.set_ylabel('Effort (N·m)')
    ax.set_title('Joint Efforts (Torques)')
    ax.legend(loc='upper right', fontsize=8)
    ax.grid(True)
    
    plt.tight_layout()
    
    # Save figure
    output_file = csv_file.replace('.csv', '_plots.png')
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"Plot saved to: {output_file}")
    
    plt.show()

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 plot_joint_data.py <path_to_csv_file>")
        print("\nOr to plot the most recent log:")
        print("python3 plot_joint_data.py --latest")
        sys.exit(1)
    
    if sys.argv[1] == '--latest':
        # Find most recent log file
        log_dir = 'biped_logs'
        if not os.path.exists(log_dir):
            print(f"Log directory '{log_dir}' not found")
            sys.exit(1)
        
        log_files = [f for f in os.listdir(log_dir) if f.endswith('.csv')]
        if not log_files:
            print("No log files found")
            sys.exit(1)
        
        csv_file = os.path.join(log_dir, sorted(log_files)[-1])
        print(f"Plotting latest log: {csv_file}")
    else:
        csv_file = sys.argv[1]
    
    if not os.path.exists(csv_file):
        print(f"File not found: {csv_file}")
        sys.exit(1)
    
    plot_joint_data(csv_file)

if __name__ == '__main__':
    main()
