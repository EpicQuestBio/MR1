/*
 * Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
 * Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
 * SPDX-License-Identifier: CC0-1.0
 */

/**
 * @file config.h
 * @brief Global Firmware Configuration Constants
 */

#pragma once

#include <stdint.h>

// =============================================================================
// Hardware Compatibility & Release Identification (synced with hardware_versions.json)
// =============================================================================
#define MR1_HW_REV                 "B"
#define MR1_HW_RELEASE             "v1.0.0-rc2"

// =============================================================================
// Sampling & Acquisition Constants
// =============================================================================
#define DEFAULT_SAMPLE_RATE_HZ     100000   // 100 kHz continuous throughput
#define MAX_SAMPLE_RATE_HZ         100000
#define MIN_SAMPLE_RATE_HZ           1000
#define ADC_TIMER_PERIOD_US            10   // 10 microseconds @ 100 kHz

// ADC Reference & Cartridge Amplifier Readout Calibration (U18 MAX6070 + Dual Route)
#define ADC_VREF_V                 2.500f   // U18 MAX6070BAUT25+T precision reference (±2.500V diff)
#define ADC_VOCM_V                 1.250f   // R25/R36 10k/10k mid-scale common-mode
#define AMP_ROUTE1_GAIN_OHMS    10.784e9f   // Route 1: 1.0 GOhm * 11.0x (U16) * 0.9804x (U17+10k)
#define AMP_ROUTE2_GAIN_OHMS     97.69e3f   // Route 2: 100 kOhm * 0.9769x (R32+U17+10k)

#define SAMPLES_PER_FRAME              64   // Binary packet payload size
#define RING_BUFFER_FRAME_COUNT        32   // Ring buffer capacity (2048 samples)

// =============================================================================
// Bias & Voltage Range Constants (MCP4822 High-Throughput DAC)
// =============================================================================
#define DAC_SPI_CLOCK_HZ          20000000  // 20 MHz rated maximum SPI clock
#define DAC_MAX_UPDATE_RATE_SPS   1000000   // 1.0 MSPS theoretical single-channel burst limit
#define DAC_DEFAULT_UPDATE_RATE_SPS 200000  // 200 kSPS small-signal settling rate (4.5us resolving)
#define DAC_MAX_FULL_POWER_FREQ_HZ   85480  // 85.5 kHz full-power bandwidth at 1x gain (0.55 V/us slew)
#define DAC_WAVE_LUT_SIZE             256   // Precomputed 256-sample DDS waveform lookup table

#define DAC_VREF_1X_MV            2048.0f   // MCP4822 internal 1x reference (0 to 2.048V)
#define DAC_VREF_2X_MV            4096.0f   // MCP4822 internal 2x reference (0 to 4.096V)
#define DAC_VREF_MV               2048.0f   // Default reference matching ADR4520 offset
#define BIAS_MIN_MV              -2457.6f   // Minimum controllable pore bias (G=2.4 summer)
#define BIAS_MAX_MV               2457.6f   // Maximum controllable pore bias (G=2.4 summer)
#define BIAS_MIN_1X_MV           -2457.6f   // 1x mode covers full ±2457.6 mV
#define BIAS_MAX_1X_MV            2457.6f   // 1x mode covers full ±2457.6 mV
#define BIAS_CAL_SLOPE              1.00f   // Calibration correction factor
#define BIAS_CAL_OFFSET_MV          0.00f

// Pulse Injection Defaults
#define DEFAULT_PULSE_VOLTAGE_MV   800.0f
#define DEFAULT_PULSE_DURATION_MS   250

// =============================================================================
// Pump Communication
// =============================================================================
#define PUMP_BAUD_RATE             115200
#define PUMP_HEARTBEAT_INTERVAL_MS   1000
#define PUMP_TIMEOUT_MS              3000

// =============================================================================
// Wi-Fi & Web Portal
// =============================================================================
#define WIFI_AP_SSID               "MR1-Nanopore"
#define WIFI_AP_PASS               "nanopore123"
#define WEB_PORTAL_PORT                80
#define WEBSOCKET_DECIMATION_FACTOR   100   // Downsample 100 kHz -> 1 kHz for UI

// =============================================================================
// Safety Thresholds
// =============================================================================
#define LEAK_DEBOUNCE_MS               10   // Minimum trip duration to trigger cutoff

// =============================================================================
// USB-C SBU & I2C Auto-Polarity Configuration
// =============================================================================
#define I2C_SBU_FREQUENCY_HZ       100000   // Standard-mode 100 kHz I2C
#define I2C_TARGET_PUMP_ADDR         0x38   // Default pump controller / GPIO expander
#define I2C_TARGET_MOTOR_ADDR        0x60   // Alternate stepper / DC motor driver
#define I2C_TARGET_SENSOR_ADDR       0x48   // Pressure / temperature sensor
#define SBU_PROBE_TIMEOUT_MS           50   // I2C probe timeout
