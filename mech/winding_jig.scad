// 48V_Supply - transformer winding helper (3D print, PETG or PLA)
// ------------------------------------------------------------------
// Parts (select with PART):
//   "mandrel" : fits the bobbin centre tube, holds the bobbin on an M5 threaded rod
//   "flange"  : end clamp disc (print 2); one has the crank boss
//   "crank"   : crank handle that clamps onto the M5 rod with 2 nuts (alternative: chuck the rod in a drill at low speed)
//   "stand"   : U-stand, rod runs in Ø5.4 bores, with 12 index notches for counting turns (detent spring = cable tie)
//   "all"     : exploded preview
//
// Assembly: M5 threaded rod (≈150 mm) through stand - flange - mandrel(+bobbin) - flange - stand, nuts against flanges.
// The bobbin pins point toward the flat on the mandrel ("pin side"); the slot in the flange clears the pin rows.
// Turn counting: one detent click per 1/12 turn, mark on the crank; count full turns with a tally.
//
// All bobbin dimensions are parameters below (set for the chosen bobbin, see magnetics/TRANSFORMER.md).

PART = "all";

/* [Bobbin centre tube - INNER dimensions of the bobbin] */
tube_shape   = "round";   // "round" (PQ/RM/ETD bobbins) or "rect" (EFD/EE bobbins)
tube_d       = 11.2;      // TDK B65814C1512T001 (RM10 power former): bore 11.2 mm (Ferroxcube CSV-RM10 value, verify with calipers)
tube_w       = 9.6;       // rect: inner width  (mm)
tube_h       = 6.6;       // rect: inner height (mm)
tube_len     = 12.2;      // RM10 former height flange-to-flange incl. flanges (mm) [TDK drawing 12.2 -0.2]
clearance    = 0.15;      // radial clearance, tune for a snug slide fit
flange_od    = 15;        // clamp disc = flange_od + 8 = 23 mm: presses inside the pin rows (pins at x = ±13.97 mm)
pin_row_h    = 0;         // 0 = no pin slot (RM10 pins are axial, below the base flange)
bobbin_r_max = 24;        // half-diagonal of the RM10 base (33 x 28.5 mm) + pins: sets the stand height

/* [Hardware] */
rod_d   = 5.4;            // M5 rod clearance
nut_af  = 8.1;            // M5 nut across flats (+clearance)
nut_h   = 4.2;

$fn = 64;

module tube_profile(extra = 0) {
    if (tube_shape == "round")
        circle(d = tube_d - 2 * clearance + 2 * extra);
    else
        offset(r = 0.4) square([tube_w - 2 * clearance - 0.8 + 2 * extra,
                                tube_h - 2 * clearance - 0.8 + 2 * extra], center = true);
}

module mandrel() {
    difference() {
        union() {
            linear_extrude(tube_len + 2) tube_profile();
            // key rib (stops the bobbin from slipping on the mandrel while winding)
            if (tube_shape == "round")
                translate([tube_d / 2 - clearance - 0.6, -0.6, 0]) cube([0.9, 1.2, tube_len + 2]);
        }
        translate([0, 0, -1]) cylinder(d = rod_d, h = tube_len + 4);
        // anti-rotation hex pocket for a nut on one end
        translate([0, 0, -0.01]) cylinder(d = nut_af / cos(30), h = nut_h, $fn = 6);
    }
}

module flange(boss = false) {
    d = flange_od + 8;
    difference() {
        union() {
            cylinder(d = d, h = 3);
            // spigot that centres into the tube by 1 mm
            translate([0, 0, 3]) linear_extrude(1) tube_profile(-0.2);
            if (boss) translate([0, 0, -10]) cylinder(d = 16, h = 10);
        }
        translate([0, 0, -12]) cylinder(d = rod_d, h = 30);
        if (boss) translate([0, 0, -10.01]) cylinder(d = nut_af / cos(30), h = nut_h, $fn = 6);
        // optional slot that clears radial pin headers (not needed for RM10)
        if (pin_row_h > 0) translate([-d / 2, flange_od / 2 - pin_row_h, -1]) cube([d, d, 6]);
    }
}

module crank() {
    difference() {
        hull() {
            cylinder(d = 18, h = 6);
            translate([45, 0, 0]) cylinder(d = 12, h = 6);
        }
        translate([0, 0, -1]) cylinder(d = rod_d, h = 8);
        translate([0, 0, 6 - nut_h + 0.01]) cylinder(d = nut_af / cos(30), h = nut_h, $fn = 6);
        translate([45, 0, -1]) cylinder(d = 5.4, h = 8); // M5 bolt as handle
    }
}

module stand() {
    span = tube_len + 3.45 + 2 * (3 + 1) + 2 * 12 + 20;   // flanges, axial pins (3.45 mm), nuts, crank side
    hgt = bobbin_r_max + 8;
    difference() {
        union() {
            translate([-span / 2 - 6, -25, 0]) cube([span + 12, 50, 4]);           // base
            for (sx = [-1, 1]) translate([sx * span / 2 - 3, -12, 0]) cube([6, 24, hgt + 8]);
            // index wheel housing on the crank side
            translate([span / 2 + 3, 0, hgt]) rotate([0, 90, 0]) cylinder(d = 26, h = 4);
        }
        for (sx = [-1, 1]) translate([sx * span / 2 - 10, 0, hgt]) rotate([0, 90, 0]) cylinder(d = rod_d, h = 20);
        // 12 index notches around the bore (a cable tie on the rod clicks into them)
        for (a = [0 : 30 : 330])
            translate([span / 2 + 6.5, 0, hgt]) rotate([a, 0, 0]) translate([0, 0, 10]) cube([4, 1.6, 4], center = true);
        // screw holes for clamping to a table
        for (sx = [-1, 1]) translate([sx * (span / 2 - 8), 18, -1]) cylinder(d = 4.5, h = 6);
    }
}

if (PART == "mandrel") mandrel();
else if (PART == "flange") flange(false);
else if (PART == "flange_boss") flange(true);
else if (PART == "crank") crank();
else if (PART == "stand") stand();
else {
    color("orange") mandrel();
    color("steelblue") translate([0, 0, -6]) mirror([0, 0, 1]) flange(true);
    color("steelblue") translate([0, 0, tube_len + 8]) flange(false);
    color("gray") translate([0, 60, 0]) crank();
    color("seagreen") translate([0, -70, 0]) stand();
}
