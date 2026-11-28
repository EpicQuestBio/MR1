/*
 * Created by Lawrence R. Kincheloe III / Molecular Reality Corp (2026).
 * Dedicated to the public domain under CC0 1.0 Universal (CC0-1.0).
 * SPDX-License-Identifier: CC0-1.0
 */

#pragma once
#include <Arduino.h>
#include "config.h"

/**
 * TMC2209 SilentStepStick Stepper Motor Driver HAL
 *
 * Implements single-wire half-duplex UART communication over STM32 PA2 (USART2),
 * multi-node slave addressing (MOD401=0x00 Cis, MOD402=0x01 Trans),
 * StealthChop2 voltage-mode PWM with 1/256 interpolation, and precise
 * pulse/direction flow regulation for NEMA 11 multi-roller peristaltic pumps.
 */
class TMC2209Stepper {
public:
    enum Direction {
        DIR_FORWARD = 1,
        DIR_REVERSE = 0
    };

    enum Mode {
        MODE_STOPPED = 0,
        MODE_CONTINUOUS = 1,
        MODE_DISPENSE_VOLUME = 2,
        MODE_FLUSH = 3,
        MODE_ESTOP = 4
    };

    // TMC2209 Register Addresses
    static constexpr uint8_t REG_GCONF       = 0x00;
    static constexpr uint8_t REG_GSTAT       = 0x01;
    static constexpr uint8_t REG_IFCNT       = 0x02;
    static constexpr uint8_t REG_SLAVECONF   = 0x03;
    static constexpr uint8_t REG_IHOLD_IRUN  = 0x10;
    static constexpr uint8_t REG_TPOWERDOWN  = 0x11;
    static constexpr uint8_t REG_TSTEP       = 0x12;
    static constexpr uint8_t REG_TPWMTHRS    = 0x13;
    static constexpr uint8_t REG_VACTUAL     = 0x22;
    static constexpr uint8_t REG_CHOPCONF    = 0x6C;
    static constexpr uint8_t REG_DRV_STATUS  = 0x6F;
    static constexpr uint8_t REG_PWMCONF     = 0x70;

    TMC2209Stepper(uint8_t step_pin, uint8_t dir_pin, uint8_t node_addr,
                   float ul_per_rev, uint16_t steps_per_rev = 3200);

    bool begin();
    void setDirection(Direction dir);
    void setFlowRate(float ul_per_min, Direction dir = DIR_FORWARD);
    void dispenseVolume(float target_ul, float rate_ul_min);
    void flush(Direction dir = DIR_FORWARD);
    void stop();
    void emergencyStop();
    void sleep();

    void update(uint32_t dt_ms);

    // TMC2209 UART Register Access
    bool writeRegister(uint8_t reg, uint32_t value);
    bool readRegister(uint8_t reg, uint32_t& value);
    bool setRunCurrent(uint8_t irun, uint8_t ihold = 6);

    Mode getMode() const { return current_mode_; }
    Direction getDirection() const { return current_dir_; }
    float getTargetRate() const { return target_rate_ul_min_; }
    float getDispensedVolumeUl() const { return dispensed_ul_; }
    bool isRunning() const { return current_mode_ != MODE_STOPPED && current_mode_ != MODE_ESTOP; }

    static void initUartBus(uint32_t baud = 115200);

private:
    uint8_t step_pin_;
    uint8_t dir_pin_;
    uint8_t node_addr_;
    float ul_per_rev_;
    uint16_t steps_per_rev_; // 200 full steps * 16 microsteps = 3200

    Direction current_dir_;
    Mode current_mode_;
    float target_rate_ul_min_;
    float target_volume_ul_;
    float dispensed_ul_;

    uint32_t step_interval_us_;
    uint32_t last_step_us_;

    static uint8_t calcCrc8(const uint8_t* data, uint8_t len);
};
