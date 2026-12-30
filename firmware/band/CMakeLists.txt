cmake_minimum_required(VERSION 3.20.0)
list(APPEND BOARD_ROOT ${CMAKE_CURRENT_SOURCE_DIR}/..)
if(SYSBUILD) # with the boot loader: firmware updates over Bluetooth
  list(APPEND EXTRA_CONF_FILE ${CMAKE_CURRENT_SOURCE_DIR}/update.conf)
endif()
find_package(Zephyr REQUIRED HINTS $ENV{ZEPHYR_BASE})
project(loorp)
target_include_directories(app PRIVATE ../core src)
target_sources(app PRIVATE src/main.c src/ble.c src/afe.c src/imu.c src/power.c src/out.c src/raw.c src/update.c src/keep.c
  ../core/lp0_core.c ../core/lp0_raw.c ../core/lp0_health.c ../core/loorp_talk.c ../core/loorp_move.c)
if(SYSBUILD)
  target_include_directories(app PRIVATE ${ZEPHYR_MCUBOOT_MODULE_DIR}/boot/bootutil/include ${ZEPHYR_MCUBOOT_MODULE_DIR}/boot/zephyr/include)
endif()
