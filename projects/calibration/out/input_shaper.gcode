; workshop projects/calibration/tuning.py, input shaper: no filament, bed empty
; with auto-levelling on, the printer heats the bed to 50 and probes it before this file's first line
; the machine shakes and hums, X then Y, 20 to 120 Hz ([resonance_tester] in printer.cfg)
TURN_OFF_HEATERS
G28
G90
TEST_RESONANCES AXIS=X NAME=workshop OUTPUT=resonances
TEST_RESONANCES AXIS=Y NAME=workshop OUTPUT=resonances
M400
PRINT_PREPARE_CLEAR
; read: /tmp/resonances_x_workshop.csv and /tmp/resonances_y_workshop.csv on the printer
