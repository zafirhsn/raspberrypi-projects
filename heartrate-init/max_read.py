# save as max_read.py
import time, sys
import qwiic_max3010x

sensor = qwiic_max3010x.QwiicMax3010x()

if not sensor.begin():
    print("MAX3010x not detected. Check wiring/I2C.", file=sys.stderr)
    sys.exit(1)

print("✅ Sensor detected! Attempting setup...")

# Try different setup approaches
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
        sensor.setSampleRate(0x00)  # 50 samples per second
        sensor.setPulseWidth(0x03)  # 411us pulse width
        sensor.setPulseAmplitudeRed(0x24)  # Medium brightness
        sensor.setPulseAmplitudeIR(0x24)   # Medium brightness

        print("✅ Manual setup completed")

except Exception as e:
    print(f"❌ Setup error: {e}")
    print("Trying basic read without full setup...")

print("Attempting to read sensor data...")
try:
    for i in range(50):  # Try 10 reads
        red = sensor.getRed()
        ir = sensor.getIR()
        green = sensor.getGreen()
        print(f"Read {i+1}: Red: {red:8d} | IR: {ir:8d} | Green: {green:8d}")
        time.sleep(0.02)

except Exception as e:
    print(f"❌ Error reading sensor: {e}")

print("Test complete!")