import time
import board
import busio
import adafruit_mlx90640
import numpy as np

# --- Configuration ---
# Set the I2C frequency. 400kHz (400000 Hz) is a common and stable choice [1-3].
# Higher frequencies like 800kHz are also used [4], or even 1MHz after configuration changes [7, 8].
I2C_FREQUENCY = 400000 # Hz

# Define how many frames to read from the thermal camera
NUM_FRAMES_TO_READ = 10

# The MLX90640 sensor has a resolution of 24x32 pixels, totaling 768 individual temperature points per frame [1, 9].
MLX_PIXEL_COUNT = 24 * 32

# --- Hardware Setup ---
# Initialize the I2C bus. SCL and SDA are the clock and data lines for I2C communication [1-3].
i2c = busio.I2C(board.SCL, board.SDA, frequency=I2C_FREQUENCY)

# Initialize the MLX90640 sensor object with the I2C bus [1-3].
mlx = adafruit_mlx90640.MLX90640(i2c)

# Set the refresh rate of the MLX90640 sensor.
# REFRESH_2_HZ is a common default for simple tests, providing stability [1, 4].
# Other options like REFRESH_8_HZ or REFRESH_16_HZ are available for faster updates [2, 3].
mlx.refresh_rate = adafruit_mlx90640.RefreshRate.REFRESH_2_HZ

# --- Data Collection ---
# Create an empty list to store all temperature readings from the collected frames.
all_temperatures_across_frames = []
frames_successfully_read = 0

print(f"Starting to read {NUM_FRAMES_TO_READ} frames from the MLX90640 thermal camera...")

# Loop until the desired number of frames have been successfully read
while frames_successfully_read < NUM_FRAMES_TO_READ:
    # Create a NumPy array to hold the temperature data for the current frame [1].
    current_frame_data = np.zeros(MLX_PIXEL_COUNT)

    try:
        # Attempt to read a frame of temperature data from the MLX90640 sensor [1-4].
        mlx.getFrame(current_frame_data)

        # Add all temperature values from the current frame to our master list.
        all_temperatures_across_frames.extend(current_frame_data)
        frames_successfully_read += 1
        print(f"Successfully read frame {frames_successfully_read}/{NUM_FRAMES_TO_READ}.")

        # Introduce a small delay to prevent rapid polling and allow the sensor to refresh.
        time.sleep(0.1)

    except ValueError:
        # The MLX90640 can sometimes return a ValueError, especially during initial reads or
        # if the sensor data is not stable; the recommendation is to simply retry [1, 4].
        print("ValueError encountered during frame read, retrying...")
        continue # Continue to the next iteration to re-attempt reading the frame

# --- Data Analysis ---
# Convert the list of all collected temperatures into a NumPy array for numerical operations.
all_temperatures_np_array = np.array(all_temperatures_across_frames)

# Calculate the average temperature of all readings collected across all frames [1].
average_temp_celsius = np.mean(all_temperatures_np_array)

# Convert the average temperature from Celsius to Fahrenheit [1].
average_temp_fahrenheit = (9.0 / 5.0) * average_temp_celsius + 32.0

# --- Output Results ---
print("\n--- Temperature Summary ---")
print(f"Total frames successfully processed: {frames_successfully_read}")
print(f"**Average MLX90640 Temperature over {NUM_FRAMES_TO_READ} frames: {average_temp_celsius:2.1f}°C ({average_temp_fahrenheit:2.1f}°F)**")
print("--------------------------")
