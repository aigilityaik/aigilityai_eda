# All imports
import os
import traceback
import uuid  # Import uuid for generating unique identifiers

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


def task_1(df):
    try:
        return_string = ''
        image_found = False

        # Filter the relevant column
        delivery_times = df['delivery_time_hours']

        # Calculate mean and standard deviation
        mean_time = delivery_times.mean()
        std_time = delivery_times.std()

        # Plot the distribution of delivery times
        plt.figure(figsize=(12, 8))
        plt.hist(delivery_times, bins=30, alpha=0.7, color='skyblue', edgecolor='black')

        # Add vertical lines at mean and mean + 2*std
        plt.axvline(mean_time, color='red', linestyle='dashed', linewidth=2, label='Mean')
        plt.axvline(mean_time + 2*std_time, color='green', linestyle='dashed', linewidth=2, label='Mean + 2 Std Dev')

        # Enhance plot readability
        plt.xlabel('Delivery Time (hours)', fontsize=14)
        plt.ylabel('Frequency', fontsize=14)
        plt.title('Distribution of Delivery Times', fontsize=16)
        plt.legend(fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.7)

        # Autoscale axes
        plt.autoscale()

        # Set x-axis rotation to 90 degrees
        plt.xticks(rotation=90)

        # Generate a unique UUID for the filename
        unique_id = uuid.uuid4()

        # Save the plot with the UUID appended to the filename
        filename = f"images/task_1/delivery_time_distribution_{unique_id}.png"
        plt.savefig(filename, bbox_inches='tight')
        image_found = True

        # Append info about saved image
        return_string += f"Plot saved to {filename}\n"

        # Show the plot
        plt.show()

        # Clear the figure for any subsequent plots
        plt.clf()

        return return_string, image_found
    except Exception:
        print("Error occurred in task_1:", traceback.format_exc())
        return None, None


def task_3(df):
    try:
        return_string = ''
        image_found = False

        # Filter the dataframe to include only the relevant columns
        df_filtered = df[['agent_rating', 'delivery_time_hours', 'order_date']].copy()

        # Ensure correct data types
        df_filtered['agent_rating'] = df_filtered['agent_rating'].astype('float64')
        df_filtered['delivery_time_hours'] = df_filtered['delivery_time_hours'].astype('float64')
        df_filtered['order_date'] = pd.to_datetime(df_filtered['order_date'], format='%m/%d/%Y')

        # Set index with the correct datatype
        df_filtered.set_index(pd.to_datetime(df_filtered['order_date'], format='%m/%d/%Y'), inplace=True)
        # Drop the original 'order_date' column if no longer needed
        df_filtered.drop(columns=['order_date'], inplace=True)

        # Calculate weekly average agent ratings
        weekly_avg_rating = df_filtered['agent_rating'].resample('W').mean()

        # Plot 1: Weekly Average Agent Rating Over Time
        plt.figure(figsize=(12, 6))
        weekly_avg_rating.plot()
        plt.title('Weekly Average Agent Rating Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Week', fontsize=14)
        plt.ylabel('Average Agent Rating', fontsize=14)
        plt.grid(True)
        plt.xticks(rotation=90)
        plt.tight_layout()
        # Save the plot with a unique filename
        unique_id = uuid.uuid4()
        save_path_1 = f"images/task_3/weekly_avg_agent_rating_{unique_id}.png"
        os.makedirs("images/task_3", exist_ok=True)
        plt.savefig(save_path_1, bbox_inches='tight')

        image_found = True

        # Append info about the first plot to return_string
        return_string += f"Generated plot: {save_path_1}\n"

        # Plot 2: Boxplot of Delivery Time by Agent Rating
        plt.figure(figsize=(12, 6))
        sns.boxplot(x='agent_rating', y='delivery_time_hours', data=df_filtered)
        plt.title('Delivery Time Distribution by Agent Rating', fontsize=16, fontweight='bold')
        plt.xlabel('Agent Rating', fontsize=14)
        plt.ylabel('Delivery Time (hours)', fontsize=14)
        plt.grid(True)
        plt.xticks(rotation=90)
        plt.tight_layout()
        # Save the plot with a unique filename
        unique_id = uuid.uuid4()
        save_path_2 = f"images/task_3/delivery_time_by_agent_rating_{unique_id}.png"
        plt.savefig(save_path_2, bbox_inches='tight')

        image_found = True

        # Append info about the second plot to return_string
        return_string += f"Generated plot: {save_path_2}\n"

        return return_string, image_found
    except Exception:
        print("Error occurred in task_3:", traceback.format_exc())
        return None, None


def task_4(df):
    try:
        return_string = ''
        image_found = False

        # Filter the relevant columns
        df_filtered = df[['weather', 'delivery_time_hours']].copy()

        # Ensure 'weather' is of type str
        df_filtered['weather'] = df_filtered['weather'].astype(str)

        # Calculate the mean delivery time for each weather condition
        mean_delivery_time_by_weather = df_filtered.groupby('weather')['delivery_time_hours'].mean()

        # Prepare the output string for mean delivery times
        mean_str = "Mean delivery time by weather:\n" + str(mean_delivery_time_by_weather)
        return_string += mean_str + '\n'

        # Plot a boxplot to visualize delivery time variation across weather conditions
        plt.figure(figsize=(12, 8))
        sns.boxplot(x='weather', y='delivery_time_hours', data=df_filtered)
        plt.title('Delivery Time Distribution by Weather Condition', fontsize=16, fontweight='bold')
        plt.xlabel('Weather Condition', fontsize=14)
        plt.ylabel('Delivery Time (hours)', fontsize=14)
        plt.xticks(rotation=90, fontsize=12)
        plt.yticks(fontsize=12)
        plt.grid(True, which='both', linestyle='--', linewidth=0.5, alpha=0.7)
        plt.tight_layout()

        # Indicate that an image has been generated
        image_found = True

        # Generate a unique UUID for the filename
        unique_id = uuid.uuid4()

        # Save the plot with the UUID appended to the filename
        plt.savefig(f"images/task_4/delivery_time_by_weather_{unique_id}.png", bbox_inches='tight')

        # Identify the most reliable weather condition (with the lowest median delivery time)
        median_delivery_time_by_weather = df_filtered.groupby('weather')['delivery_time_hours'].median()
        most_reliable_weather = median_delivery_time_by_weather.idxmin()

        # Append the most reliable weather info to the return string
        most_reliable_str = f"\nThe most reliable weather condition (lowest median delivery time): {most_reliable_weather}"
        return_string += most_reliable_str

        # Clear the figure after saving
        plt.clf()

        return return_string, image_found
    except Exception:
        print("Error occurred in task_4:", traceback.format_exc())
        return None, None


def task_5(df):
    try:
        return_string = ''
        image_found = False

        # Select relevant columns
        df_filtered = df[['traffic', 'order_time', 'delivery_time_hours']].copy()

        # Ensure correct data types
        df_filtered['traffic'] = df_filtered['traffic'].astype('str')
        df_filtered['order_time'] = pd.to_datetime(df_filtered['order_time'], format='%m/%d/%Y %H:%M')
        df_filtered['delivery_time_hours'] = df_filtered['delivery_time_hours'].astype('float64')

        # Extract hour of day from order_time for analysis
        df_filtered['hour_of_day'] = df_filtered['order_time'].dt.hour

        # Create a pivot table for heatmap: average delivery_time_hours by traffic and hour_of_day
        pivot_table = df_filtered.pivot_table(
            index='traffic',
            columns='hour_of_day',
            values='delivery_time_hours',
            aggfunc='mean'
        )

        # Plot heatmap with enhanced readability
        plt.figure(figsize=(14, 8))
        sns.heatmap(pivot_table, annot=True, fmt=".2f", cmap='YlOrRd', cbar=True, linewidths=0.5, linecolor='gray')
        plt.title('Average Delivery Time Hours by Traffic Level and Hour of Day', fontsize=16, fontweight='bold')
        plt.xlabel('Hour of Day', fontsize=14)
        plt.ylabel('Traffic Level', fontsize=14)
        plt.xticks(rotation=90)
        plt.yticks(rotation=0)
        plt.grid(True, which='both', linestyle='--', linewidth=0.5, color='gray', alpha=0.7)
        plt.tight_layout()
        plt.grid(True)

        # Indicate that an image has been generated
        image_found = True

        # Generate a unique UUID for the filename
        unique_id = uuid.uuid4()

        # Save the plot with the UUID appended to the filename
        save_path = f"images/task_5/traffic_delay_heatmap_{unique_id}.png"
        plt.savefig(save_path, bbox_inches='tight')

        # Clear figure for next plot if any
        plt.clf()

        return return_string, image_found
    except Exception:
        print("Error occurred in task_5:", traceback.format_exc())
        return None, None


def task_16(df):
    return_string = ''
    image_found = False
    try:
        # Select relevant columns
        df_subset = df[['weather', 'traffic', 'delivery_time_hours']].copy()

        # Convert 'weather' and 'traffic' columns to string type
        df_subset['weather'] = df_subset['weather'].astype(str)
        df_subset['traffic'] = df_subset['traffic'].astype(str)

        # Group by weather and traffic, then compute mean delivery_time_hours for each combination
        grouped = df_subset.groupby(['weather', 'traffic'], as_index=False)['delivery_time_hours'].mean()

        # Pivot the data for visualization
        pivot_table = grouped.pivot(index='weather', columns='traffic', values='delivery_time_hours')

        # Update index datatype to string
        pivot_table.index = pivot_table.index.astype(str)

        # Plot heatmap to visualize the interaction effects
        plt.figure(figsize=(12, 8))
        sns.heatmap(pivot_table, annot=True, fmt=".2f", cmap='YlOrRd', cbar=True)
        plt.title('Average Delivery Time Hours by Weather and Traffic', fontsize=16, fontweight='bold')
        plt.ylabel('Weather', fontsize=14)
        plt.xlabel('Traffic', fontsize=14)
        plt.xticks(rotation=90)
        plt.yticks(rotation=0)
        plt.grid(True, which='both', linestyle='--', linewidth=0.5)
        plt.tight_layout()

        # Generate a unique UUID for the filename
        unique_id = uuid.uuid4()

        # Save the figure with the UUID appended to the filename
        filename = f"images/task_16/delivery_time_heatmap_{unique_id}.png"
        plt.savefig(filename, bbox_inches='tight')
        plt.clf()

        # Indicate that an image was generated
        image_found = True

        # Append information about image creation to return_string
        return_string += f"Heatmap saved to {filename}\n"

        return return_string, image_found
    except Exception:
        print("Error occurred in task_16:", traceback.format_exc())
        return None, None


def task_19(df):
    try:
        return_string = ''
        image_found = False

        # Filter the dataframe to include only the 'agent_rating' column
        agent_ratings = df[['agent_rating']]

        # Plot histogram of agent_rating with enhanced readability
        plt.figure(figsize=(10, 6))
        plt.hist(agent_ratings['agent_rating'], bins=20, color='skyblue', edgecolor='black')
        plt.title('Agent Rating Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('Agent Rating', fontsize=14)
        plt.ylabel('Frequency', fontsize=14)
        plt.grid(axis='both', linestyle='--', alpha=0.7)
        plt.xticks(rotation=90)
        plt.tight_layout()
        plt.autoscale()

        # Generate a unique UUID for the filename
        unique_id = uuid.uuid4()

        # Save the plot with the UUID appended to the filename
        filename = f"images/task_19/agent_rating_distribution_{unique_id}.png"
        plt.savefig(filename, bbox_inches='tight')
        image_found = True

        # Append confirmation message to return_string
        return_string += f"Plot saved to {filename}\n"

        plt.clf()

        return return_string, image_found
    except Exception:
        print("Error occurred in task_19:", traceback.format_exc())
        return None, None


def task_20(df):
    try:
        return_string = ''
        image_found = False

        # Select relevant columns
        df_filtered = df[['agent_rating', 'delivery_time_hours']]
        
        # Ensure correct data types
        df_filtered = df_filtered.astype({'agent_rating': 'float64', 'delivery_time_hours': 'float64'})
        
        # Calculate the correlation between agent_rating and delivery_time_hours
        correlation = df_filtered['agent_rating'].corr(df_filtered['delivery_time_hours'])
        
        # Append the result to return_string
        interim_result = f"Correlation between agent_rating and delivery_time_hours: {correlation}"
        return_string += interim_result + '\n'
        
        return return_string, image_found
    except Exception:
        print("Error occurred in task_20:", traceback.format_exc())
        return None, None


