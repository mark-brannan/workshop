# K2 Plus vertical buffer spool holder mount

Purpose: the owner's mount for the K2 Plus vertical buffer and spool holder, made printable flat on its back plate
with no slicer supports.

![the part in print pose](out/k2-spool-holder-mount_scad_pv_views.png)

Symphony: none yet

Source: the owner's `k2-plus-vertical-buffer-spool-holder-mount.3mf` (Google Drive, `3d printing/`), mesh kept as is.
Its two overlapping shells, the plate with its clips and the round screw tab, are `ref_mount_body.stl` and
`ref_mount_tab.stl`. They are unioned into one body here. The mesh is stored in print pose: the 3MF's own placement,
a turn onto the back plate, is baked in. The owner's slicer settings (Generic ASA, 0.20 Strength, K2 Plus 0.4) are
carried in `out/k2-spool-holder-mount_scad.3mf`.

## What was added

Each of the four clips ends in a hook whose underside is flat: 4.5 out from the clip wall, 10 along it, 25 above the
plate (z 30). That underside is the catch face, so it can't become a 45° slope. Instead a breakaway fin comb stands
under each hook:

| Piece | Size | Why |
|---|---|---|
| 5 fins, square to the clip wall | 0.9 thick (two lines), 3.8 long, plate to hook | 1.2 bridged between fin tops, on support |
| Neck where a fin meets the hook | 0.5 wide, 0.6 tall, 45° shoulders | the weak point: it snaps here, clear of the catch face |
| Foot on the plate | 0.6 wide, 0.4 tall | weaker than the fin, so it breaks off the plate cleanly too |
| Spine joining the fins at the hook's tip end | 0.9 thick, stops 1.0 below the hook | keeps 25 mm tall fins from swaying; never touches the hook |
| Gap to the clip wall | 0.5 | the fins never fuse to the wall |

To remove: grip a comb with pliers, rock it along the clip, then break the feet off the plate. The fins touch only the
plate's top face and each hook's underside.

Plastic: the owner's part is 38.5 cm³; the fins add 2.2 cm³ (+5.6%).

## Fits

None changed. The clips, hooks and screw holes are the owner's, unmeasured here. A fin scar on a hook's underside could
make the catch a little tight: sand or scrape it flat.
