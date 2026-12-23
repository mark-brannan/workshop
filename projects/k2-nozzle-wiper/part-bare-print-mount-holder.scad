// The bare print plate without its S: the mount and the brush holder only (owner, 2026-12-23: "just the brush holder and the
// base mount on the plate"). The S printed 2026-12-08 has the same dovetail, so it goes on this mount.
// parts: bare-mount-brim, brush-holder-fins, bare-mount, brush-holder
include <part-bare-print.scad>
part = "mount-holder";
breakaway_fins = "on";   // [on, off, only] declared here too: shop build looks for it in this file to keep the brims objects of their own
