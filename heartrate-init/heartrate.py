import time, sys
import numpy as np
import qwiic_max3010x
from gpiozero import LED
from datetime import datetime

def initializeSensor():
  sensor = qwiic_max3010x.QwiicMax3010x()
  if not sensor.begin():
      print("MAX3010x not detected. Check wiring/I2C.", file=sys.stderr)
      sys.exit(1)
  # ...existing sensor setup code...
  try:
      # Method 1: Default setup
      setup_result = sensor.setup()
      print(f"Default setup result: {setup_result}")

      if not setup_result:
          print("Default setup failed, trying manual configuration...")

          # Method 2: Manual setup steps
          sensor.softReset()  # Reset sensor
          time.sleep(0.1)

          # Try basic LED configuration
          sensor.setLEDMode(0x02)  # Red and IR LEDs
          sensor.setADCRange(0x03)  # 16384 nA full scale
          sensor.setSampleRate(0x02)  # 200 samples per second
          sensor.setPulseWidth(0x03)  # 411us pulse width
          sensor.setPulseAmplitudeRed(0x24)  # Medium brightness
          sensor.setPulseAmplitudeIR(0x24)   # Medium brightness

          print("✅ Manual setup completed")

  except Exception as e:
      print(f"❌ Setup error: {e}")
      print("Trying basic read without full setup...")

  return sensor


def find_peaks(data, threshold):
    peaks = []
    for i in range(1, len(data)-1):
        if data[i] > data[i-1] and data[i] > data[i+1] and data[i] > threshold:
            peaks.append(i)
    return peaks

def collectSamples(sensor, length = 10, rate = 50):
  samples = []
  start_time = time.time()
  try:
      while time.time() - start_time < length:
          ir = sensor.getIR()
          # print(f"IR Value: {ir:8d}")
          if ir > 50000:  # Basic noise filter
              samples.append(ir)
          time.sleep(1/rate)
  except Exception as e:
      print(f"❌ Error collecting samples: {e}")
  return samples

def average_samples(samples, window_size=10):
    """
    Average samples in groups of window_size
    Args:
        samples: List of IR sensor readings
        window_size: Number of samples to average together (default 10)
    Returns:
        List of averaged values
    """
    averaged = []
    for i in range(0, len(samples), window_size):
        # Get a slice of window_size samples
        window = samples[i:i + window_size]
        # Only calculate average if we have enough samples
        if len(window) == window_size:
            avg = sum(window) / window_size
            averaged.append(avg)
            # print(f"Average for samples {i}-{i+window_size-1}: {avg:.2f}")
    return averaged

def getHeartRate(samples):
  if not samples:
      print("No valid samples to analyze.")
      return None

  window_size = 5
  avg_samples = average_samples(samples, window_size)

  # Find peaks in the signal
  mean = np.mean(avg_samples)
  print(f"Mean IR Value: {mean}")
  peaks = find_peaks(avg_samples, mean)
  print(f"Detected peaks at indices: {len(peaks)}")

  if len(peaks) > 1:
      # Calculate average time between peaks
      real_sample_rate = window_size * SAMPLE_TIME / len(samples)
      peak_intervals = np.diff(peaks)
      avg_interval = np.mean(peak_intervals) * real_sample_rate
      bpm = 60 / avg_interval
      return int(bpm)
  else:
      print("Not enough peaks detected.")
      return None

def blink_led(bpm):
    led = LED(18)
    if bpm:
        interval = 60 / bpm
        print(f"Blinking LED at {bpm} BPM ({interval:.2f} seconds per blink)")
        while True:
            # One on/off cycle per beat, so each half lasts half the interval
            led.on()
            time.sleep(interval / 2)
            led.off()
            time.sleep(interval / 2)
    else:
        print("Invalid BPM. LED will not blink.")

# Collect samples
SAMPLE_TIME = 10  # Collect for 10 seconds
SAMPLE_RATE = 50  # 50Hz sampling

print("Place your finger on the sensor and wait...")
time.sleep(2)  # Give time to place finger

# Initialize sensor
sensor = initializeSensor()
start_time = time.time()
try:
    samples = collectSamples(sensor, SAMPLE_TIME, SAMPLE_RATE)

    print(f"Collected {len(samples)} samples.")
    # Calculate BPM
    if len(samples) > 0:
        bpm = getHeartRate(samples)
        if bpm:
          print(f"Estimated Heart Rate: {bpm} BPM")
          blink_led(bpm)
    else:
        print("No valid samples collected. Check sensor placement.")

except Exception as e:
    print(f"❌ Error: {e}")

print("Test complete!")