import os
import inspect
import app_functions_eda
import json
import shutil
import pandas as pd
import numpy as np
from data_loader import *
from sklearn.impute import SimpleImputer

import warnings

warnings.filterwarnings("ignore")

IMAGE_SOURCE_FOLDER = "images"


def handle_missing_values(df):
    """
    Handles missing values in a pandas DataFrame by using appropriate imputation techniques
    for numerical and categorical columns.

    Parameters:
    df (pd.DataFrame): The input DataFrame with missing values.

    Returns:
    pd.DataFrame: A new DataFrame with missing values handled.
    """

    try:
        # if empty dataframe in parameter
        if df.empty:
            return df

        # Separate numerical and categorical columns
        numerical_cols, categorical_cols = [], []

        try:
            numerical_cols = df.select_dtypes(include=[np.number]).columns.to_list()
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns.to_list()
        except ValueError as e:
            numerical_cols, categorical_cols = [], []

        # Create imputers for numerical and categorical columns
        # For numerical columns, let's use the mean to fill in missing values
        numerical_imputer = SimpleImputer(strategy='mean')

        # For categorical columns, we'll use the most frequent value (mode)
        categorical_imputer = SimpleImputer(strategy='constant', fill_value='UNKNOWN', missing_values=None)

        # Impute the missing values
        if numerical_cols:
            df[numerical_cols] = numerical_imputer.fit_transform(df[numerical_cols])
        if categorical_cols:
            df[categorical_cols] = categorical_imputer.fit_transform(df[categorical_cols])

        return df

    except Exception as e:
        print(f"error while handling missing values: {e}")
        return df


def check_assertions_and_read_data(file_path, carryover_details_json, original_column_mapping_dict):
    """Checks assertions related to file extension, if file is empty, and column names,
    then reads data from the file into a DataFrame.

    Args:
        file_path (str): The path to the file.
        carryover_details_json (dict): JSON object containing details to validate against.

    Returns:
        pandas.DataFrame: DataFrame containing the data read from the file.

    Raises:
        AssertionError: If any of the assertions fail.
        Exception: If there is an error during file reading or assertion checks.
    """
    try:

        # Reading the data
        data_received_df = read_data_file(file_path)

        # Renaming the columns as per generated mapping
        data_received_df.rename(columns=original_column_mapping_dict, inplace=True)

        # Checking if file is empty
        assert data_received_df.shape[0] > 0, "File is empty"

        # Asserting column names
        expected_column_names = carryover_details_json["column_names"]
        received_column_names = list(set(data_received_df.columns))

        assert all(column in received_column_names for column in expected_column_names), \
            "Column names do not match or some columns are missing."

        data_received_df = data_received_df[expected_column_names]

        # handle missing values in the dataframe
        data_received_df = handle_missing_values(data_received_df.copy())

        return data_received_df

    except AssertionError as assertion_error:
        print(assertion_error)
        response = str(assertion_error)
        return response

    except Exception as e:
        print(e)
        response = str("Problem Occurred while reading file\n")
        return response


def run_all_functions_and_update_json(functions, data, tasks, task_names, tasks_feedbacks_json):
    """
    Run all functions, update JSON with results, and move images if saved.

    Args:
        functions (list): List of functions to execute.
        data (pd.DataFrame): Data to be passed to functions.
        tasks (list): List of tasks to update.
        task_names: The name of functions
        tasks_feedbacks_json: tasks dictionary with their single/concatenated feedbacks if any

    Returns:
        tuple: Updated tasks list and flag indicating successful execution.
    """
    try:
        # Execute all functions
        destination_folder = "static"
        if os.path.exists(destination_folder):
            shutil.rmtree(destination_folder)

        for i, ((name, func), task, task_name) in enumerate(zip(functions, tasks, task_names), start=1):

            if name != task_name:
                continue

            print(f"Executing {name}........... ")

            # create images folder if not exist and task folder inside images folder
            if not os.path.exists(IMAGE_SOURCE_FOLDER):
                os.makedirs(IMAGE_SOURCE_FOLDER)

            if not os.path.exists(f"{IMAGE_SOURCE_FOLDER}/{task_name}"):
                os.makedirs(f"{IMAGE_SOURCE_FOLDER}/{task_name}")

            try:
                sig = inspect.signature(func)
                if len(sig.parameters) == 0:
                    # function takes no args
                    result, image_saved = func()
                else:
                    # function expects at least 1 arg
                    result, image_saved = func(data.copy())

                image_list = []
                if image_saved:
                    # Define the source and destination folders
                    # destination_folder = "static"  # Update with your destination folder path

                    # Create the destination folder if it doesn't exist and task folder inside destination folder
                    if not os.path.exists(destination_folder):
                        os.makedirs(destination_folder)

                    if not os.path.exists(f"{destination_folder}/{task_name}"):
                        os.makedirs(f"{destination_folder}/{task_name}")

                    # Iterate through files in the source folder
                    for filename in os.listdir(f"{IMAGE_SOURCE_FOLDER}/{task_name}"):
                        # Check if the item is a file
                        if os.path.isfile(os.path.join(f"{IMAGE_SOURCE_FOLDER}/{task_name}/", filename)):
                            # Prepend '1' to the filename
                            new_filename = f"{i}_" + filename
                            # Construct the full paths for source and destination
                            source_path = os.path.join(f"{IMAGE_SOURCE_FOLDER}/{task_name}/", filename)
                            destination_path = os.path.join(destination_folder, f"{task_name}", new_filename)
                            destination_path = "./" + destination_path

                            image_list.append(destination_path)
                            shutil.move(source_path, destination_path)

                    print(f"Image(s) saved in: {destination_folder} folder")

                # Update task details
                task["stdout"] = result
                task["images_saved"] = image_list
                task["reject_feedback"] = tasks_feedbacks_json[task_name]

                print("---------Execution Completed---------\n")

                # Remove images folder
                if os.path.exists(IMAGE_SOURCE_FOLDER):
                    shutil.rmtree(IMAGE_SOURCE_FOLDER)

            except Exception as e:
                print(f"Error occurred during function execution during deployment: func_name = {name}:\n{e}")
                continue

        return tasks, True

    except Exception as e:
        print(f"Error occurred during function execution: {e}")
        return tasks, False


def process_app(file_path):
    """
    Process generated application
    """
    try:

        if file_path:

            # create tasks folder in images if does not exist
            with open("configs/task_names.json", "r") as file:
                task_names = json.load(file)

            # Read carryover json containing carryover details such as extension, column names etc
            carryover_details_json_path = os.path.join("configs/loader_output.json")
            with open(carryover_details_json_path, "r") as file_name:
                carryover_details_json = json.load(file_name)

            # Read task details json containing task details with their respective code
            tasks_details_json_path = os.path.join("configs/coder_output.json")
            with open(tasks_details_json_path, "r") as file_name:
                tasks_details_json = json.load(file_name)

            # Read task feedback details json containing all tasks feedbacks
            tasks_feedbacks = os.path.join("configs/tasks_feedbacks.json")
            with open(tasks_feedbacks, "r") as file_name:
                tasks_feedbacks_json = json.load(file_name)

            # Read column_rename to rename columns
            original_column_mapping_path = os.path.join("configs/original_column_mapping.json")
            with open(original_column_mapping_path, "r") as file_name:
                original_column_mapping_dict = json.load(file_name)

            data_received_df = check_assertions_and_read_data(file_path, carryover_details_json,
                                                              original_column_mapping_dict)

            if not isinstance(data_received_df, pd.DataFrame):
                return f"{data_received_df.data.decode('utf-8')}\n"

            # Get all functions from app_functions module
            members = inspect.getmembers(app_functions_eda)
            funcs = [(name, member) for name, member in members if inspect.isfunction(member)]
            funcs.sort(key=lambda x: inspect.getsourcelines(x[1])[1])

            # Filter only the required task functions
            original_funcs = funcs.copy()
            funcs = [(name, member) for name, member in original_funcs if name in task_names["task_names"]]

            # Execute functions and update JSON
            task_json_with_op, execution_successful = run_all_functions_and_update_json(funcs, data_received_df,
                                                                                        tasks_details_json,
                                                                                        task_names["task_names"],
                                                                                        tasks_feedbacks_json)

            with open("coder_output_updated.json", "w") as f:
                json.dump(task_json_with_op, f)

            returnable_json = {'EDA_output': task_json_with_op}

            return returnable_json

        else:
            print("Unable to read file")

    except Exception as e:
        print(f"Error occurred during upload: {e}")
        return "Execution failed\n"
