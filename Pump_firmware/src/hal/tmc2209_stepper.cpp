/*
 * Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
 * Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
 * SPDX-License-Identifier: CC0-1.0
 */

#include "hal/tmc2209_stepper.h"
#include "pinout.h"

#ifndef noInterrupts
#define noInterrupts() do {} while (0)
#endif
#ifndef interrupts
#define interrupts() do {} while (0)
#endif

static constexpr uint32_t UART_BIT_DELAY_US = 9; // ~115200 baud on 170 MHz Cortex-M4

void TMC2209Stepper::initUartBus(uint32_t baud) {
    (void)baud;
    pinMode(PIN_PUMP_UART, OUTPUT);
    digitalWrite(PIN_PUMP_UART, HIGH); // IDLE state is HIGH
}

uint8_t TMC2209Stepper::calcCrc8(const uint8_t* data, uint8_t len) {
    uint8_t crc = 0;
    for (uint8_t i = 0; i < len; i++) {
        uint8_t current_byte = data[i];
        for (uint8_t j = 0; j < 8; j++) {
            if ((crc >> 7) ^ (current_byte & 0x01)) {
                crc = (crc << 1) ^ 0x07;
            } else {
                crc = (crc << 1);
            }
            current_byte >>= 1;
        }
    }
    return crc;
}

static void uartTxByte(uint8_t b) {
    // Start bit (LOW)
    digitalWrite(PIN_PUMP_UART, LOW);
    delayMicroseconds(UART_BIT_DELAY_US);

    // 8 data bits (LSB first)
    for (uint8_t i = 0; i < 8; i++) {
        digitalWrite(PIN_PUMP_UART, (b & 0x01) ? HIGH : LOW);
        delayMicroseconds(UART_BIT_DELAY_US);
        b >>= 1;
    }

    // Stop bit (HIGH)
    digitalWrite(PIN_PUMP_UART, HIGH);
    delayMicroseconds(UART_BIT_DELAY_US);
}

TMC2209Stepper::TMC2209Stepper(uint8_t step_pin, uint8_t dir_pin, uint8_t node_addr,
                               float ul_per_rev, uint16_t steps_per_rev)
    : step_pin_(step_pin),
      dir_pin_(dir_pin),
      node_addr_(node_addr),
      ul_per_rev_(ul_per_rev > 0.0f ? ul_per_rev : 10.0f),
      steps_per_rev_(steps_per_rev > 0 ? steps_per_rev : 3200),
      current_dir_(DIR_FORWARD),
      current_mode_(MODE_STOPPED),
      target_rate_ul_min_(0.0f),
      target_volume_ul_(0.0f),
      dispensed_ul_(0.0f),
      step_interval_us_(0),
      last_step_us_(0) {}

bool TMC2209Stepper::begin() {
    pinMode(step_pin_, OUTPUT);
    digitalWrite(step_pin_, LOW);

    pinMode(dir_pin_, OUTPUT);
    digitalWrite(dir_pin_, current_dir_ == DIR_FORWARD ? HIGH : LOW);

    // Hardware ~ENABLE / ~SLEEP pin (PB0) active LOW for driver operation
    pinMode(PIN_ESTOP_TRIGGER, OUTPUT);
    digitalWrite(PIN_ESTOP_TRIGGER, HIGH);

    initUartBus();
    delay(5);

    // GCONF: Enable StealthChop2 (bit 2 = 0), pdn_disable=1 (bit 6 = 1), mstep_reg_select=1 (bit 7 = 1)
    // Value: 0x000000C0
    writeRegister(REG_GCONF, 0x000000C0);

    // CHOPCONF: 1/16 microstepping (MRES=4), 1/256 interpolation (intpol=1), TOFF=3, TBL=2, HSTRT=4
    // Value: 0x14008053
    writeRegister(REG_CHOPCONF, 0x14008053);

    // Set Default NEMA 11 Current: IRUN=18 (~600mA RMS), IHOLD=6 (~200mA hold), IHOLDDELAY=6
    setRunCurrent(18, 6);

    // TPOWERDOWN: Delay ~0.4s to drop to standby current
    writeRegister(REG_TPOWERDOWN, 0x00000014);

    // PWMCONF: Automatic tuning for StealthChop2 (PWM_AUTOSCALE=1, PWM_AUTOGRAD=1, PWM_REG=4)
    writeRegister(REG_PWMCONF, 0xC10D0024);

    current_mode_ = MODE_STOPPED;
    return true;
}

bool TMC2209Stepper::writeRegister(uint8_t reg, uint32_t value) {
    uint8_t packet[8];
    packet[0] = 0x05;                        // Sync byte
    packet[1] = node_addr_ & 0x03;           // Node slave address (0x00 or 0x01)
    packet[2] = (reg & 0x7F) | 0x80;         // Register address with write bit set
    packet[3] = (value >> 24) & 0xFF;        // MSB
    packet[4] = (value >> 16) & 0xFF;
    packet[5] = (value >> 8) & 0xFF;
    packet[6] = value & 0xFF;               // LSB
    packet[7] = calcCrc8(packet, 7);         // Checksum

    noInterrupts();
    pinMode(PIN_PUMP_UART, OUTPUT);
    for (uint8_t i = 0; i < 8; i++) {
        uartTxByte(packet[i]);
    }
    interrupts();

    delayMicroseconds(50);
    return true;
}

bool TMC2209Stepper::setRunCurrent(uint8_t irun, uint8_t ihold) {
    irun = constrain(irun, 0, 31);
    ihold = constrain(ihold, 0, 31);
    uint32_t val = (uint32_t)(ihold & 0x1F) |
                   ((uint32_t)(irun & 0x1F) << 8) |
                   ((uint32_t)(6 & 0x0F) << 16); // IHOLDDELAY = 6
    return writeRegister(REG_IHOLD_IRUN, val);
}

void TMC2209Stepper::setDirection(Direction dir) {
    current_dir_ = dir;
    digitalWrite(dir_pin_, current_dir_ == DIR_FORWARD ? HIGH : LOW);
}

void TMC2209Stepper::setFlowRate(float ul_per_min, Direction dir) {
    setDirection(dir);
    if (ul_per_min <= 0.001f) {
        stop();
        return;
    }

    target_rate_ul_min_ = constrain(ul_per_min, MIN_FLOW_RATE_UL_MIN, MAX_FLOW_RATE_UL_MIN);
    current_mode_ = MODE_CONTINUOUS;

    // Calculate step interval in microseconds
    // revs_per_sec = (ul_per_min / ul_per_rev) / 60.0
    // steps_per_sec = revs_per_sec * steps_per_rev
    float steps_per_sec = (target_rate_ul_min_ / ul_per_rev_ / 60.0f) * (float)steps_per_rev_;
    if (steps_per_sec > 0.0f) {
        step_interval_us_ = (uint32_t)(1000000.0f / steps_per_sec);
        if (step_interval_us_ < 20) step_interval_us_ = 20; // 50 kHz limit
    } else {
        step_interval_us_ = 0;
    }
    last_step_us_ = micros();
}

void TMC2209Stepper::dispenseVolume(float target_ul, float rate_ul_min) {
    if (target_ul <= 0.0f) {
        stop();
        return;
    }
    dispensed_ul_ = 0.0f;
    target_volume_ul_ = target_ul;
    setFlowRate(rate_ul_min, DIR_FORWARD);
    current_mode_ = MODE_DISPENSE_VOLUME;
}

void TMC2209Stepper::flush(Direction dir) {
    setFlowRate(MAX_FLOW_RATE_UL_MIN, dir);
    current_mode_ = MODE_FLUSH;
}

void TMC2209Stepper::stop() {
    current_mode_ = MODE_STOPPED;
    target_rate_ul_min_ = 0.0f;
    step_interval_us_ = 0;
    digitalWrite(step_pin_, LOW);
}

void TMC2209Stepper::emergencyStop() {
    current_mode_ = MODE_ESTOP;
    target_rate_ul_min_ = 0.0f;
    step_interval_us_ = 0;
    digitalWrite(step_pin_, LOW);
    // Disable driver output immediately via hardware ESTOP line
    digitalWrite(PIN_ESTOP_TRIGGER, LOW);
}

void TMC2209Stepper::sleep() {
    stop();
    digitalWrite(PIN_ESTOP_TRIGGER, LOW);
}

void TMC2209Stepper::update(uint32_t dt_ms) {
    (void)dt_ms;
    if (current_mode_ == MODE_STOPPED || current_mode_ == MODE_ESTOP) {
        return;
    }

    uint32_t now = micros();
    if (step_interval_us_ > 0 && (now - last_step_us_ >= step_interval_us_)) {
        last_step_us_ = now;

        // Generate pulse: 5 us HIGH pulse
        digitalWrite(step_pin_, HIGH);
        delayMicroseconds(5);
        digitalWrite(step_pin_, LOW);

        float ul_per_step = ul_per_rev_ / (float)steps_per_rev_;
        dispensed_ul_ += ul_per_step;

        if (current_mode_ == MODE_DISPENSE_VOLUME && dispensed_ul_ >= target_volume_ul_) {
            stop();
        }
    }
}
