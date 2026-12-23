// The tube holder (the S) alone, as it prints on the bare plate: the same pose and brim, for the mount already printed.
// parts: s-spring-brim, s-spring
use <part-bare-print.scad>

breakaway_fins = "on";   // [on, off, only] the brim

if (breakaway_fins != "only") s_pose();
if (breakaway_fins != "off") brim() s_pose();
