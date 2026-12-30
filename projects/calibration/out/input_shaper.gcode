; workshop projects/calibration/tuning.py, input shaper: no filament, no heat, bed empty
; the machine shakes and hums, X then Y, 20 to 120 Hz ([resonance_tester] in printer.cfg)
G28
G90
TEST_RESONANCES AXIS=X NAME=workshop OUTPUT=resonances
TEST_RESONANCES AXIS=Y NAME=workshop OUTPUT=resonances
M400
; read: /tmp/resonances_x_workshop.csv and /tmp/resonances_y_workshop.csv on the printer
